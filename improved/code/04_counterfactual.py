"""counterfactuals.do lines 11 to 67 with the coefficient typed in the authors' launcher.
Usage: python3 04_counterfactual.py <data> <out> [figures_and_tables, to compare with Table A10]"""
import json, os, re, sys
import numpy as np, pandas as pd
def need(p):      # a file of the authors' archive is left out of this repository
    if not os.path.exists(p): sys.exit(f'Missing {p}: download robots_at_work.7z from https://doi.org/10.7910/DVN/5JWBXU and extract it (see inputs/SOURCES.tsv)')
D, O = sys.argv[1:3]
if len(sys.argv) > 3: need(f'{sys.argv[3]}/dstats_counterfactual_prod.tex'); need(f'{sys.argv[3]}/dstats_counterfactual_prod_mean.tex')
BETA = 0.35
m = pd.read_csv(f'{D}/main_with_pct.csv'); q0 = json.load(open(f'{D}/q0.json'))['q0']
c = pd.read_csv(f'{D}/country_totals.csv').set_index(['country', 'year'])
def table(q0):
    h1 = np.exp(m.h0 + m.ch_h); share1 = h1 / m.country.map(c.xs(2007, level='year').smpl_H_EMP)
    actual = np.exp(m.prod0 + m.ch_prod); without = np.exp(m.prod0 + m.ch_prod - BETA * (m.pct - q0))
    s = lambda v: (v * share1).groupby(m.country).sum()
    u = c.xs(2007, level='year')
    t = pd.DataFrame({'loss_robot_using': 100 * (1 - s(without) / s(actual))})
    t['loss_all'] = t.loss_robot_using * (u.smpl_VA_QI / u.all_VA_QI)
    t.loc['Mean'] = t.mean()
    return t
t = table(q0)
if len(sys.argv) > 3:
    names = dict(AUS='Australia', AUT='Austria', BEL='Belgium', DNK='Denmark', FIN='Finland', FRA='France', GER='Germany', GRC='Greece', HUN='Hungary', IRL='Ireland', ITA='Italy', NLD='Netherlands', KOR='South Korea', ESP='Spain', SWE='Sweden', UK='United Kingdom', US='United States', Mean='Mean')
    P = {}
    for f in ('', '_mean'):
        for l in open(f'{sys.argv[3]}/dstats_counterfactual_prod{f}.tex'):
            p = [x.strip() for x in l.replace('\\\\', '').split('&')]
            if len(p) == 3 and re.fullmatch(r'-?[\d.]+', p[1]): P[p[0]] = p[1:]
    t['printed_robot_using'] = [P[names[k]][0] for k in t.index]; t['printed_all'] = [P[names[k]][1] for k in t.index]
    e1 = t.loss_robot_using.map('{:.1f}'.format) == t.printed_robot_using; e2 = t.loss_all.map('{:.1f}'.format) == t.printed_all
    t['equal_robot_using'], t['equal_all'] = e1, e2
    msg = [f"Main output, US, all industries: {t.loss_all['US']:.4f}, printed {t.printed_all['US']}: {'MATCH' if e2['US'] else 'NO MATCH'}",
           f"Table A10: {e1.sum() + e2.sum()} of {2 * len(t)} cells equal at one decimal",
           f"Growth a year behind the mean loss: {-100 * np.log(1 - t.loss_all['Mean'] / 100) / 14:.3f} points as 100 x -ln(1 - loss) / 14 (accepted version: about 0.37), {t.loss_all['Mean'] / 14:.3f} as loss / 14 (journal abstract and final online appendix: about 0.36)"]
    open(f'{O}/check_table_a10.txt', 'w').write('\n'.join(msg) + '\n'); print('\n'.join(msg))
t.round(6).to_csv(f'{O}/table_a10.csv'); print(t.round(3).to_string())
s = pd.DataFrame({'US_all_industries': [table(q0 + k / 100).loss_all['US'] for k in (-1, 0, 1)]}, index=pd.Index(['one percentile lower', 'default', 'one percentile higher'], name='zero_percentile'))
if len(sys.argv) > 3:                                  # how many of the 36 cells still equal the printed ones
    same = lambda a: int((a.loss_robot_using.map('{:.1f}'.format) == t.printed_robot_using).sum() + (a.loss_all.map('{:.1f}'.format) == t.printed_all).sum())
    s['table_a10_cells_equal_of_36'] = [same(table(q0 + k / 100)) for k in (-1, 0, 1)]
s.round(4).to_csv(f'{O}/sensitivity_zero_percentile.csv'); print(s.round(4))

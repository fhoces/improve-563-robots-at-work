"""Public chain against the authors' printed means (no robot input). Usage: python3 check_means.py <figures_and_tables> <data> <out>"""
import os, re, sys
import numpy as np, pandas as pd
def need(p):      # a file of the authors' archive is left out of this repository
    if not os.path.exists(p): sys.exit(f'Missing {p}: download robots_at_work.7z from https://doi.org/10.7910/DVN/5JWBXU and extract it (see inputs/SOURCES.tsv)')
T, D, O = sys.argv[1:4]
for k in ('country', 'industry'):
    for t in ('lev', 'ch'): need(f'{T}/dstats_basic_{k}_{t}.tex'); need(f'{T}/dstats_basic_{k}_{t}_mean.tex')
m = pd.read_csv(f'{D}/main_public.csv')
all27 = pd.read_csv(f'{D}/all_27_industries.csv')      # the Mean row of the industry tables covers all 27 industries of the authors' file
CN = dict(zip('AUS AUT BEL DNK FIN FRA GER GRC HUN IRL ITA NLD KOR ESP SWE UK US'.split(), ['Australia', 'Austria', 'Belgium', 'Denmark', 'Finland', 'France', 'Germany', 'Greece', 'Hungary', 'Ireland', 'Italy', 'Netherlands', 'South Korea', 'Spain', 'Sweden', 'United Kingdom', 'United States']))
IN = {'AtB': 'Agriculture', '23t25': 'Chemical', 'F': 'Construction', 'M': r'Education, R\&D', '30t33': 'Electronics', '15t16': 'Food products', '27t28': 'Metal', 'C': 'Mining', '26': 'Other Mineral', '21t22': 'Paper', '17t19': 'Textiles', '34t35': 'Transport equipment', 'E': 'Utilities', '20': 'Wood products'}
def table(f):
    r = {}
    for l in open(f'{T}/{f}.tex'):
        p = [c.strip() for c in l.replace(r'\&', '~~').replace('\\\\', '').split('&')]
        if len(p) == 5 and re.fullmatch(r'-?[\d.]+', p[1]): r[p[0].replace('~~', r'\&')] = p[2:]      # the robots column (p[1]) needs the values read: see 03_tie_and_check.py
    return r
rows = []
for kind, key, names, wt in (('country', 'country', CN, m.share0_rob), ('industry', 'code', IN, pd.Series(1., m.index))):
    for t, v in (('lev', ['prod0', 'va0', 'h0']), ('ch', ['ch_prod', 'ch_va', 'ch_h'])):
        P = {**table(f'dstats_basic_{kind}_{t}'), **table(f'dstats_basic_{kind}_{t}_mean')}
        G = {n: m[key] == k for k, n in names.items()}; G['Mean'] = pd.Series(True, m.index)
        assert set(P) == set(G), set(P) ^ set(G)
        for n, s in G.items():
            for j, c in enumerate(v):
                x = all27[c].mean() if (kind, n) == ('industry', 'Mean') else np.average(m.loc[s, c], weights=wt[s]); pr = float(P[n][j])
                rows.append((kind, t, n, c, P[n][j], round(x, 4), abs(x - pr) <= .005 + 1e-6))
r = pd.DataFrame(rows, columns='table part row variable printed ours equal_at_printed_digits'.split()); r.to_csv(f'{O}/check_means.csv', index=False)
print(('PASS' if r.iloc[:, 6].all() else 'FAIL'), f'printed means equal: {r.iloc[:, 6].sum()} of {len(r)}'); 
if not r.iloc[:, 6].all(): print(r[~r.iloc[:, 6]].to_string()); sys.exit('STOP: a printed mean is missed')

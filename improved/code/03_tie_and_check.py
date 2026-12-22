"""Tie circle i to row i of the public data, prove it on heights and sizes, and test the values read, before any counterfactual.
Usage: python3 03_tie_and_check.py <data> <out> <figures_and_tables>. Stops when a check that the main number needs fails."""
import json, os, re, sys
import numpy as np, pandas as pd
def need(p):      # a file of the authors' archive is left out of this repository
    if not os.path.exists(p): sys.exit(f'Missing {p}: download robots_at_work.7z from https://doi.org/10.7910/DVN/5JWBXU and extract it (see inputs/SOURCES.tsv)')
D, O, T = sys.argv[1:4]
need(f'{T}/dstats_basic_country_ch.tex'); need(f'{T}/dstats_basic_industry_ch.tex')
m = pd.read_csv(f'{D}/main_public.csv').merge(pd.read_csv(f'{D}/figure_points.csv'), on='i', validate='1:1')
log, stop = [], []
def ok(n, t, s='', need=True):
    log.append(('PASS ' if t else 'FAIL ') + n + (': ' + s if s else '')); print(log[-1])
    if need and not t: stop.append(n)
w = m.share0_rob.to_numpy(); avg = lambda v: np.average(v, weights=w)
gap = (m.ch_prod - m.ch_prod_A).abs()
ok('height of circle i equals our change in log productivity of row i, within 0.002', (gap <= .002).all(), f'{(gap <= .002).sum()} of 238, largest gap {gap.max():.5f}')
r2, r1 = m.radius ** 2 / w, m.radius / w
sp = lambda r: (r / np.median(r) - 1).abs().max()
ok('radius squared is proportional to the 1993 hours share', sp(r2) < .02, f'largest relative gap {sp(r2):.4f} (radius itself: {sp(r1):.2f}); rank correlation {m.radius.corr(m.share0_rob, method="spearman"):.6f}', need=False)
# printed moments of the raw change (dstats_robots_ch.tex); Stata's aweight variance has n-1
mean = avg(m.ch_rob); sd = np.sqrt(avg((m.ch_rob - mean) ** 2) * 238 / 237)
def pctile(x, w, p):                                   # Stata's weighted percentile
    o = np.argsort(x, kind='stable'); x, cw = x[o], np.cumsum(w[o]); P = p / 100 * cw[-1]; tol = 1e-9 * cw[-1]
    k = int(np.argmax(cw > P + tol)); return (x[k - 1] + x[k]) / 2 if k and abs(cw[k - 1] - P) <= tol else x[k]
x = m.ch_rob.to_numpy(); med = pctile(x, w, 50)
ok('weighted mean of the raw change, printed 0.898, within the last printed digit', abs(mean - .898) <= .001, f'{mean:.4f}; within the last printed digit, not equal to it. Circle positions are whole graph units of 0.0015')
ok('its standard deviation, printed 2.795', round(sd, 3) == 2.795, f'{sd:.4f}')
ok('its median, printed 0.024 (one graph unit is 0.0015)', abs(med - .024) <= .0005 + .0015, f'{med:.4f}')
o = m.sort_values(['ch_rob', 'pct']); q = o.groupby('ch_rob').pct.agg(['min', 'max'])
ok('the percentile never falls when the raw change rises', (q['min'].to_numpy()[1:] >= q['max'].to_numpy()[:-1] - 1e-9).all())
cuts = np.array([pctile(x, w, p) for p in range(1, 100)]); ours = np.searchsorted(cuts, x, side='left') + 1
diff = np.abs(ours - np.rint(m.pct * 100)); ok('percentiles recomputed from the raw change equal those read, for at least 230 circles', (diff == 0).sum() >= 230, f'{(diff == 0).sum()} of 238 equal, largest difference {diff.max():.0f}, of the rest {int(((diff > 0) & m.at_zero).sum())} sit at zero', need=False)
# what the drawn positions alone allow: a circle ranks above every circle further left and below every circle further right; the
# order inside one position is unknown. This uses the positions of figure B and the public weights, not the percentiles read.
W = w / w.sum() * 100; r = np.rint(m.pct * 100).to_numpy(); same_pos = np.array([(x == v).sum() for v in x])
low = np.array([np.floor(W[x < v].sum() + 1e-9) + 1 for v in x]); high = np.array([np.floor(W[x <= v].sum() - W[k] + 1e-9) + 1 for k, v in enumerate(x)])
alone = same_pos == 1
ok('percentile read equals the recomputed one for every circle alone at its position', (diff[alone] == 0).all(), f'{(diff[alone] == 0).sum()} of {alone.sum()}; {((diff > 0) & ~alone).sum()} of the {(diff > 0).sum()} misses are among the {(~alone).sum()} circles that share a position', need=False)
ok('percentile read lies in the range the positions allow, for all 238 circles', ((r >= low) & (r <= high)).all(), f'{((r >= low) & (r <= high)).sum()} of 238; the range is a single percentile for {(low == high).sum()} and at most {int((high - low).max()) + 1} percentiles wide', need=False)
# printed means of the raw change by country (weighted) and by industry (unweighted), Tables A2 and A3, panel B; counts only are written
def printed(f):
    rows = [[c.strip() for c in l.replace(r'\&', '').replace('\\\\', '').split('&')] for l in open(f'{T}/{f}.tex')]
    return [float(p[1]) for p in rows if len(p) == 5 and re.fullmatch(r'-?[\d.]+', p[1])]
c_ours = m.groupby('country')[['ch_rob', 'share0_rob']].apply(lambda s: np.average(s.ch_rob, weights=s.share0_rob))
c_ours = c_ours['AUS AUT BEL DNK FIN FRA GER GRC HUN IRL ITA NLD KOR ESP SWE UK US'.split()]           # row order of the tables
i_ours = m.groupby('code').ch_rob.mean()['AtB 23t25 F M 30t33 15t16 27t28 C 26 21t22 17t19 34t35 E 20'.split()]
c_p, i_p = printed('dstats_basic_country_ch'), printed('dstats_basic_industry_ch'); assert (len(c_p), len(i_p)) == (17, 14)
g = np.abs(np.r_[c_ours - np.array(c_p), i_ours - np.array(i_p)])
ok('printed means of the raw change by country and by industry (Tables A2 and A3, panel B), within rounding plus one graph unit', (g <= .005 + .0015).all(), f'{(g <= .005 + .0015).sum()} of 31, and {(g <= .005 + 1e-6).sum()} of 31 within rounding alone', need=False)
# the same rule when circles drawn at one position are put in the order of the percentiles read (Stata saw the exact values, the figure does not)
o2 = m.sort_values(['ch_rob', 'pct'], kind='stable'); lo = (o2.share0_rob.cumsum() - o2.share0_rob) / w.sum() * 100
lo = lo.groupby([o2.ch_rob, o2.pct]).transform('min')              # same position and same percentile: one tied value
same = np.floor(lo + 1e-9) + 1 == np.rint(o2.pct * 100)
ok('the same, with circles at one position ordered by the percentile read and tied when it is the same, for all 238 circles', same.all(), f'{same.sum()} of 238 equal', need=False)
def wls(X): X = np.asarray(X, float); s = np.sqrt(w); return np.linalg.lstsq(X * s[:, None], m.ch_prod * s, rcond=None)[0][0]
b1 = wls(np.c_[m.pct, np.ones(238)]); b2 = wls(np.c_[m.pct, pd.get_dummies(m.country).to_numpy()])
ok('slope without controls, printed 0.36 (Table 1, A, column 1)', round(b1, 2) == .36, f'{b1:.4f}')
ok('slope with country trends, printed 0.57 (Table 1, A, column 2)', round(b2, 2) == .57, f'{b2:.4f}')
z = m[m.at_zero]; c = z.pct.value_counts(); q0 = float(c.index[0])
ok('one percentile holds more than half of the circles at zero, and no other group is of similar size', c.iloc[0] > len(z) / 2 and (len(c) == 1 or c.iloc[1] < c.iloc[0] / 2), f'{len(z)} circles at zero, largest group {c.iloc[0]}, next {c.iloc[1] if len(c) > 1 else 0}')
log.append(f'NOTE falls in robot density: {int(((x < 0) & ~m.at_zero).sum())} circles clearly below zero')
open(f'{O}/check_tie.txt', 'w').write('\n'.join(log) + '\n')
if stop: sys.exit('STOP: ' + '; '.join(stop))
m.to_csv(f'{D}/main_with_pct.csv', index=False); json.dump({'q0': q0}, open(f'{D}/q0.json', 'w'))

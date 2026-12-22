"""Public side of the chain: EU KLEMS (March 2009 release with 2011 updates) and Penn World Table 8.0.
Translates the lines of the authors' do-files that value added per hour needs. Usage: python3 01_euklems.py <package folder> <data folder>
Writes euklems_long.csv (country, code, year, VA_QI, H_EMP), country_totals.csv and main_public.csv (238 country-industries)."""
import os, sys
import numpy as np, pandas as pd

def need(p):      # a file of the authors' archive is left out of this repository
    if not os.path.exists(p): sys.exit(f'Missing {p}: download robots_at_work.7z from https://doi.org/10.7910/DVN/5JWBXU and extract it (see inputs/SOURCES.tsv)')

PKG, OUT = sys.argv[1], sys.argv[2]
need(f'{PKG}/build/input/EUKLEMS/all_countries_09I.txt'); need(f'{PKG}/build/input/PWT/pwt80.dta')
COUNTRIES = 'AUS AUT BEL DNK ESP FIN FRA GER GRC HUN IRL ITA KOR NLD SWE UK US'.split()   # launcher_robots_analysis.do 19-22
# xwalk_ind_EUKLEMS_to_robots.do 6-27; 36t37 (all other manufacturing) is left out, launcher line 18
ROBOT_IND = '15t16 17t19 20 21t22 23t25 26 27t28 30t33 34t35 AtB C E F M'.split()

# pull_EUKLEMS_Mar11.do
raw = pd.read_csv(f'{PKG}/build/input/EUKLEMS/all_countries_09I.txt', dtype={'country': str, 'var': str, 'code': str}, low_memory=False)
raw = raw[raw['var'].isin(['VA', 'VA_QI', 'H_EMP'])]
assert not raw.duplicated(['country', 'code', 'var']).any()
years = [c for c in raw.columns if c.startswith('_')]
for c in years: raw[c] = pd.to_numeric(raw[c])          # stops on any text that is not a number
long = raw.melt(['country', 'var', 'code'], years, 'year', 'x')
long['year'] = long.year.str[1:].astype(int)
d = long.pivot(index=['country', 'code', 'year'], columns='var', values='x').reset_index()
some = set(raw.loc[~raw.country.isin(['JPN', 'KOR']), 'code'])      # codes other countries have
d = d[d.code.isin(some) & (d.country != 'JPN')]
# clean_EUKLEMS.do 5-6: the NAICS-based US file is the US
d = d[d.country != 'USA'].copy()
d['country'] = d.country.replace({'USA-NAICS': 'US'})
# pull_xrates_PWT80.do; clean_EUKLEMS.do 13-20
x = pd.read_stata(f'{PKG}/build/input/PWT/pwt80.dta')[['countrycode', 'year', 'xr']]
x['country'] = x.countrycode.astype(str).replace({'GBR': 'UK', 'USA': 'US', 'DEU': 'GER'}); x['year'] = x.year.astype(int)
d = d.merge(x[['country', 'year', 'xr']], how='left', on=['country', 'year'], validate='m:1')
d['VA'] = d.VA / d.xr.astype(float)
# normalize.do and clean_EUKLEMS.do 34-44: volume index, 2005 = 100, times 2005 value added in US dollars
g = [d.country, d.code]
base = lambda v: d[v].where(d.year == 2005).groupby(g).transform('mean')
d['VA_QI'] = d.VA_QI / base('VA_QI') * 100
d['VA_QI'] = d.VA_QI * base('VA') / 100
d = d[d.country.isin(COUNTRIES) & d.year.isin([1993, 2007])]
d[['country', 'code', 'year', 'VA_QI', 'H_EMP']].to_csv(f'{OUT}/euklems_long.csv', index=False)

ok = lambda n, t, s='': print(('PASS ' if t else 'FAIL ') + n, s)
tot = d[d.code == 'TOT']
ok('17 countries with the total for 1993 and 2007', len(tot) == 34 and tot[['VA_QI', 'H_EMP']].notna().all().all())
s = d[d.code.isin(ROBOT_IND)]
have = s.groupby('country').code.nunique()
ok('grid of 17 x 14 country-industries, both years, no missing value', len(s) == 476 and s[['VA_QI', 'H_EMP']].gt(0).all().all(), f'{len(s)} rows; ' + str(have[have != 14].to_dict()))

# prep_country.do: totals of the robot-using sample (rawsum) and of the whole economy
c = s.groupby(['country', 'year'])[['VA_QI', 'H_EMP']].sum().add_prefix('smpl_').join(tot.set_index(['country', 'year'])[['VA_QI', 'H_EMP']].add_prefix('all_'))
c.reset_index().to_csv(f'{OUT}/country_totals.csv', index=False)

# prep_country-industry_final.do 17, 64-74, 94, 140: log levels in 1993, log changes 1993-2007, hours share in 1993
def logs(s):
    w = s.pivot(index=['country', 'code'], columns='year', values=['VA_QI', 'H_EMP'])
    m = pd.DataFrame({'va0': np.log(w['VA_QI', 1993]), 'h0': np.log(w['H_EMP', 1993]),
                      'ch_va': np.log(w['VA_QI', 2007] / w['VA_QI', 1993]), 'ch_h': np.log(w['H_EMP', 2007] / w['H_EMP', 1993])})
    m['prod0'], m['ch_prod'] = m.va0 - m.h0, m.ch_va - m.ch_h
    return m
m = logs(s)
# the authors' analysis file also keeps 13 industries without robot data (unmatched_industry.do 24-27); used only to check printed means
OTHER = '29 50 51 52 60t63 64 70 71t74 H J L N O'.split()
logs(d[d.code.isin(ROBOT_IND + OTHER)]).reset_index().to_csv(f'{OUT}/all_27_industries.csv', index=False)
m['share0_rob'] = np.exp(m.h0) / m.index.get_level_values('country').map(c.xs(1993, level='year').smpl_H_EMP)
m = m.reset_index()
m['i'] = range(1, len(m) + 1)
assert list(zip(m.country, m.code)) == sorted(zip(m.country, m.code))      # byte order, as Stata sorts strings
m.to_csv(f'{OUT}/main_public.csv', index=False)
u = c.xs(2007, level='year'); print('US share of robot-using industries in 2007 value added:', round(u.smpl_VA_QI['US'] / u.all_VA_QI['US'], 4), '(3.5 over 13.5 is 0.26)')

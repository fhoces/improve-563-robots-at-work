#!/bin/sh
# Usage: PKG=<folder robots_at_work of the authors' archive> sh run_all.sh
set -e
cd "$(dirname "$0")"
: "${PKG:?set PKG to the extracted folder robots_at_work}"
for f in build/input/EUKLEMS/all_countries_09I.txt build/input/PWT/pwt80.dta figures_and_tables/micro_raw_prod_ch_rob_pctile.pdf figures_and_tables/micro_raw_prod_ch_rob.pdf figures_and_tables/dstats_counterfactual_prod.tex figures_and_tables/dstats_counterfactual_prod_mean.tex; do
  [ -f "$PKG/$f" ] || { echo "Missing $PKG/$f: download robots_at_work.7z from https://doi.org/10.7910/DVN/5JWBXU and extract it (see inputs/SOURCES.tsv)"; exit 1; }
done
mkdir -p data out
rm -f data/*.csv data/*.json out/check_*.txt out/check_means.csv out/table_a10.csv out/sensitivity_zero_percentile.csv
T="$PKG/figures_and_tables"
python3 code/01_euklems.py "$PKG" data
python3 code/check_means.py "$T" data out
python3 code/02_read_figures.py "$T" data/figure_points.csv > out/check_figures.txt
if grep -q FAIL out/check_figures.txt; then cat out/check_figures.txt; exit 1; fi
cat out/check_figures.txt
python3 code/03_tie_and_check.py data out "$T"
python3 code/04_counterfactual.py data out "$T"

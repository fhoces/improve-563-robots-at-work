# Robots at Work: a Python translation of the productivity counterfactual (Table A10)

Graetz and Michaels, "Robots at Work", Review of Economics and Statistics 100(5), 2018. The authors posted their Stata
code and the public inputs (Harvard Dataverse, https://doi.org/10.7910/DVN/5JWBXU, version 1.2, CC0). The robot counts of
the International Federation of Robotics are proprietary and are not in the package.

This folder computes Table A10 without Stata and without the robot counts. Value added and hours come from the public
EU KLEMS files in the package. The robot measure, one percentile for each of 238 country-industries, is read as printed
from two figures the authors published. The coefficient is the 0.35 the authors typed. The report is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

The authors posted the two figures under CC0 1.0. Running the code writes the values read from them to `data/` on your own machine.
Those values come from the robot counts of the International Federation of Robotics, which sells the original counts. This repository
holds none of them.

**Result: 3.53 percent for the United States, printed 3.5. All 36 cells of Table A10 agree.**

## Run

Python 3 with numpy and pandas (run with Python 3.11.11, numpy 1.26.4, pandas 2.2.3). Download the archive named in
`inputs/SOURCES.tsv` (Harvard Dataverse, CC0 1.0) and extract it with any 7-zip tool. Then:

    PKG="<path>/robots_at_work" sh run_all.sh

It takes under a minute.

## Scripts (code/)

- `01_euklems.py`: value added volumes and hours, 1993 and 2007 (pull_EUKLEMS_Mar11.do, pull_xrates_PWT80.do,
  clean_EUKLEMS.do, normalize.do, and the lines of prep_country.do and prep_country-industry_final.do without robots).
- `check_means.py`: our means against the authors' printed means.
- `02_read_figures.py`: reads the 238 circles of the two figures.
- `03_tie_and_check.py`: ties each circle to its country-industry and tests the values read.
- `04_counterfactual.py`: counterfactuals.do, and the comparison with Table A10.

## Not in this repository

- The authors' archive. A script that needs a file of it stops with a one-line message that says what is missing and where to get it.
- `data/`, made by the run and ignored by git. It holds the values read from the figures, which come from the robot counts of the
  International Federation of Robotics (sold by the Federation), and extracts of the authors' files.
- `out/check_means.csv` and `out/table_a10.csv`, also made by the run and ignored by git: they repeat the printed values of the
  authors' tables row by row. The result of the comparison with Table A10 is in `out/check_table_a10.txt`.

The choices are in `out/choices.tsv`. The full account is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

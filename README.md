# Improvement of "Robots at Work" (Graetz and Michaels)

Georg Graetz and Guy Michaels, "Robots at Work", Review of Economics and Statistics 100(5), 2018.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code that computes
the productivity counterfactual of the study (Table A10) without Stata, and without the robot counts. The main number, a loss of 3.53
percent in 2007 US value added per hour had robot use stayed at its 1993 level, matches the 3.5 the authors print. The project lead
ruled on 22 December 2026 that the study scores 6 of 7 on the re-run scale: the main number is computed again and matches, and the robot measure is taken as the authors printed it in their figures, since the counts behind it are private. Everything is in `improved/`. It holds none of the authors' files and none of
their data.

## The robot counts and the figures

The robot counts are data of the International Federation of Robotics, which sells them. They are not in the authors' archive and are
not in this repository. The authors posted two figures that draw the robot measure for each of 238 country-industries, under CC0 1.0,
in the Harvard Dataverse archive. The code reads those drawings. **Running it writes the values read from the figures to `improved/data/`
on your own machine.** Those values come from the Federation's counts. This repository holds none of them, and `improved/data/` is
ignored by git. Do not publish what a run writes there.

## Where to get the original materials

- **The paper**: the accepted version of November 2017, https://researchonline.lse.ac.uk/id/eprint/87218/. The journal version is
  https://doi.org/10.1162/rest_a_00754 (Review of Economics and Statistics 100(5)).
- **The authors' archive** (Stata code, public inputs, tables and figures, CC0 1.0, 164 MB, no sign-in): Harvard Dataverse,
  https://doi.org/10.7910/DVN/5JWBXU, version 1.2. The list of files used and their checksums are in `improved/inputs/SOURCES.tsv`.
  Extract `robots_at_work.7z` with any 7-zip tool. The folder to point to is the one called `robots_at_work` inside it.
- **The robot counts**: International Federation of Robotics, sold by the Federation. The authors' readme names a contact (p. 1).
  They are not needed here.

## Running

Python 3 with numpy and pandas (run with Python 3.11.11, numpy 1.26.4 and pandas 2.2.3). From `improved/`:

    PKG="<path>/robots_at_work" sh run_all.sh

It takes under a minute. It stops with a one-line message if a file of the archive is missing, and stops if a check that the main
number needs fails. See `improved/README.md` for the scripts.

# Improvement report: Robots at Work

| | |
|---|---|
| Study | Robots at Work |
| Authors | Georg Graetz and Guy Michaels, 2018 |
| Version used | Review of Economics and Statistics 100(5), https://doi.org/10.1162/rest_a_00754, scored through its replication package; page numbers are those of the accepted version of November 2017, https://researchonline.lse.ac.uk/id/eprint/87218/, unless the online appendix of 24 February 2018 is named |
| Census score before | 4 of 7: private data (robot counts of the International Federation of Robotics), and the code needs Stata |
| Census score after | 6 of 7. The project lead ruled on 22 December 2026 that it is 6, and that the code may be public. The main number is computed again and matches; the robot measure is taken as the authors printed it in their figures, since the counts behind it are private. Marks: "our translation", "robot percentiles and zero point read from the authors' figures", "coefficient as typed by the authors" |
| Date | 22 December 2026 |
| Done by | Claude Fable 5.2 (plan), Claude Opus 5.6 (code and checks) and a second Claude Opus 5.6 agent (second check), under the census project's improvement protocol |
| Cost | 4.77 dollars at API list prices: 2.96 for the code and its checks and 1.81 for the second check |

## 1. Summary
The robot counts behind this study are proprietary, and the code needs Stata, a paid program. This work adds a Python
translation that computes value added and hours from the public files in the authors' package, and takes the robot measure
as printed from two figures the authors published. It gives a loss of 3.53 percent in 2007 US value added per hour had
robot use stayed at its 1993 level, against the published 3.5 (Table A10, p. 63), which moves the study from 4 to
6 of 7. The project lead ruled on 22 December 2026 that the score is 6, and that the code may be public. The reason is that the main number
is computed again and matches. Section 4 lists the checks, including the one that fell short, and section 6 the choices made after it.

## 2. What the authors published
- **Harvard Dataverse**, https://doi.org/10.7910/DVN/5JWBXU, version 1.2, 31 October 2019, license CC0 1.0: one archive
  with the Stata code, the public inputs, the tables and the figures. The readme says the robot data are proprietary
  and missing (p. 1). A folder of dummy data holds scrambled copies, which this work did not open. Checked again on 22
  December 2026: no later version.
- **LSE Research Online** (22 December 2026): the accepted article. Table A10 prints the same numbers as the package.
- **The authors' own pages** (22 December 2026): the final online appendix (24 February 2018, 28 pages), and no file of robot counts.
  Its Table A10 (p. 27) prints the same numbers.
- **GitHub, Zenodo and OSF** (18 November 2026): nothing by the authors for this study.
- **The journal's page** refused the script, so its supplementary files were not seen. A later reproduction by other
  authors (https://doi.org/10.1002/jae.3073) also refused the script and was not opened.

## 3. What was improved
All code is in `improved/code/`. It covers the chain that ends in Table A10.

- `01_euklems.py` builds value added per hour in 1993 and 2007 for 14 industries in 17 countries, 238 pairs, from the
  EU KLEMS and Penn World Table files in the package.
- `02_read_figures.py` reads two figures of the package. Each draws one circle for each of the 238 country-industries.
  One figure gives the percentile of the change in robots per hour, which is what the authors' calculation uses. The
  other gives the raw change, and shows which percentile means "no change".
- `03_tie_and_check.py` ties each circle to its country and industry, and tests the values read.
- `04_counterfactual.py` removes the effect of robots (0.35 times the percentile gap to "no change") and adds up the
  industries of each country.

## 4. How it was checked
The agent that wrote the code ran the checks. On 22 December 2026 a second agent ran everything again in a clean copy and
got identical files. It compared the translation line by line with the authors' Stata code, and found no difference that
matters. It added three checks, marked "added" below. No main number moved. The defaults were written down before the main
number was computed.

- **Main number: matches.** 3.5326 against the printed 3.5.
- **Table A10: 36 of 36 cells equal at the printed decimal** (17 countries and the mean, two columns).
- **Mean loss: 5.07 percent, printed 5.1.** The accepted version turns this into 0.37 points of growth a year (abstract and
  p. 30). The journal's abstract and the final online appendix (p. 5) say 0.36. Table A10 is the same in both. The loss
  gives 0.372 as a compound rate and 0.362 when divided by 14 years.
- **Printed means of value added and hours (Tables A2 and A3): 198 of 198 equal.** This check uses no robot data.
- **Each circle belongs to the right country and industry.** The height of a circle is the change in log value added per
  hour. All 238 heights equal ours within 0.0002. The size of each circle also fits the hours share within 1 percent.
- **Percentiles read:** all 238 are whole numbers from 1 to 100 to within 0.004.
- **Regression slopes on the percentiles read: 0.359 and 0.572**, printed 0.36 and 0.57 (Table 1, panel A, columns 1 and 2).
- **Raw robot change, against the printed summary (Table A4).** Smallest and largest value and standard deviation agree. The
  figure cannot show steps finer than 0.0015. The median is 0.0230, printed 0.024. The mean is 0.8972, printed 0.898. Both
  are low by about half a step, as they would be if the drawing cuts positions down to whole steps.
- **Raw robot change by country and by industry (added).** All 31 printed means (Tables A2 and A3, panel B) agree within
  rounding plus one step of the figure, and 30 of 31 within rounding alone.
- **One check fell short of its target.** Percentiles recomputed from the raw changes should equal those read for at
  least 230 of the 238 circles. Only 166 do. In plain words, the raw-change figure cannot reproduce the percentiles by itself.
  Half of the weight lies below a change of 0.024, which is 16 steps of the figure, so many circles share a position and
  cannot be ranked. The 72 misses are all among the 103 circles that share a position.
- **What the positions do allow (added).** This test does not use the percentiles it tests. The 135 circles alone at their
  position all agree. For the other circles the positions give a range, and every percentile read lies inside it. The
  range is up to 15 percentiles wide, so for 94 circles the raw changes support the percentile without fixing it. For these
  the value rests on the percentile figure alone.
- **A second version of the recomputation agrees for all 238.** It ranks circles at one position by the percentile read, and
  ties them when it is the same. It leans on the values it tests, so it shows consistency, not proof.
- **The zero point (added).** With the zero percentile one lower, 3 of the 36 cells of Table A10 match. With one higher, 2
  match. With the default all 36 do. The default came from a rule fixed in advance, not from this comparison.

## 5. What it does not do
- It does not compute the robot measure from robot counts. Those stay private, and the figure values are taken as printed.
- The percentiles come from the same authors' run as Table A10. They are whole numbers and are read without error, so a
  close match was to be expected once the rest was right. The match tests the public data, the formula, the weights and the
  zero point. It is not an independent test of the robot data. An error of the authors in the robot counts would pass
  through unseen.
- It does not estimate the coefficient 0.35. That needs wage and capital data, which were not translated.
- It does not reproduce the instrumental variable estimates or the other tables.
- It says nothing on whether 0.35 is the right effect of robots. Its standard error is 0.17 (Table A8).
- Stata was not run.

## 6. Choices the paper does not state
All are in `improved/out/choices.tsv`. The ones that matter most:

- **Which percentile means "no change".** The authors average the percentile of country-industries with exactly zero
  change. Here it is the percentile shared by the largest group of circles at zero: 27 of the 42 circles within 0.0015
  of zero. No other group there has more than 4. One percentile lower would give 3.61 for the United States, one higher
  3.45, which also rounds to 3.5. The United States number alone does not settle the choice. The whole table does (section 4).
- **The coefficient.** 0.35, as the authors' code has it. The article gives the same value and its source (p. 29,
  footnote 52; online appendix p. 5).
- **Main output.** The United States row, by the census rule for studies of several countries. The authors stress the
  average of 17 countries, which also matches.
- **Three checks were corrected after a first run, all before the main number was computed.** The "Mean" line of the
  industry tables covers 27 industries, not 14, because the authors' file keeps 13 industries without robot data. With 14 industries, 6 of the 198 means missed. The
  script first asked the mean robot change to equal 0.898 at three decimals, and it failed with 0.8972. The test was put
  back to the plan's rule, a gap of at most 0.001. The second version of the percentile recomputation first tied only the
  circles at zero, and 229 of 238 agreed. It now ties all circles that share a position and a percentile. None of the three
  enters the main number.

## 7. How to get the data
All inputs are in one public archive, without sign-in: https://doi.org/10.7910/DVN/5JWBXU, license CC0 1.0 (164 MB). The
checksums are in `inputs/SOURCES.tsv`. The robot counts are held by the International Federation of
Robotics, and the authors' readme names a contact there (p. 1). They were not obtained and are not needed here.
This repository holds no data and no value read from the figures. The authors posted the two figures under CC0 1.0, but the values they draw
derive from the Federation's counts, which it sells. A run writes those values to `improved/data/` on the reader's own machine, and git ignores
that folder. Two tables that repeat the authors' printed values row by row (`out/check_means.csv`, `out/table_a10.csv`) are also written by
the run and are not kept here.

## 8. How to run it
Python 3 with numpy and pandas. Run with Python 3.11.11, numpy 1.26.4 and pandas 2.2.3.

From the folder `improved/`:

```
PKG="<path>/robots_at_work" sh run_all.sh
```

`PKG` is the folder inside the authors' archive. The run takes under a minute. It stops with a one-line message if a file of the archive is missing, and stops if a check the main number
needs fails.

## 9. Files
- original/: none. The authors' package is at the address in section 7.
- `README.md` (top): what this is, where to get the original materials, how to run.
- `.gitignore`: what a run writes and git ignores.
- `improved/` (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts; `out/`, the choices (`choices.tsv`), the results
  and the checks (`check_figures.txt`, `check_tie.txt`, `check_table_a10.txt`, `sensitivity_zero_percentile.csv`); `inputs/SOURCES.tsv`,
  the list of files to download.

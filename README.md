# Reproducing data in "Association of sleep quality and inner-ear–specific biomarkers Otolin-1 and otoconin-90 with disease severity in benign paroxysmal positional vertigo" with a random number generator

**Summary**
- The supplementary workbook `Table_1.xlsx` has 536 participant rows (268 BPPV patients, 268 controls). **All 3,752 cells** of its eight data columns are reproduced by one run of NumPy's legacy generator seeded with 42, drawing the columns in order.
- The generator's parameters are the numbers printed in the paper's Table 1: the "mean ± SD" of age, BMI, PSQI and DHI, and the medians of the two serum biomarkers.
- The paper presents the participants as enrolled patients and healthy volunteers who completed questionnaires and gave blood. It does not say any value was simulated.
- The workbook's own statistics differ from Table 1, and the associations reported in Tables 2–5 are absent from it (see *Supporting observations*).

## Paper

Li K., He Y.-H., Pan S.-J., Zhao Y.-Z. "Association of sleep quality and inner-ear–specific biomarkers Otolin-1 and otoconin-90 with disease severity in benign paroxysmal positional vertigo." *Frontiers in Medicine* 2026; 13: 1769063.
[doi:10.3389/fmed.2026.1769063](https://doi.org/10.3389/fmed.2026.1769063) · [Europe PMC](https://europepmc.org/article/PMC/PMC12982452).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`Table_1.xlsx` is listed under Supplementary material. The Data availability statement says: "The original contributions presented in the study are included in the article/Supplementary material, further inquiries can be directed to the corresponding author." The paper does not describe the workbook itself. `table_1.csv` is its one sheet, transcribed unchanged (columns `Group, Age, Sex, BMI, Disease_duration_months, PSQI, DHI, Otolin1_ng_ml, OC90_ng_ml`; rows 2–269 BPPV, 270–537 Control; disease duration and DHI exist only for BPPV rows).

What the paper says about these people (Materials and methods, *Study design and study population*): "A total of 268 consecutive patients with BPPV were recruited between January 2022 and June 2024 from the outpatient clinics, inpatient wards, and vertigo specialty center of The Fifth Affiliated Hospital of Zhengzhou University", and "The control group consisted of 268 healthy volunteers recruited during the same period from the health examination center or community health screening programs." Age, BMI, PSQI and DHI are described as measured or self-reported at enrolment, and serum Otolin-1 and OC90 as ELISA results ("All samples were measured in duplicate"). Table 1 reports the columns as "mean ± standard deviation" or "median (interquartile range)".

## Finding

```python
import numpy as np

np.random.seed(42)
for group in ("BPPV", "Control"):
    age  = np.clip(np.random.normal(53.47, 11.26, 268), 18, 85)      # Control: normal(52.88, 10.94)
    u    = np.random.random_sample(268)                              # Sex = "Male" where u < 0.29 (Control: 0.30)
    bmi  = np.clip(np.random.normal(22.84, 3.12, 268), 16, None)     # Control: normal(23.06, 3.25)
    dur  = np.random.gamma(2, 2, 268)                                # BPPV only
    psqi = np.clip(np.random.normal(8.42, 3.11, 268), 1, None)       # Control: normal(5.36, 2.42), lower bound 0
    dhi  = np.clip(np.random.normal(46.75, 18.92, 268), 0, None)     # BPPV only
    oto  = np.random.lognormal(np.log(6.38), 0.35, 268)              # Control: median 3.94, sigma 0.30
    oc90 = np.random.lognormal(np.log(12.64), 0.40, 268)             # Control: median 7.58, sigma 0.35
```

- **Whole columns, in order.** Each group's columns are consecutive draws from the one stream: BPPV first (Age, Sex, BMI, Disease duration, PSQI, DHI, Otolin-1, OC90), then the controls (the same, without duration and DHI). Row *i* of a group takes element *i* of each column.
- **Normal columns.** The mean and SD are the "mean ± SD" printed in Table 1 (age 53.47 ± 11.26 and 52.88 ± 10.94; BMI 22.84 ± 3.12 and 23.06 ± 3.25; PSQI 8.42 ± 3.11 and 5.36 ± 2.42; DHI 46.75 ± 18.92). Cells are not rounded.
- **Biomarkers.** Lognormal, with the median printed in Table 1 (6.38, 12.64, 3.94, 7.58 ng/mL). The sigmas (0.35, 0.40, 0.30, 0.35) are not printed in the paper.
- **Disease duration.** Gamma with shape 2 and scale 2. Table 1 prints a median and range for it, but not these parameters.
- **Sex.** Uniform draws compared with a cut-off (equivalent to `np.random.choice(["Male", "Female"], p=[0.29, 0.71])`). Any cut-off in (0.2857, 0.2932] reproduces the BPPV column and any in (0.2994, 0.3128) the controls; 0.29 and 0.30 are the roundest.
- **Bounds.** 18 cells sit exactly at a bound where the raw draw lay beyond it: age 18 and 85 (BPPV), BMI 16, PSQI 1 (BPPV) and 0 (controls), DHI 0. Bounds that no cell reaches (for example the upper limit of control age) cannot be determined.
- The paper does not say that any of these values were simulated.

`python replay.py` (NumPy only) regenerates every cell, writes `compare.csv` and exits non-zero on any mismatch. Numeric cells are compared to within 1e-9; the largest difference is 1.4e-14, which is the last digit of the stored cell. It prints:

    3752 of 3752 cells reproduced (numeric cells within 1e-09 of the generator; 1933 of them identical to the last bit).

`Rscript replay.R` rebuilds NumPy's stream by hand in base R (the paper says R and SPSS were used) and prints `3752 of 3752 cells reproduced in R (NumPy's seed-42 stream, rebuilt by hand).`

## Published vs generated values

First and last row of each group (4 decimals; spreadsheet row numbers). All 8 columns and all rows are in `compare.csv`.

<table>
<tr><th>row</th><th>group</th><th></th><th>Age</th><th>Sex</th><th>BMI</th><th>Disease_duration_months</th><th>PSQI</th><th>DHI</th><th>Otolin1_ng_ml</th><th>OC90_ng_ml</th></tr>
<tr><td>2</td><td>BPPV</td><td>published</td><td>59.0630</td><td>Female</td><td>22.4895</td><td>4.5025</td><td>12.3005</td><td>74.2750</td><td>8.3804</td><td>12.7575</td></tr>
<tr><td></td><td></td><td>generated</td><td>59.0630</td><td>Female</td><td>22.4895</td><td>4.5025</td><td>12.3005</td><td>74.2750</td><td>8.3804</td><td>12.7575</td></tr>
<tr><td>269</td><td>BPPV</td><td>published</td><td>37.3666</td><td>Male</td><td>19.7875</td><td>2.6283</td><td>9.2845</td><td>16.3573</td><td>6.5586</td><td>22.6636</td></tr>
<tr><td></td><td></td><td>generated</td><td>37.3666</td><td>Male</td><td>19.7875</td><td>2.6283</td><td>9.2845</td><td>16.3573</td><td>6.5586</td><td>22.6636</td></tr>
<tr><td>270</td><td>Control</td><td>published</td><td>34.0621</td><td>Female</td><td>20.5738</td><td>–</td><td>8.6992</td><td>–</td><td>3.6661</td><td>8.1297</td></tr>
<tr><td></td><td></td><td>generated</td><td>34.0621</td><td>Female</td><td>20.5738</td><td>–</td><td>8.6992</td><td>–</td><td>3.6661</td><td>8.1297</td></tr>
<tr><td>537</td><td>Control</td><td>published</td><td>52.3800</td><td>Male</td><td>17.9856</td><td>–</td><td>4.6436</td><td>–</td><td>3.1697</td><td>6.7580</td></tr>
<tr><td></td><td></td><td>generated</td><td>52.3800</td><td>Male</td><td>17.9856</td><td>–</td><td>4.6436</td><td>–</td><td>3.1697</td><td>6.7580</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 1 matches the recipe, not the workbook.** The workbook's own statistics differ from Table 1's printed ones: BPPV age 53.24 ± 11.04 (Table 1 53.47 ± 11.26), control BMI 22.68 ± 3.10 (23.06 ± 3.25), BPPV PSQI 8.34 ± 2.99 (8.42 ± 3.11), BPPV DHI 46.47 ± 18.17 (46.75 ± 18.92). Table 1's disease-duration median is 3.60 (1.20–9.80), against 3.81 (2.16–5.71) in the workbook.
2. **Control sex counts.** Table 1 gives 84 male / 184 female controls. The workbook has 78 / 190, the same counts as the BPPV rows. An uncorrected chi-square on Table 1's own counts gives P = 0.573 (printed 0.447).
3. **Table 1 P-values.** From Table 1's printed means and SDs (n = 268 each), t-tests give 0.539 for age and 0.424 for BMI (printed 0.534 and 0.412). On the workbook rows they are 0.564 and 0.996.
4. **Precision.** 3,191 of 3,216 numeric cells have 14 or more significant digits. 531 of 536 PSQI cells and 266 of 268 DHI cells are not whole numbers, although a PSQI global score and a DHI total are sums of whole-number item scores.
5. **Columns are unrelated.** Among the 21 pairs of BPPV columns (biomarkers logged), the largest |r| is 0.097. PSQI vs DHI r = −0.004; PSQI vs log Otolin-1 r = −0.068.
6. **Tables 2–5 do not follow from the workbook.** Unadjusted models recomputed on the BPPV rows give DHI ~ PSQI β = −0.03 (95% CI −0.76 to 0.70; Table 3: 2.38, 1.81–2.95); log Otolin-1 ~ PSQI β = −0.01 (Table 4: 0.08); DHI ~ log Otolin-1 β = 0.44 (Table 5: 9.42). The workbook's biomarker–BPPV odds ratios are 5.77 and 4.82 per SD of the log biomarker (Table 2: 2.41, 1.96; the paper does not state the scale).

## Not explained

- **How the workbook relates to the paper's analyses.** The workbook reproduces from the generator, but the paper's Tables 2–7 do not follow from it (item 6). The paper does not say which data its regressions used, or whether `Table_1.xlsx` is those data.
- **Control sex counts** (item 2) and Table 1's biomarker quartiles: Otolin-1 BPPV 6.38 (4.92–8.71) vs 6.33 (5.01–8.21) in the workbook, OC90 BPPV 12.64 (9.35–17.18) vs 12.37 (9.36–15.97).
- **Table 1 rows with no workbook column:** affected canal and recurrent BPPV.
- **Choices inside the recipe.** The sigmas, the sex cut-offs, the gamma scale and the bounds were inferred from the data, not taken from the paper.

## Open checks

- `Data_Sheet_1.pdf` and `Data_Sheet_2.docx` (Supplementary Figure 1, Supplementary Tables 1–3) were not examined; they may describe `Table_1.xlsx`.
- No earlier version (thesis, preprint, conference paper) by these authors was searched for.
- Whether the authors used R, Python or other software to produce `Table_1.xlsx` is unknown.

## Technical notes

NumPy's legacy `normal` uses the polar method, consuming uniform doubles in pairs and caching the second normal. The Sex columns consume 268 uniforms each, and `gamma(2, 2)` consumes normals and uniforms one at a time and leaves a cached normal. Normal columns after them are therefore windows of differently aligned streams. This is why the screen reported its 8 blocks (1,849 values, the kit's table below) at "odd" and "even" positions of a seed-42 stream; the lognormal, gamma and Sex columns are not in its generator index and are covered here. `replay.py` simply calls the NumPy functions in order, so the alignment follows by itself.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table_1.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(52.88, 10.94, 2537)` | — | 2269–2536 | 268 of 268 |
| F1B2 | Table_1.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.normal(53.47, 11.26, 268)` | — | 0–267 | 266 of 266 |
| F1B3 | Table_1.xlsx [Sheet1], column 'DHI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(46.75, 18.92, 1733)` | — | 1465–1732 | 266 of 266 |
| F1B4 | Table_1.xlsx [Sheet1], column 'PSQI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(5.36, 2.42, 3285)` | — | 3017–3284 | 265 of 265 |
| F1B5 | Table_1.xlsx [Sheet1], column 'BMI' | `np.random.seed(42)`, then `np.random.normal(22.84, 3.12, 732)` | — | 464–731 | 263 of 263 |
| F1B6 | Table_1.xlsx [Sheet1], column 'BMI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(23.06, 3.25, 3017)` | — | 2750–3016 | 263 of 263 |
| F1B7 | Table_1.xlsx [Sheet1], column 'PSQI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(8.42, 3.11, 1465)` | — | 1307–1464 | 158 of 158 |
| F1B8 | Table_1.xlsx [Sheet1], column 'PSQI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(8.42, 3.11, 1298)` | — | 1198–1297 | 100 of 100 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table_1.csv` | the published workbook `Table_1.xlsx`, transcribed |
| `replay.py` | regenerates every cell with NumPy and compares it; exits non-zero on any mismatch |
| `replay.R` | the same recipe in base R, rebuilding NumPy's stream |
| `checks.py` | consistency checks against the paper's tables; needs no generator |
| `compare.csv` | published, generated (the generator's exact output) and diff (published − generated) for every cell, written by `replay.py` |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the workbook and the article XML for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was received for this work and/or its publication. This project was supported by Henan Provincial Health Commission (Grant No. LHGJ20240373) and Zhengzhou University (Grant No. XKLMJX202211). The funders had no role in the study design, data collection and analysis, decision to publish, or preparation of the manuscript."

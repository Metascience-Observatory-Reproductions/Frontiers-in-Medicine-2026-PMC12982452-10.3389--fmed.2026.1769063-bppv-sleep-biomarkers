"""Regenerate Table_1.xlsx of PMC12982452 from np.random.seed(42).

Paper: "Association of sleep quality and inner-ear-specific biomarkers Otolin-1 and otoconin-90
with disease severity in benign paroxysmal positional vertigo", Frontiers in Medicine 2026.
https://doi.org/10.3389/fmed.2026.1769063

The supplementary workbook Table_1.xlsx (transcribed in table_1.csv) has 536 rows: 268 patients
with BPPV and then 268 healthy controls. One run of NumPy's legacy generator, seeded with 42,
draws every column, one whole column at a time, BPPV group first and controls second:

    BPPV:     Age, Sex, BMI, Disease_duration_months, PSQI, DHI, Otolin1_ng_ml, OC90_ng_ml
    Control:  Age, Sex, BMI, PSQI, Otolin1_ng_ml, OC90_ng_ml

The parameters are the numbers printed in the paper's Table 1 ("mean ± SD" for age, BMI, PSQI,
DHI; medians for the two biomarkers). Disease duration is gamma(2, 2).

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails to reproduce)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 268
TOL = 1e-9          # published cells are stored as 15-17 significant digits

# --- the generating recipe ---------------------------------------------------------------
# normal(mean, sd) columns: (mean, sd, lower bound, upper bound); None = no bound reached in the data
# The bounds are the values at which the published column piles up (see checks.py, item 4).
PARAMS = {
    "BPPV": {
        "Age": (53.47, 11.26, 18, 85),          # Table 1: 53.47 ± 11.26
        "BMI": (22.84, 3.12, 16, None),         # Table 1: 22.84 ± 3.12
        "PSQI": (8.42, 3.11, 1, None),          # Table 1: 8.42 ± 3.11
        "DHI": (46.75, 18.92, 0, None),         # Table 1: 46.75 ± 18.92
    },
    "Control": {
        "Age": (52.88, 10.94, None, None),      # Table 1: 52.88 ± 10.94
        "BMI": (23.06, 3.25, 16, None),         # Table 1: 23.06 ± 3.25
        "PSQI": (5.36, 2.42, 0, None),          # Table 1: 5.36 ± 2.42
    },
}
# lognormal columns: median and sigma of the log; the medians are the ones printed in Table 1
LOGNORMAL = {
    "BPPV": {"Otolin1_ng_ml": (6.38, 0.35), "OC90_ng_ml": (12.64, 0.40)},      # 6.38, 12.64
    "Control": {"Otolin1_ng_ml": (3.94, 0.30), "OC90_ng_ml": (7.58, 0.35)},    # 3.94, 7.58
}
MALE_P = {"BPPV": 0.29, "Control": 0.30}        # Sex = "Male" where the uniform draw is below this
COLUMNS = ["Age", "Sex", "BMI", "Disease_duration_months", "PSQI", "DHI", "Otolin1_ng_ml", "OC90_ng_ml"]


SEX_U = {}
CLIPPED = []        # (group, column, row index) where the raw draw lies beyond a bound


def normal_col(group, name):
    mean, sd, lo, hi = PARAMS[group][name]
    x = np.random.normal(mean, sd, N)
    y = np.clip(x, lo, hi) if (lo is not None or hi is not None) else x
    CLIPPED.extend((group, name, int(i)) for i in np.flatnonzero(y != x))
    return y


np.random.seed(42)
gen = {}
for group in ("BPPV", "Control"):
    g = {}
    g["Age"] = normal_col(group, "Age")
    u = np.random.random_sample(N)                       # same draws as np.random.choice(..., p=...)
    g["Sex"] = np.where(u < MALE_P[group], "Male", "Female")
    SEX_U[group] = u
    g["BMI"] = normal_col(group, "BMI")
    if group == "BPPV":
        g["Disease_duration_months"] = np.random.gamma(2, 2, N)
    g["PSQI"] = normal_col(group, "PSQI")
    if group == "BPPV":
        g["DHI"] = normal_col(group, "DHI")
    for name, (median, sigma) in LOGNORMAL[group].items():
        g[name] = np.random.lognormal(np.log(median), sigma, N)
    gen[group] = g

# --- compare with the published workbook -------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table_1.csv", encoding="utf-8")))
counter = {"BPPV": 0, "Control": 0}
out, tally, bad = [], {}, []
for n, r in enumerate(rows):
    grp = r["Group"]
    i = counter[grp]
    counter[grp] += 1
    rec = {"row": n + 2, "Group": grp, "index_in_group": i}      # row = spreadsheet row
    for col in COLUMNS:
        pub = r[col]
        if grp not in gen or col not in gen[grp]:
            if pub != "":
                bad.append((n + 2, col))
            rec.update({f"{col}_published": pub, f"{col}_generated": "", f"{col}_diff": ""})
            continue
        g = gen[grp][col][i]
        k = tally.setdefault(col, [0, 0])
        k[1] += 1
        if col == "Sex":
            ok = pub == g
            rec.update({f"{col}_published": pub, f"{col}_generated": str(g), f"{col}_diff": ""})
        else:
            p = float(pub) if pub != "" else float("nan")
            d = p - float(g)
            ok = abs(d) <= TOL
            rec.update({f"{col}_published": pub, f"{col}_generated": repr(float(g)),
                        f"{col}_diff": "0" if d == 0 else f"{d:.2e}"})
        k[0] += ok
        if not ok:
            bad.append((n + 2, col))
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok = sum(v[0] for v in tally.values())
n = sum(v[1] for v in tally.values())
for col in COLUMNS:
    print(f"{col}: {tally[col][0]} of {tally[col][1]} cells reproduced")
exact = sum(1 for r in out for c in COLUMNS if c != "Sex" and r[f"{c}_diff"] == "0")
for g, u in SEX_U.items():
    male = np.array([r["Sex"] == "Male" for r in rows if r["Group"] == g])
    print(f"{g} Sex: any cut-off between {u[male].max():.4f} and {u[~male].min():.4f} separates the draws; {MALE_P[g]} is used")
print(f"{len(CLIPPED)} cells sit at a bound: the raw draw lay beyond it and the published value is the bound.")
if bad:
    print("not reproduced:", bad[:10])
print(f"\n{ok} of {n} cells reproduced (numeric cells within {TOL:g} of the generator; "
      f"{exact} of them identical to the last bit).")
sys.exit(0 if ok == n and not bad else 1)

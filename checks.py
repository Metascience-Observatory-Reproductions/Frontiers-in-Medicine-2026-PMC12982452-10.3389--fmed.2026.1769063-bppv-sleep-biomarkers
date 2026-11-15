"""Consistency checks between Table_1.xlsx (table_1.csv) and the paper's own tables.
No generator is needed.

1. Table 1's printed summaries vs the workbook's own statistics.
2. Table 1's sex counts vs the workbook.
3. Table 1's P-values vs tests run on the workbook.
4. Values piled up at a bound, and cells with more digits than the instruments give.
5. How the workbook's columns relate to each other (Tables 2-6 report associations).
6. Regression coefficients of Tables 3-5 vs the same models on the workbook.

Run:  python checks.py      (numpy and scipy)
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table_1.csv", encoding="utf-8")))


def col(group, name):
    return np.array([float(r[name]) for r in rows if r["Group"] == group and r[name] != ""])


def sex(group):
    return [r["Sex"] for r in rows if r["Group"] == group]


def msd(x):
    return f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"


def med(x):
    q1, m, q3 = np.percentile(x, [25, 50, 75])
    return f"{m:.2f} ({q1:.2f}–{q3:.2f})"


print("1. Table 1 summaries (printed) vs the workbook's own statistics")
print(f"{'':<26}{'group':<9}{'Table 1':<22}{'workbook':<22}")
for name, label, g, printed in [
    ("Age", "Age", "BPPV", "53.47 ± 11.26"), ("Age", "Age", "Control", "52.88 ± 10.94"),
    ("BMI", "BMI", "BPPV", "22.84 ± 3.12"), ("BMI", "BMI", "Control", "23.06 ± 3.25"),
    ("PSQI", "PSQI", "BPPV", "8.42 ± 3.11"), ("PSQI", "PSQI", "Control", "5.36 ± 2.42"),
    ("DHI", "DHI", "BPPV", "46.75 ± 18.92"),
]:
    print(f"{label:<26}{g:<9}{printed:<22}{msd(col(g, name)):<22}")
for name, label, g, printed in [
    ("Disease_duration_months", "Disease duration, months", "BPPV", "3.60 (1.20–9.80)"),
    ("Otolin1_ng_ml", "Serum Otolin-1", "BPPV", "6.38 (4.92–8.71)"),
    ("Otolin1_ng_ml", "Serum Otolin-1", "Control", "3.94 (3.12–5.06)"),
    ("OC90_ng_ml", "Serum otoconin-90", "BPPV", "12.64 (9.35–17.18)"),
    ("OC90_ng_ml", "Serum otoconin-90", "Control", "7.58 (5.94–9.66)"),
]:
    print(f"{label:<26}{g:<9}{printed:<22}{med(col(g, name)):<22}")

print("\n2. Sex counts: Table 1 vs workbook")
for g, (tm, tf) in {"BPPV": (78, 190), "Control": (84, 184)}.items():
    s = sex(g)
    print(f"   {g:<8} Table 1 male/female {tm}/{tf}   workbook {s.count('Male')}/{s.count('Female')}")
chi_table = stats.chi2_contingency([[78, 190], [84, 184]], correction=False)[1]
chi_data = stats.chi2_contingency([[sex('BPPV').count('Male'), sex('BPPV').count('Female')],
                                   [sex('Control').count('Male'), sex('Control').count('Female')]], correction=False)[1]
print(f"   chi-square P from Table 1's counts {chi_table:.3f} (printed 0.447); from the workbook's counts {chi_data:.3f}")

print("\n3. Table 1 P-values, recomputed from the workbook (independent t-test; Mann-Whitney for biomarkers)")
summ = {"Age": ((53.47, 11.26), (52.88, 10.94)), "BMI": ((22.84, 3.12), (23.06, 3.25)), "PSQI": ((8.42, 3.11), (5.36, 2.42))}
for name, printed in [("Age", "0.534"), ("BMI", "0.412"), ("PSQI", "< 0.001")]:
    t = stats.ttest_ind(col("BPPV", name), col("Control", name))
    (m1, s1), (m2, s2) = summ[name]
    ts = stats.ttest_ind_from_stats(m1, s1, 268, m2, s2, 268)
    print(f"   {name:<14} printed {printed:<8} t-test from Table 1's printed mean ± SD (n = 268 each) P = {ts.pvalue:.3g};"
          f" on the workbook P = {t.pvalue:.3g}")
for name in ("Otolin1_ng_ml", "OC90_ng_ml"):
    u = stats.mannwhitneyu(col("BPPV", name), col("Control", name))
    print(f"   {name:<14} printed < 0.001 workbook Mann-Whitney P = {u.pvalue:.3g}")

print("\n4. Values at a bound, and precision")
for g, name in [("BPPV", "Age"), ("BPPV", "BMI"), ("BPPV", "PSQI"), ("BPPV", "DHI"),
                ("Control", "Age"), ("Control", "BMI"), ("Control", "PSQI")]:
    x = col(g, name)
    print(f"   {g:<8}{name:<6} min {x.min():g} ({np.sum(x == x.min())} cells), max {x.max():g} ({np.sum(x == x.max())} cells)")
for name in ("PSQI", "DHI"):
    x = np.concatenate([col("BPPV", name), col("Control", name)])
    print(f"   {name}: {np.sum(x != np.round(x))} of {len(x)} cells are not whole numbers")
print("   (a PSQI global score and a DHI total are sums of whole-number item scores)")
allnum = [r[c] for r in rows for c in ("Age", "BMI", "Disease_duration_months", "PSQI", "DHI", "Otolin1_ng_ml", "OC90_ng_ml") if r[c] != ""]
digits = [len(v.replace(".", "").replace("-", "").lstrip("0")) for v in allnum]
print(f"   significant digits per numeric cell: median {int(np.median(digits))}, "
      f"{sum(d >= 14 for d in digits)} of {len(digits)} cells have 14 or more")

print("\n5. Correlations between columns (BPPV rows; absolute values)")
B = {c: col("BPPV", c) for c in ("Age", "BMI", "Disease_duration_months", "PSQI", "DHI", "Otolin1_ng_ml", "OC90_ng_ml")}
B["Otolin1_ng_ml"], B["OC90_ng_ml"] = np.log(B["Otolin1_ng_ml"]), np.log(B["OC90_ng_ml"])
names = list(B)
cm = np.corrcoef([B[c] for c in names])
pairs = sorted(((abs(cm[i, j]), names[i], names[j]) for i in range(len(names)) for j in range(i)), reverse=True)
print(f"   largest |r| among the 21 pairs (log biomarkers): {pairs[0][0]:.3f} ({pairs[0][1]} / {pairs[0][2]}); "
      f"{sum(p[0] < 0.11 for p in pairs)} of 21 pairs below 0.11")
print(f"   PSQI vs DHI r = {cm[names.index('PSQI'), names.index('DHI')]:.3f}"
      f"; PSQI vs log Otolin-1 r = {cm[names.index('PSQI'), names.index('Otolin1_ng_ml')]:.3f}"
      f"; log Otolin-1 vs DHI r = {cm[names.index('Otolin1_ng_ml'), names.index('DHI')]:.3f}")


def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    s2 = res @ res / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    t = beta[1] / se[1]
    return beta[1], beta[1] - 1.96 * se[1], beta[1] + 1.96 * se[1], 2 * stats.t.sf(abs(t), len(y) - X.shape[1])


print("\n6. Regression coefficients, Tables 3-5 (unadjusted), recomputed on the workbook's BPPV rows")
lo, lc = B["Otolin1_ng_ml"], B["OC90_ng_ml"]
for label, y, x, printed in [
    ("Table 3: DHI ~ PSQI", B["DHI"], B["PSQI"], "2.38 (1.81–2.95)"),
    ("Table 4: log Otolin-1 ~ PSQI", lo, B["PSQI"], "0.08 (0.05–0.11)"),
    ("Table 4: log OC90 ~ PSQI", lc, B["PSQI"], "0.06 (0.03–0.09)"),
    ("Table 5: DHI ~ log Otolin-1", B["DHI"], lo, "9.42 (6.21–12.63)"),
    ("Table 5: DHI ~ log OC90", B["DHI"], lc, "7.15 (4.02–10.28)"),
]:
    b, l, h, p = ols(y, [x])
    print(f"   {label:<30} printed {printed:<18} workbook {b:.2f} ({l:.2f}–{h:.2f}), P = {p:.3f}")


def logit(y, X):
    X = np.column_stack([np.ones(len(y))] + X)
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ (X * (p * (1 - p))[:, None])
        b = b + np.linalg.solve(H, X.T @ (y - p))
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return np.exp(b[1]), np.exp(b[1] - 1.96 * se[1]), np.exp(b[1] + 1.96 * se[1])


yy = np.r_[np.ones(268), np.zeros(268)]
for label, name, printed in [("Table 2 (Model 1): log Otolin-1", "Otolin1_ng_ml", "2.41 (1.78–3.26)"),
                             ("Table 2 (Model 1): log OC90", "OC90_ng_ml", "1.96 (1.44–2.68)")]:
    x = np.log(np.r_[col("BPPV", name), col("Control", name)])
    o, l, h = logit(yy, [x])
    z = (x - x.mean()) / x.std(ddof=1)
    o2, l2, h2 = logit(yy, [z])
    print(f"   {label:<30} printed OR {printed:<17} workbook OR {o:.2f} ({l:.2f}–{h:.2f}) per unit of log, "
          f"{o2:.2f} ({l2:.2f}–{h2:.2f}) per SD (the paper does not say which scale)")

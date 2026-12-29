"""Housing assistance (subfunction 604): share of dollars by age, 1977-2025.

Follows the SNAP rule: each home's benefit is split evenly among everyone who lives there, children included.
Every home counts equally, because no source gives actual subsidy dollars by family size for every year.
Source: Census Bureau's Current Population Survey (CPS), several years pooled. Years between pools are a straight line.
The survey first asked in 1980, so earlier years use the first pool; the last pool is held flat to 2025.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
AGES = ("under26", "26_64", "65plus")
cps = list(csv.DictReader(open(os.path.join(ROOT, "data/raw/housing/cps_housing_aid_by_age.csv"))))
PERIODS = [(1980, 1983), (1984, 1987), (1989, 1995), (1998, 2004), (2007, 2010), (2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026)]
def pooled(a, b, column):                     # each survey year gets equal weight
    out = []
    for y in range(a, b + 1):
        v = [float(r[column]) for r in cps if int(r["survey_year"]) == y and r[column]]
        if v: out.append([x / sum(v) for x in v])
    return [sum(c) / len(out) for c in zip(*out)] if out else None
pool = {(a + b) / 2: pooled(a, b, "homes") for a, b in PERIODS}
for a, b in PERIODS:
    print(a, b, *(f"{c} " + " ".join(f"{100 * x:.1f}" for x in v) + " |" for c in ("homes", "people", "census_value") if (v := pooled(a, b, c))))
def line(y):
    ks = sorted(pool); y = min(max(y, ks[0]), ks[-1])
    lo, hi = max(k for k in ks if k <= y), min(k for k in ks if k >= y)
    f = 0 if lo == hi else (y - lo) / (hi - lo)
    return [p + f * (q - p) for p, q in zip(pool[lo], pool[hi])]
with open(os.path.join(ROOT, "data/processed/housing_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "fiscal_year", "under26", "age26_64", "age65plus"])
    for y in range(1977, 2026): w.writerow(["housing", y, *(round(x, 5) for x in line(y))])

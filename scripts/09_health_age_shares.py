"""Medicare and Medicaid: share of spending going to each age group, 1977-2025.

Benchmarks, straight-line in between:
  1977, 1987, 1996, 1999   federal health accounts, spending by age and payer
  2002, 2004, ..., 2020    CMS health accounts by age, current edition
After 2020:
  Medicare  MedPAC's share for people under 65 (2021-2023)
  Medicaid  the 2020 CMS shares, moved by MACPAC's yearly change in the child and aged shares (2021-2024)
The latest available year is held after that.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
read = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p))))

# share of spending in four bands: 0-18, 19-44, 45-64, 65+
band = {"medicare": {}, "medicaid": {}}
hist = read("data/raw/health_by_age/historical_by_age.csv")
for r in hist:
    kids, adults, old = float(r["age0_18"]), float(r["age19_64"]), float(r["age65plus"])
    if r["age19_44"]:
        young = float(r["age19_44"])
    else:                                       # 1977 gives only 19-64, so split it as in 1987
        s = next(x for x in hist if x["year"] == "1987" and x["program"] == r["program"])
        young = adults * float(s["age19_44"]) / float(s["age19_64"])
    t = kids + adults + old
    band[r["program"]][int(r["year"])] = [kids / t, young / t, (adults - young) / t, old / t]
cms = [r for r in read("data/raw/cms/nhe_age_detailed.csv") if r["Sex"] == "Total" and r["Service"] == "Total Personal Health Care"]
for payer in ("Medicare", "Medicaid"):
    a = {r["Age Group"]: r for r in cms if r["Payer"] == payer}
    for y in range(2002, 2021, 2):
        v = [float(a[g][str(y)]) for g in ("0-18", "19-44", "45-64", "65-84", "85+")]
        band[payer.lower()][y] = [x / sum(v) for x in (v[0], v[1], v[2], v[3] + v[4])]

recent = {(r["series"], int(r["year"])): float(r["percent"]) / 100 for r in read("data/raw/health_by_age/recent_medpac_macpac.csv")}
base = band["medicaid"][2020]
for y in range(2021, 2025):
    kids = base[0] * recent["medicaid_child", y] / recent["medicaid_child", 2020]
    old = base[3] * recent["medicaid_aged", y] / recent["medicaid_aged", 2020]
    rest = 1 - kids - old
    band["medicaid"][y] = [kids, rest * base[1] / (base[1] + base[2]), rest * base[2] / (base[1] + base[2]), old]

under65 = {y: 1 - b[3] for y, b in band["medicare"].items()}
under65.update({y: recent["medicare_under65", y] for y in (2021, 2022, 2023)})

def line(d, y):                                 # straight line between benchmark years, flat after the last
    ks = sorted(d)
    if y >= ks[-1]: return d[ks[-1]]
    lo = max(k for k in ks if k <= y); hi = min(k for k in ks if k >= y)
    w = 0 if hi == lo else (y - lo) / (hi - lo)
    f = lambda a, b: a + w * (b - a)
    return [f(a, b) for a, b in zip(d[lo], d[hi])] if isinstance(d[lo], list) else f(d[lo], d[hi])

# Medicare under 26: Wharton's own split of the under-65 share (0.2878 of 16.2 points)
YOUNG = 0.002877558 / 0.162
rows = []
for y in range(1977, 2026):
    u = line(under65, y)
    rows.append(["medicare", y, round(u * YOUNG, 5), round(u * (1 - YOUNG), 5), round(1 - u, 5)])
    k, a, b, o = line(band["medicaid"], y)      # Wharton's rule: 19-25 is 7 of the 26 years in 19-44
    rows.append(["medicaid", y, round(k + a * 7 / 26, 5), round(a * 19 / 26 + b, 5), round(o, 5)])
rows.sort()
with open(os.path.join(ROOT, "data/processed/health_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "fiscal_year", "under26", "age26_64", "age65plus"]); w.writerows(rows)
for r in rows:
    if r[1] in (1977, 1987, 1996, 1999, 2002, 2010, 2020, 2021, 2022, 2023, 2024, 2025): print(*r)

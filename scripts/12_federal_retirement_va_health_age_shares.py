"""Federal retirement (subfunction 602), veterans' health care (703), and state and local pensions: dollars by age, 1977-2025.

Federal retirement = civil service + military, weighted by OMB outlays each year.
  Civil service  1979: annuitants by age (Social Security Bulletin). From 1988: pension dollars by age in the Census
                 Bureau's Current Population Survey (CPS), several years pooled.
  Military       1977: estimate from older retirees in the 1989 CPS. 1988-2003: CPS. 2010, 2014, 2018: DoD retired pay
                 by age. 2022: DoD retirees by age.
State and local pensions = pension dollars by age in the CPS, the same surveys and pooling as civil service. Nothing was
found before 1988, so 1977-1990 use the 1988-1994 share.
Veterans' health = share of VA health spending on people 65+: 1977, 1978, 2000 and 2019. Under 26: Wharton's own split of
the under-65 share.
Years between benchmarks are a straight line; the ends are held flat.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
read = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p))))
def line(d, y):
    ks = sorted(d)
    if y <= ks[0]: return d[ks[0]]
    if y >= ks[-1]: return d[ks[-1]]
    lo, hi = max(k for k in ks if k <= y), min(k for k in ks if k >= y)
    return d[lo] if lo == hi else d[lo] + (y - lo) / (hi - lo) * (d[hi] - d[lo])
bench = {(int(r["year"]), r["item"]): float(r["value"]) for r in read("data/raw/retirement/other_benchmarks.csv")}
cps = read("data/raw/retirement/cps_government_pensions_by_age.csv")
def pooled(system, a, b, group):
    s = [r for r in cps if r["system"] == system and a <= int(r["income_year"]) <= b]
    # each year gets equal weight, so later years with bigger dollars do not dominate
    out = []
    for y in {r["income_year"] for r in s}:
        t = {r["age_group"]: float(r["dollars"]) for r in s if r["income_year"] == y}
        out.append(t[group] / sum(t.values()))
    return sum(out) / len(out)
PERIODS = [(1988, 1994), (1997, 2003), (2006, 2009), (2010, 2013), (2014, 2017), (2018, 2021), (2022, 2025)]
mid = lambda p: (p[0] + p[1]) / 2
civil = {1979: bench[1979, "civil_service_annuitants_65plus"], **{mid(p): pooled("civil", *p, "65plus") for p in PERIODS}}
local = {mid(p): pooled("state_local", *p, "65plus") for p in PERIODS}
mil = {1977: bench[1977, "military_retirees_65plus_estimated"], **{mid(p): pooled("military", *p, "65plus") for p in PERIODS[:2]}}
for r in read("data/raw/retirement/military_retirees_65plus.csv"):
    pay = r["monthly_pay_65plus_k"]
    mil[int(r["fiscal_year"])] = float(pay) / float(r["monthly_pay_all_k"]) if pay else float(r["paid_65plus"]) / float(r["paid_all"])
young = {s: sum(pooled(s, *p, "under26") for p in PERIODS) / len(PERIODS) for s in ("civil", "military", "state_local")}
print("state and local 65+", {k: round(v, 3) for k, v in sorted(local.items())})
print("civil 65+", {k: round(v, 3) for k, v in sorted(civil.items())}); print("military 65+", {k: round(v, 3) for k, v in sorted(mil.items())})
print("under 26", {k: round(v, 4) for k, v in young.items()}, "| check: military CPS 2006-2009", round(pooled("military", 2006, 2009, "65plus"), 3), "2018-2021", round(pooled("military", 2018, 2021, "65plus"), 3))
omb = {r["series"]: r for r in read("data/processed/federal_payments_for_individuals.csv") if r["measure"] == "total"}
sub = {r["series"][:3]: r for r in read("data/processed/federal_by_subfunction.csv")}
va = {1977: bench[1977, "va_health_spending_65plus"], 1978: bench[1978, "va_health_spending_65plus"],
      2000: bench[2000, "va_health_spending_65plus_billions"] * 1000 / float(sub["703"]["2000"]), 2019: bench[2019, "va_health_spending_65plus"]}
print("VA health 65+", {k: round(v, 3) for k, v in va.items()})
YOUNG_VA = 0.060444444 / (1 - 0.491)            # Wharton: under-26 part of the under-65 share
rows = []
for y in range(1977, 2026):
    c, m = float(omb["Civil service retirement"][str(y)]), float(omb["Military retirement"][str(y)])
    old = (line(civil, y) * c + line(mil, y) * m) / (c + m); kid = (young["civil"] * c + young["military"] * m) / (c + m)
    rows.append(["federal_retirement", y, round(kid, 5), round(1 - old - kid, 5), round(old, 5)])
    old = line(local, y); rows.append(["state_local_pensions", y, round(young["state_local"], 5), round(1 - old - young["state_local"], 5), round(old, 5)])
    v = line(va, y); rows.append(["va_health", y, round((1 - v) * YOUNG_VA, 5), round((1 - v) * (1 - YOUNG_VA), 5), round(v, 5)])
rows.sort()
with open(os.path.join(ROOT, "data/processed/retirement_va_health_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "fiscal_year", "under26", "age26_64", "age65plus"]); w.writerows(rows)
for r in rows:
    if r[1] in (1977, 1990, 2000, 2010, 2025): print(*r)

"""SNAP and TANF/AFDC: share of benefits going to each age group, 1977-2025.

SNAP, in two steps:
 1. USDA splits benefits into children (0-17), adults 18-59 and people 60+.
      1998-2024  benefit dollars from USDA's yearly reports
      1980-1997  recipients from HHS, times the 1998 benefit per person of each group
 2. Move 18-25 out of "18-59" and 60-64 out of "60+". Exact ages in USDA's 2020-2024 records show how much more a
    resident aged 18-25 receives than one aged 26-59, and one aged 60-64 than one aged 65+. Those two ratios are
    applied to each year's Census population.
TANF: child recipients go to under 26 and adults to 26-64, as Wharton does.
Missing years are a straight line between neighbors; the ends are held flat.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
read = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p))))
def line(d, y):
    ks = sorted(d)
    if y <= ks[0]: return d[ks[0]]
    if y >= ks[-1]: return d[ks[-1]]
    lo, hi = max(k for k in ks if k <= y), min(k for k in ks if k >= y)
    return d[lo] if lo == hi else [a + (y - lo) / (hi - lo) * (b - a) for a, b in zip(d[lo], d[hi])]

one = {}
for r in read("data/processed/population_single_age.csv"): one.setdefault(int(r["year"]), {})[int(r["age"])] = int(r["people"])
pop = lambda y, a, b: sum(v for k, v in one[y].items() if a <= k <= b)

usda = {int(r["fiscal_year"]): r for r in read("data/raw/snap/usda_participants_benefits_by_age.csv")}
three = {}
for y, r in usda.items():
    v = [float(r[k]) for k in ("children_ben", "adults_18_59_ben", "age60plus_ben")]
    three[y] = [x / sum(v) for x in v]
first = usda[1998]
per_person = [float(first[b]) / float(first[n]) for b, n in (("children_ben", "children_k"), ("adults_18_59_ben", "adults_18_59_k"), ("age60plus_ben", "age60plus_k"))]
for r in read("data/raw/snap/hhs_recipients_by_age.csv"):
    y = int(r["fiscal_year"])
    if y < 1998 and r["age0_17_k"][:1].isdigit():
        v = [float(r[k]) * p for k, p in zip(("age0_17_k", "age18_59_k", "age60plus_k"), per_person)]
        three[y] = [x / sum(v) for x in v]

rec = {}
for r in read("data/raw/snap/qc_records_by_age.csv"): rec.setdefault(int(r["fiscal_year"]), {})[int(r["age"])] = float(r["benefit_dollars_per_month"])
ben = lambda y, a, b: sum(v for k, v in rec[y].items() if a <= k <= b)
rate = lambda y, a, b: ben(y, a, b) / pop(y, a, b)
mean = lambda x: sum(x) / len(x)
YOUNG = mean([rate(y, 18, 25) / rate(y, 26, 59) for y in rec])
NEAR = mean([rate(y, 60, 64) / rate(y, 65, 200) for y in rec])
print("benefits per resident: 18-25 vs 26-59 =", round(YOUNG, 3), "; 60-64 vs 65+ =", round(NEAR, 3))

def snap(y):
    kids, adults, old = line(three, y)
    a = pop(y, 18, 25) * YOUNG; young = a / (a + pop(y, 26, 59))
    b = pop(y, 60, 64) * NEAR; near = b / (b + pop(y, 65, 200))
    return kids + adults * young, adults * (1 - young) + old * near, old * (1 - near)
for y in rec:                                   # exact answer from the records, next to the method's answer
    T = ben(y, 0, 200); e = (ben(y, 0, 25) / T, ben(y, 26, 64) / T, ben(y, 65, 200) / T); m = snap(y)
    print("check", y, "records", [round(x, 3) for x in e], "method", [round(x, 3) for x in m])
    assert max(abs(a - b) for a, b in zip(e, m)) < .015

tanf = {int(r["fiscal_year"]): [float(r["children_k"]) / (float(r["children_k"]) + float(r["adults_k"]))] for r in read("data/raw/tanf/hhs_recipients.csv")}
rows = []
for y in range(1977, 2026):
    k = line(tanf, y)[0]
    rows += [["snap", y, *(round(x, 5) for x in snap(y))], ["tanf", y, round(k, 5), round(1 - k, 5), 0]]
rows.sort()
with open(os.path.join(ROOT, "data/processed/snap_tanf_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "fiscal_year", "under26", "age26_64", "age65plus"]); w.writerows(rows)
for r in rows:
    if r[1] in (1977, 1980, 1985, 1990, 1997, 1998, 2001, 2010, 2020, 2025): print(*r)
y = 2001; b = pop(y, 60, 64) * NEAR; print("2001 share of 60+ dollars going to 60-64:", round(b / (b + pop(y, 65, 200)), 3))

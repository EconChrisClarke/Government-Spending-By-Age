"""Four smaller programs: share of dollars by age, 1977-2025.

ACA premium credits     Marketplace enrollees by age (CMS, HHS) times the federal premium-by-age curve, every year from 2014.
College aid (502)       Pell Grant recipients by age to 2013; federal grant dollars by age, 2016-2024 (Education Department).
Veterans' education     1976: ages of veterans in college (CBO). From 1988: VA education dollars by age in the CPS, years pooled.
WIC and CSFP            Infants and children count as under 26. Women by age: USDA, with ages 18-34 divided at 26 using the CPS.
                        CSFP food boxes for older people go to 65 and older.
Years between benchmarks are a straight line; the ends are held flat.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
read = lambda p: list(csv.DictReader(open(os.path.join(ROOT, "data/raw", p))))
def line(d, y):
    ks = sorted(d); y = min(max(y, ks[0]), ks[-1])
    lo, hi = max(k for k in ks if k <= y), min(k for k in ks if k >= y)
    f = 0 if lo == hi else (y - lo) / (hi - lo)
    return [a + f * (b - a) for a, b in zip(d[lo], d[hi])]
share = lambda v: [x / sum(v) for x in v]
rows = []

# ACA premium credits. An insurer may charge a 64-year-old three times what it charges a 21-year-old, and the credit covers most of the premium.
curve = {int(r["age"]): r for r in read("aca/federal_age_curve.csv")}
BANDS = {"age_0_17": (0, 17), "age_18_25": (18, 25), "age_26_34": (26, 34), "age_35_44": (35, 44), "age_45_54": (45, 54), "age_55_64": (55, 64), "age_65_plus": (64, 64)}
for r in read("aca/plan_selections_by_age.csv"):
    y = int(r["year"]); c = "ratio_2014_2017" if y < 2018 else "ratio_2018_on"
    cost = {b: float(r[b]) * sum(float(curve[a][c]) for a in range(lo, hi + 1)) / (hi - lo + 1) for b, (lo, hi) in BANDS.items()}
    v = list(cost.values()); rows.append(["aca_credits", y, *share([sum(v[:2]), sum(v[2:6]), v[6]])])
    if y in (2014, 2025): n = [float(r[b]) for b in BANDS]; print("ACA", y, "people", [round(x, 3) for x in share([sum(n[:2]), sum(n[2:6]), n[6]])], "dollars", [round(x, 3) for x in rows[-1][2:]])

# College aid
pell = {}
for r in read("college_aid/pell_recipients_by_age.csv"): pell.setdefault(int(r["award_year_ending"]), {})[r["age"]] = float(r["recipients"])
OLD = 0.003                                   # 65 and older: 62+ is 0.3% of grant dollars in 2016-2024
college = {}
for y, d in pell.items():
    u = sum(v for k, v in d.items() if k == "under 17" or (k.isdigit() and int(k) < 26)) / (d["total"] - d["unknown"])
    college[y] = [u, 1 - u - OLD, OLD]
d = pell[2013]; age25 = d["25"] / (d["25"] + sum(d[str(a)] for a in range(26, 31)) + 0.4 * d["31-40"])   # part of ages 25-34 that is 25
fsa = {}
for r in read("college_aid/fsa_disbursements_by_age.csv"): fsa.setdefault(int(r["award_year_ending"]), {})[r["age"]] = r
for y, d in fsa.items():
    for kind in ("grants_bn", "loans_bn"):
        v = {k: float(r[kind]) for k, r in d.items()}; u = (v["18 or younger"] + v["19 to 24"] + age25 * v["25 to 34"]) / sum(v.values())
        if kind == "grants_bn": college[y] = [u, 1 - u - OLD, OLD]
        if y in (2016, 2024): print("college", y, kind, "under 26", round(u, 3))
print("age 25 as part of 25-34", round(age25, 3), "Pell people under 26", {y: round(v[0], 3) for y, v in college.items()})

# Veterans' education
cps = read("veterans_education/cps_va_education_by_age.csv")
v76 = {r["age_group"]: float(r["percent"]) / 100 for r in read("veterans_education/gi_bill_students_1976.csv")}
vets = {1976: [v76["17-22"] + 0.75 * v76["23-26"], 1 - v76["17-22"] - 0.75 * v76["23-26"], 0]}
for a, b in ((1988, 1994), (1997, 2009), (2010, 2017), (2018, 2025)):
    s = []
    for y in range(a, b + 1):
        g = {r["age_group"]: float(r["dollars"]) for r in cps if int(r["income_year"]) == y}
        if g: s.append(share([g.get(k, 0) for k in ("under26", "26_64", "65plus")]))
    vets[(a + b) / 2] = [sum(c) / len(s) for c in zip(*s)]
    print("veterans' education", a, b, [round(x, 3) for x in vets[(a + b) / 2]], "sample", sum(int(r["sample"]) for r in cps if a <= int(r["income_year"]) <= b))

# WIC and CSFP
women = {}
for r in read("wic/cps_wic_women_by_age.csv"): women.setdefault(int(r["survey_year"]), {})[r["age_group"]] = float(r["women"])
young = {y: [d["18_25"] / (d["18_25"] + d["26_34"])] for y, d in women.items()}      # part of women 18-34 who are under 26
wic = {}
for r in read("wic/wic_participants_by_category_and_age.csv"):
    y = int(r["year"]); n = {k: float(v) for k, v in r.items()}
    known = n["women"] - n["women_age_unknown"]; u = (n["women_under_15"] + n["women_15_17"] + line(young, y)[0] * n["women_18_34"]) / known
    kids = n["infants"] + n["children"]; wic[y] = [(kids + u * n["women"]) / (kids + n["women"])]
CSFP_COST = 0.4                               # a CSFP participant costs about 0.4 of a WIC participant (0.39 in 2006, 0.41 in 2011)
part = {int(r["fiscal_year"]): r for r in read("wic/wic_csfp_participants.csv")}

for y in range(1977, 2026):
    rows.append(["college_aid", y, *line(college, y)]); rows.append(["veterans_education", y, *line(vets, y)])
    p = part[y]; w, k, e = float(p["wic_participants_k"]), CSFP_COST * float(p["csfp_women_infants_children_k"]), CSFP_COST * float(p["csfp_elderly_k"])
    u = line(wic, y)[0]; rows.append(["wic", y, *share([u * (w + k), (1 - u) * (w + k), e])])
rows.sort()
with open(os.path.join(ROOT, "data/processed/aca_college_vets_ed_wic_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "fiscal_year", "under26", "age26_64", "age65plus"]); w.writerows([*r[:2], *(round(x, 5) for x in r[2:])] for r in rows)
for r in rows:
    if r[1] in (1977, 1990, 2010, 2025): print(r[0], r[1], *(round(x, 3) for x in r[2:]))

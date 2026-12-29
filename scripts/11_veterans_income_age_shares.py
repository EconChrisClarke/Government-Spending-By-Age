"""Veterans' income security (subfunction 701): share going to people 65+ and 26-64, 1977-2025.

Four parts, each with its own age split: veterans' disability compensation, payments to survivors (DIC),
veterans' pensions, survivors' pensions.
  Compensation  VA's reports give dollars for ages 55-74 and 75+. The number of recipients 65+ (SSA through 2016, VA
                county files after) shows how many of the 55-74 group are 65 or older. Before 1999, the share of
                recipients who are 65+ is used.
  Survivors     VA dollars by age. 65.4% of the 56-75 band goes to 66-75, as in VA's 1999 report, the only one that splits it.
  Pensions      share of recipients 65+ (SSA through 2016), 2024 dollars from VA.
Parts are weighted by OMB outlays for compensation and pensions each year. Under 26 is zero, as in Wharton.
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

A = {(int(r["fiscal_year"]), r["part"], r["group"]): (float(r["dollars"]), float(r["recipients"])) for r in read("data/raw/va/abr_dollars_by_age.csv")}
years = lambda part: sorted({k[0] for k in A if k[1] == part})
ssa = {int(r["year"]): r for r in read("data/raw/va/ssa_9f1_recipients_65plus.csv")}
old = {y: float(r["compensation_65plus_k"]) / float(r["compensation_all_k"]) for y, r in ssa.items()}   # share of recipients 65+
for r in read("data/raw/va/county_recipients_65plus.csv"):
    old[int(r["fiscal_year"])] = float(r["age65plus"]) / sum(float(r[k]) for k in ("age17_44", "age45_64", "age65plus"))

comp = {y: old[y] for y in old if 1975 <= y < 1999}
for y in years("compensation"):
    top, mid = ("70+", "60-69") if y == 1999 else ("75+", "56-75" if y == 2005 else "55-74")
    (dt, nt), (dm, nm), (da, na) = (A[y, "compensation", g] for g in (top, mid, "all"))
    n65 = na * old[y] if y != 2025 else nt + nm * within    # 2025: the 2024 split of ages 55-74
    within = (n65 - nt) / nm
    comp[y] = (dt + within * dm) / da
band = A[1999, "survivors_dic", "66-75"][0]; band /= band + A[1999, "survivors_dic", "56-65"][0]
surv = lambda part, y: (A[y, part, "75+"][0] + band * (A[y, part, "56-75"][0] if (y, part, "56-75") in A else (A[y, part, "56-65"][0] + A[y, part, "66-75"][0]))) / A[y, part, "all"][0]
dic = {y: surv("survivors_dic", y) for y in years("survivors_dic")}
dic_weight = {y: A[y, "survivors_dic", "all"][0] / (A[y, "survivors_dic", "all"][0] + A[y, "compensation", "all"][0]) for y in dic}
pen = {y: float(r["pension_65plus_k"]) / float(r["pension_all_k"]) for y, r in ssa.items()}
pen[2024] = A[2024, "pension", "65+"][0] / A[2024, "pension", "all"][0]
sp = {y: surv("survivors_pension", y) for y in (2005, 2010)}; sp[2024] = A[2024, "survivors_pension", "65+"][0] / A[2024, "survivors_pension", "all"][0]
sp_weight = {y: A[y, "survivors_pension", "all"][0] / (A[y, "survivors_pension", "all"][0] + A[y, "pension", "all"][0]) for y in (2005, 2010, 2024)}
omb = {r["series"]: r for r in read("data/processed/federal_payments_for_individuals.csv") if r["measure"] == "total"}
C, P = omb["Veterans service-connected compensation"], omb["Veterans non-service connected pensions"]
with open(os.path.join(ROOT, "data/processed/veterans_income_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "fiscal_year", "under26", "age26_64", "age65plus"])
    for y in range(1977, 2026):
        c = line(comp, y) * (1 - line(dic_weight, y)) + line(dic, y) * line(dic_weight, y)
        p = line(pen, y) * (1 - line(sp_weight, y)) + line(sp, y) * line(sp_weight, y)
        a, b = float(C[str(y)]), float(P[str(y)]); s = (c * a + p * b) / (a + b)
        w.writerow(["veterans_income", y, 0, round(1 - s, 5), round(s, 5)])
        if y in (1977, 1985, 1990, 1998, 1999, 2005, 2010, 2015, 2020, 2024, 2025):
            print(y, "65+:", round(s, 3), "| compensation", round(line(comp, y), 3), "(recipients", str(round(line(old, y), 3)) + ")", "DIC", round(line(dic, y), 3), "pension", round(line(pen, y), 3))

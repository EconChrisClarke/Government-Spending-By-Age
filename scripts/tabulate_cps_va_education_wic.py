"""Optional. Ages of people receiving VA education payments, and of women receiving WIC, from the Census Bureau's CPS Annual
Social and Economic Supplement. Writes data/raw/veterans_education/cps_va_education_by_age.csv and data/raw/wic/cps_wic_women_by_age.csv,
which are already in the repo.
Usage: python3 scripts/tabulate_cps_va_education_wic.py FOLDER, with the 1989-2026 files listed in tabulate_cps_pensions.py.
VA education: people whose only VA payment is education assistance (VET_TYP4), because the survey records one combined VA amount.
WIC: women aged 15 and older who received WIC (WICYN = 1), asked since the 2001 survey."""
import csv, io, os, sys, zipfile
folder = sys.argv[1]; raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/raw")
num = lambda l, start, width: float(l[start - 1:start - 1 + width].strip() or 0)
def people():                      # yields year, age, weight, VA amount if education is the only type, WIC flag
    layouts = [(f"o{str(y)[2:]}.dat", y, 15, 66, 311, 317, 900) for y in range(1989, 2011, 3)] + [(f"m{y}.dat", y, 19, 155, 451, 457, 608) for y in range(2011, 2019)]
    for name, y, age, weight, types, amount, wic in layouts:
        for l in open(os.path.join(folder, name), encoding="latin-1"):
            if l[0] != "3": continue
            yes = [k for k in range(5) if l[types - 1 + k] == "1"]
            yield y, int(num(l, age, 2)), num(l, weight, 8) / 100, num(l, amount, 5) if yes == [3] else 0, y >= 2001 and l[wic - 1:wic] == "1"
    for y in range(2019, 2027):
        z = zipfile.ZipFile(os.path.join(folder, f"a{y}.zip"))
        for r in csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if "pppub" in n.lower())), "latin-1")):
            yes = [k for k in range(1, 6) if r[f"VET_TYP{k}"] == "1"]
            yield y, int(r["A_AGE"]), int(r["MARSUPWT"]) / 100, float(r["VET_VAL"]) if yes == [4] else 0, r["WICYN"] == "1"
va, wic = {}, {}
for y, a, w, dollars, has_wic in people():
    if dollars > 0:
        q = va.setdefault((y - 1, "under26" if a < 26 else "26_64" if a < 65 else "65plus"), [0, 0, 0]); q[0] += w; q[1] += w * dollars; q[2] += 1
    if has_wic:
        q = wic.setdefault((y, "under18" if a < 18 else "18_25" if a < 26 else "26_34" if a < 35 else "35plus"), [0, 0]); q[0] += w; q[1] += 1
with open(os.path.join(raw, "veterans_education/cps_va_education_by_age.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["income_year", "age_group", "people", "dollars", "sample"]); w.writerows([*k, *map(round, v)] for k, v in sorted(va.items()))
with open(os.path.join(raw, "wic/cps_wic_women_by_age.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["survey_year", "age_group", "women", "sample"]); w.writerows([*k, *map(round, v)] for k, v in sorted(wic.items()))

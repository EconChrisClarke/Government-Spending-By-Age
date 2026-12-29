"""Optional. Tabulate federal civil service, military, and state and local government pension income by age from the Census Bureau's CPS Annual Social
and Economic Supplement. Writes data/raw/retirement/cps_government_pensions_by_age.csv, which is already in the repo.
Usage: python3 scripts/tabulate_cps_pensions.py FOLDER, where FOLDER holds
  o89.dat ... o10.dat  unzipped https://data.nber.org/cps/cpsmarYY.zip for YY = 89 92 95 98 01 04 07 10
  m2011.dat ... m2018.dat  unzipped https://data.nber.org/cps/cpsmarYYYY.zip (some are at cpsmarYY.zip)
  a2019.zip ... a2026.zip  https://www2.census.gov/programs-surveys/cps/datasets/YYYY/march/asecpubYYcsv.zip
Counts retirement, survivor and disability income whose reported source is the federal government, the US military, or a state or local
government.
Dollars are weighted with the supplement weight (MARSUPWT). The survey year's income is for the year before."""
import csv, io, os, sys, zipfile
from collections import defaultdict
folder = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/raw/retirement/cps_government_pensions_by_age.csv")
AGES = ("under26", "26_64", "65plus")
group = lambda a: AGES[0] if a < 26 else AGES[1] if a < 65 else AGES[2]
num = lambda l, start, width: float(l[start - 1:start - 1 + width].strip() or 0)
rows = []
def finish(income_year, A):
    for s in ("civil", "military", "state_local"):
        for g in AGES: rows.append([income_year, s, g, round(A[s, g][0]), round(A[s, g][1]), A[s, g][2]])
def add(A, system, age, weight, dollars):
    q = A[system, group(age)]; q[0] += weight; q[1] += weight * dollars; q[2] += 1

# 1989-2010 and 2011-2018: fixed positions, the same in every year of each group. (source, amount) start columns for each type of income
FIXED = [((367, 1, 369), (368, 1, 374), {2: "civil", 3: "military", 4: "state_local"}),       # retirement
         ((323, 2, 327), (325, 2, 332), {2: "civil", 3: "military", 4: "state_local"}),       # survivor
         ((346, 2, 350), (348, 2, 355), {3: "civil", 4: "military", 5: "state_local"})]       # disability
FIXED_2011 = [((507, 1, 509), (508, 1, 514), FIXED[0][2]), ((463, 2, 467), (465, 2, 472), FIXED[1][2]), ((486, 2, 490), (488, 2, 495), FIXED[2][2])]
files = [(f"o{str(y)[2:]}.dat", y, FIXED, 15, 66) for y in range(1989, 2011, 3)] + [(f"m{y}.dat", y, FIXED_2011, 19, 155) for y in range(2011, 2019)]
for name, year, layout, age_at, weight_at in files:
    A = defaultdict(lambda: [0, 0, 0])
    for l in open(os.path.join(folder, name), encoding="latin-1"):
        if l[0] != "3": continue                                            # person records only
        for *pair, codes in layout:
            for src, width, amt in pair:
                code, dollars = int(num(l, src, width)), num(l, amt, 5)
                if code in codes and dollars > 0: add(A, codes[code], int(num(l, age_at, 2)), num(l, weight_at, 8) / 100, dollars)
    finish(year - 1, A)
# 2019 on: CSV with named columns
NAMED = [("PEN_SC", "PEN_VAL", {3: "civil", 6: "military", 4: "state_local", 5: "state_local"}), ("SUR_SC", "SUR_VAL", {2: "civil", 3: "military", 4: "state_local"}), ("DIS_SC", "DIS_VAL", {3: "civil", 4: "military", 5: "state_local"})]
for y in range(2019, 2027):
    A = defaultdict(lambda: [0, 0, 0]); z = zipfile.ZipFile(os.path.join(folder, f"a{y}.zip"))
    f = next(n for n in z.namelist() if "pppub" in n.lower())
    for r in csv.DictReader(io.TextIOWrapper(z.open(f), "latin-1")):
        for s, v, codes in NAMED:
            for k in "12":
                code, dollars = int(float(r[s + k] or 0)), float(r[v + k] or 0)
                if code in codes and dollars > 0: add(A, codes[code], int(r["A_AGE"]), int(r["MARSUPWT"]) / 100, dollars)
    finish(y - 1, A)
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["income_year", "system", "age_group", "people", "dollars", "sample"]); w.writerows(rows)

"""Optional. Ages of everyone living in public or rent-subsidized housing, from the Census Bureau's CPS Annual Social and
Economic Supplement. Writes data/raw/housing/cps_housing_aid_by_age.csv, which is already in the repo.
Usage: python3 scripts/tabulate_cps_housing.py FOLDER, where FOLDER holds
  c80.dat ... c87.dat      unzipped https://data.nber.org/cps/cpsmarYY.zip
  o89.dat ... o10.dat      the same, for YY = 89 92 95 98 01 04 07 10
  m2011.dat ... m2018.dat  the same, for 2011-2018
  a2019.zip ... a2026.zip  https://www2.census.gov/programs-surveys/cps/datasets/YYYY/march/asecpubYYcsv.zip
A home counts if it is public housing (HPUBLIC = 1) or pays lower rent because government pays part (HLORENT = 1).
Columns: people = weighted residents. homes = each home counts once, split evenly among its residents.
census_value = the same split, weighted by the Census Bureau's estimate of each home's subsidy, where the file has one:
FHOUSSUB (1992-2015, not capped) or SPM_CAPHOUSESUB (2019 on, capped at the poverty measure's housing need).
Use census_value for age shares only: its units differ between the two periods."""
import csv, io, os, sys, zipfile
folder = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/raw/housing/cps_housing_aid_by_age.csv")
AGES = ("under26", "26_64", "65plus")
group = lambda a: 0 if a < 26 else 1 if a < 65 else 2
num = lambda l, start, width: float(l[start - 1:start - 1 + width].strip() or 0)
rows = []
def finish(year, homes):                      # homes: list of [weight, ages, census value]
    t = [[0, 0, 0, 0] for _ in AGES]
    for w, ages, value in homes:
        for a in ages:
            q = t[group(a)]; q[0] += w; q[1] += w / len(ages); q[2] += w * value / len(ages); q[3] += 1
    for g, q in zip(AGES, t): rows.append([year, g, round(q[0]), round(q[1]), round(q[2]) or "", q[3]])

# Fixed-width files: a household line, then its family and person lines.
# kind(line) -> "h", "f" or "p"; then start columns for public housing, rent subsidy, weight, age and family subsidy value
early = (lambda l: "h" if l[6:8] == "00" else "p" if l[6:8] < "40" else "f", 61, 62, (196, 11), 110, None)
late = lambda age: (lambda l: {"1": "h", "2": "f", "3": "p"}[l[0]], 74, 75, (287, 8), age, 261)
files = [(f"c{y}.dat", 1900 + y, early) for y in range(80, 88)] + [(f"o{str(y)[2:]}.dat", y, late(15)) for y in range(1989, 2011, 3)] \
      + [(f"m{y}.dat", y, late(19)) for y in range(2011, 2019)]
for name, year, (kind, public, lower, weight, age, value) in files:
    homes, h = [], None
    for l in open(os.path.join(folder, name), encoding="latin-1"):
        k = kind(l)
        if k == "h":
            h = [num(l, *weight) / 100, [], 0] if "1" in (l[public - 1], l[lower - 1]) else None
            if h: homes.append(h)
        elif h and k == "p": h[1].append(int(num(l, age, 2)))
        elif h and value and 1992 <= year <= 2015: h[2] += num(l, value, 3)
    finish(year, homes)
# 2019 on: CSV with named columns
for year in range(2019, 2027):
    z = zipfile.ZipFile(os.path.join(folder, f"a{year}.zip"))
    table = lambda part: csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if part in n.lower())), "latin-1"))
    homes = {r["H_SEQ"]: [int(r["HSUP_WGT"]) / 100, [], 0] for r in table("hhpub") if "1" in (r["HPUBLIC"], r["HLORENT"])}
    for r in table("pppub"):
        h = homes.get(r["PH_SEQ"])
        if h:
            h[1].append(int(r["A_AGE"]))
            if r["SPM_HEAD"] == "1": h[2] += float(r["SPM_CAPHOUSESUB"])
    finish(year, homes.values())
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["survey_year", "age_group", "people", "homes", "census_value", "sample"]); w.writerows(rows)

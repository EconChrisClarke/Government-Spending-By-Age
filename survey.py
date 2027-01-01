"""Optional: rebuilds data/cps.csv and data/snap_records.csv from public survey records. Both files are already in the repo.
Usage: python3 survey.py FOLDER, where FOLDER holds these files:
  c80.dat ... c87.dat, then o89 o92 o95 o98 o01 o04 o07 o10, then m2011 ... m2018 (all .dat)    unzipped from data.nber.org/cps/cpsmarYY.zip
  a2019.zip ... a2026.zip    www2.census.gov/programs-surveys/cps/datasets/YYYY/march/asecpubYYcsv.zip
  qc_pub_fy2020.csv, 2022, 2023, 2024    snapqcdata.net/datafiles
The first two rows are the Census Bureau's Current Population Survey (CPS), March supplement. The last is USDA's SNAP quality-control file."""
import csv, io, sys, zipfile
from collections import defaultdict
from pathlib import Path
folder, total = Path(sys.argv[1]), defaultdict(lambda: [0, 0])        # (survey year, item, age group): weighted total, people in the sample

def add(year, item, age, amount):
    wic = item == "wic_women"                                        # WIC women are split at 18, 26 and 35; everything else at 26 and 65
    group = ("under18" if age < 18 else "18_25" if age < 26 else "26_34" if age < 35 else "35plus") if wic else "under26" if age < 26 else "26_64" if age < 65 else "65plus"
    t = total[year, item, group]; t[0] += amount; t[1] += 1
def person(year, age, weight, pensions, va_types, va_dollars, wic):
    for system, dollars in pensions:
        if system and dollars > 0: add(year, system, age, weight * dollars)
    if va_types == ["4"] and va_dollars > 0: add(year, "va_education", age, weight * va_dollars)    # education is the only VA payment
    if wic: add(year, "wic_women", age, weight)
def finish(year, homes):                                             # public or rent-subsidized homes: each is split evenly among its residents
    for weight, ages in homes:
        for a in ages: add(year, "housing_homes", a, weight / len(ages))

# Pension payers, by source code: retirement, survivor and disability income. Two sources are reported for each.
CODES = [{2: "civil", 3: "military", 4: "state_local"}] * 2 + [{3: "civil", 4: "military", 5: "state_local"}]
# 1980-2018: fixed columns. Pensions: (source column, width, amount column) twice for each type. Then age, weight, VA types, VA amount, WIC
OLD = [[(367, 1, 369), (368, 1, 374)], [(323, 2, 327), (325, 2, 332)], [(346, 2, 350), (348, 2, 355)]], 15, 66, 311, 317, 900
NEW = [[(507, 1, 509), (508, 1, 514)], [(463, 2, 467), (465, 2, 472)], [(486, 2, 490), (488, 2, 495)]], 19, 155, 451, 457, 608
files = [(y, f"c{y % 100}.dat", None) for y in range(1980, 1988)] + [(y, f"o{y % 100:02}.dat", OLD) for y in range(1989, 2011, 3)] + [(y, f"m{y}.dat", NEW) for y in range(2011, 2019)]
for year, name, layout in files:
    homes, home = [], None
    for l in open(folder / name, encoding="latin-1"):
        num = lambda start, width: int(l[start - 1:start - 1 + width].strip() or 0)
        if layout: kind, aid, weight = l[0], l[73:75], (287, 8)        # 1 = household, 2 = family, 3 = person
        else: kind, aid, weight = "1" if l[6:8] == "00" else "3" if l[6:8] < "40" else "2", l[60:62], (196, 11)
        if kind == "1":
            home = [num(*weight) / 100, []] if "1" in aid else None
            if home: homes.append(home)
        elif kind == "3":
            age = num(layout[1] if layout else 110, 2)
            if home: home[1].append(age)
            if layout:
                pay = [(codes.get(num(s, w)), num(a, 5)) for pair, codes in zip(layout[0], CODES) for s, w, a in pair]
                types = [str(k + 1) for k in range(5) if l[layout[3] - 1 + k] == "1"]
                person(year, age, num(layout[2], 8) / 100, pay, types, num(layout[4], 5), year >= 2001 and l[layout[5] - 1] == "1")
    finish(year, homes)
# 2019 on: named columns
NAMED = [("PEN", {3: "civil", 6: "military", 4: "state_local", 5: "state_local"}), ("SUR", CODES[1]), ("DIS", CODES[2])]
for year in range(2019, 2027):
    z = zipfile.ZipFile(folder / f"a{year}.zip")
    table = lambda part: csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if part in n.lower())), "latin-1"))
    homes = {r["H_SEQ"]: (int(r["HSUP_WGT"]) / 100, []) for r in table("hhpub") if "1" in (r["HPUBLIC"], r["HLORENT"])}
    for r in table("pppub"):
        age = int(r["A_AGE"]); pay = [(codes.get(int(r[f"{t}_SC{k}"] or 0)), float(r[f"{t}_VAL{k}"] or 0)) for t, codes in NAMED for k in "12"]
        if r["PH_SEQ"] in homes: homes[r["PH_SEQ"]][1].append(age)
        person(year, age, int(r["MARSUPWT"]) / 100, pay, [k for k in "12345" if r["VET_TYP" + k] == "1"], float(r["VET_VAL"]), r["WICYN"] == "1")
    finish(year, homes.values())
def write(name, head, rows):
    with open(Path(__file__).parent / "data" / name, "w", newline="") as f: csv.writer(f).writerows([head, *rows])
write("cps.csv", ["survey_year", "item", "age_group", "weighted_total", "sample"], [[*k, round(v[0]), v[1]] for k, v in sorted(total.items())])

snap = defaultdict(float)                                            # monthly benefit dollars, split evenly among a home's participating members
for year in (2020, 2022, 2023, 2024):
    for r in csv.DictReader(open(folder / f"qc_pub_fy{year}.csv")):
        members = [r[f"AGE{i}"] for i in range(1, 19) if (r.get(f"FSAFIL{i}") or "").strip() == "1"]
        for a in members:
            if a.strip(): snap[year, int(float(a))] += float(r["FYWGT"] or 0) * float(r["FSBEN"] or 0) / len(members)
write("snap_records.csv", ["fiscal_year", "age", "benefit_dollars_per_month"], [[*k, round(v)] for k, v in sorted(snap.items())])

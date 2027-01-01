"""Optional: rebuilds data/survey.csv from public survey records. Usage: python3 survey.py FOLDER, where FOLDER holds these files:
  c80.dat ... c87.dat, o89 o92 o95 o98 o01 o04 o07 o10, m2011 ... m2018 (.dat)    unzipped from data.nber.org/cps/cpsmarYY.zip
  a2019.zip ... a2026.zip    www2.census.gov/programs-surveys/cps/datasets/YYYY/march/asecpubYYcsv.zip
  qc_pub_fy2020.csv, 2022, 2023, 2024    snapqcdata.net/datafiles
The first two rows are the Census Bureau's Current Population Survey (CPS), March supplement. The last is USDA's SNAP quality-control file."""
import csv, io, sys, zipfile
from pathlib import Path
folder, total = Path(sys.argv[1]), {}                                # (item, survey year): [[weighted total, people in the sample] for each age group]

def add(item, year, age, amount):
    t = total.setdefault((item, year), [[0, 0], [0, 0], [0, 0]])[0 if age < 26 else 1 if age < 65 else 2]; t[0] += amount; t[1] += 1
def person(year, age, weight, pensions, va_types, va_dollars):
    for system, dollars in pensions:
        if system and dollars > 0: add(system, year, age, weight * dollars)
    if va_types == ["4"] and va_dollars > 0: add("veterans_education", year, age, weight * va_dollars)    # education is the only VA payment
def finish(year, homes):                                             # public or rent-subsidized homes: each is split evenly among its residents
    for weight, ages in homes:
        for a in ages: add("housing", year, a, weight / len(ages))

# Pension payers, by source code: retirement, survivor and disability income. Two sources are reported for each.
CIVIL, STATE = "civil_service", "state_local_pensions"
CODES = [{2: CIVIL, 3: "military", 4: STATE}] * 2 + [{3: CIVIL, 4: "military", 5: STATE}]
# 1980-2018: fixed columns. Pensions: (source column, width, amount column) twice for each type. Then age, weight, VA types, VA amount
OLD = [[(367, 1, 369), (368, 1, 374)], [(323, 2, 327), (325, 2, 332)], [(346, 2, 350), (348, 2, 355)]], 15, 66, 311, 317
NEW = [[(507, 1, 509), (508, 1, 514)], [(463, 2, 467), (465, 2, 472)], [(486, 2, 490), (488, 2, 495)]], 19, 155, 451, 457
files = [(y, f"c{y % 100}.dat", None) for y in range(1980, 1988)] + [(y, f"o{y % 100:02}.dat", OLD) for y in range(1989, 2011, 3)]
for year, name, layout in files + [(y, f"m{y}.dat", NEW) for y in range(2011, 2019)]:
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
                person(year, age, num(layout[2], 8) / 100, pay, [str(k + 1) for k in range(5) if l[layout[3] - 1 + k] == "1"], num(layout[4], 5))
    finish(year, homes)
# 2019 on: named columns
NAMED = [("PEN", {3: CIVIL, 6: "military", 4: STATE, 5: STATE}), ("SUR", CODES[1]), ("DIS", CODES[2])]
for year in range(2019, 2027):
    z = zipfile.ZipFile(folder / f"a{year}.zip")
    table = lambda part: csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if part in n.lower())), "latin-1"))
    homes = {r["H_SEQ"]: (int(r["HSUP_WGT"]) / 100, []) for r in table("hhpub") if "1" in (r["HPUBLIC"], r["HLORENT"])}
    for r in table("pppub"):
        age = int(r["A_AGE"]); pay = [(codes.get(int(r[f"{t}_SC{k}"] or 0)), float(r[f"{t}_VAL{k}"] or 0)) for t, codes in NAMED for k in "12"]
        if r["PH_SEQ"] in homes: homes[r["PH_SEQ"]][1].append(age)
        person(year, age, int(r["MARSUPWT"]) / 100, pay, [k for k in "12345" if r["VET_TYP" + k] == "1"], float(r["VET_VAL"]))
    finish(year, homes.values())

# Samples are small, so surveys are pooled, each year with equal weight. Income is for the year before the survey.
PENSIONS = [(1989, 1995), (1998, 2004), (2007, 2010), (2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026)]
POOLS = {"housing": [(1980, 1983), (1984, 1987), *PENSIONS], CIVIL: PENSIONS, "military": PENSIONS[:2], STATE: PENSIONS,    # military: Defense Department after 2004
         "veterans_education": [(1989, 1995), (1998, 2010), (2011, 2018), (2019, 2026)]}
rows = [["item", "year", "from_age", "to_age", "amount", "times", "note", "source"]]
for item, pools in POOLS.items():
    for first, last in pools:
        each = {y: total[item, y] for y in range(first, last + 1) if (item, y) in total}
        for g, (a, b) in enumerate([(0, 25), (26, 64), (65, 120)]):
            share = sum(t[g][0] / sum(x[0] for x in t) for t in each.values()) / len(each)
            rows.append([item, f"{(first + last) / 2 - (item != 'housing'):g}", a, b, f"{share:.6f}", "", f"{sum(t[g][1] for t in each.values())} people in the sample",
                         "CPS, average of March surveys " + " ".join(map(str, each))])
for year in (2020, 2022, 2023, 2024):                                # SNAP: monthly benefit dollars, split evenly among a home's participating members
    snap = {(18, 25): 0, (26, 59): 0, (60, 64): 0, (65, 120): 0}
    for r in csv.DictReader(open(folder / f"qc_pub_fy{year}.csv")):
        members = [r[f"AGE{i}"] for i in range(1, 19) if (r.get(f"FSAFIL{i}") or "").strip() == "1"]
        for age in (float(a) for a in members if a.strip()):
            for a, b in snap:
                if a <= age < b + 1: snap[a, b] += float(r["FYWGT"] or 0) * float(r["FSBEN"] or 0) / len(members)
    rows += [["snap_records", year, a, b, round(v), "", "Dollars a month", "USDA SNAP quality-control file"] for (a, b), v in snap.items()]
with open(Path(__file__).parent / "data/survey.csv", "w", newline="") as f: csv.writer(f).writerows(rows)

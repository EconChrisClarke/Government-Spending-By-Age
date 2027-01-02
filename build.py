"""Government spending per person by age (under 26, 26-64, 65 and older), 1977-2025, in each year's own dollars.
Run: python3 build.py      Reads six tables in data/, writes results/by_program.csv and results/per_person.csv. METHODS.md explains each choice.

Each amount in spending.csv and tax_expenditures.csv has an age rule. The rule's shares come from the ages of the people who get the money, in
ages.csv and survey.csv. Dollars times share, divided by the number of people in the group, is the answer."""
import csv, urllib.request
from pathlib import Path
import openpyxl
HERE, YEARS, GROUPS = Path(__file__).parent, range(1977, 2026), ("under_26", "26_64", "65_plus")

def read(name): return list(csv.DictReader(open(HERE / "data" / name, encoding="utf-8")))
def mean(v): return sum(v) / len(v)
def split(v): return [x / sum(v) for x in v]            # amounts to shares
def every(d):                                           # {year: shares} to every year: straight lines between sources, the nearest one held at the ends
    def at(y):
        y = min(max(y, min(d)), max(d)); lo, hi = max(k for k in d if k <= y), min(k for k in d if k >= y)
        return [a + (b - a) * (y - lo) / (hi - lo or 1) for a, b in zip(d[lo], d[hi])]
    return {y: at(y) for y in YEARS}

# 1. People, July 1: ages 0-17, 18-25, 26-59, 60-64 and 65+, then the three groups
PEOPLE = {int(r["year"]): [int(r[k]) for k in ("0-17", "18-25", "26-59", "60-64", "65+")] for r in read("population.csv")}
GROUP = {y: (a + b, c + d, e) for y, (a, b, c, d, e) in PEOPLE.items()}

# 2. Age shares. A band of ages that crosses 26 or 65 is divided by years of age, which is Penn Wharton's rule.
def three(rows):
    under, middle, over, total = 0, 0, 0, 0
    for r in rows:
        x = float(r["amount"]) * float(r["times"] or 1)
        if r["from_age"] == "all": total += x; continue # with a total, ages 26-64 are whatever is left
        a, b = int(r["from_age"]), int(r["to_age"]); each = x / (b - a + 1)
        u, o = each * max(0, min(b, 25) - a + 1), each * max(0, b - max(a, 65) + 1); under += u; over += o; middle += x - u - o
    return split((under, total - under - over if total else middle, over))
ROWS = {}
for r in read("ages.csv") + read("survey.csv"): ROWS.setdefault(r["item"], {}).setdefault(float(r["year"]), []).append(r)
AGE = {item: every({y: three(rows) for y, rows in d.items()}) for item, d in ROWS.items()}

# SNAP is published for ages 0-17, 18-59 and 60+. USDA's household records show what a resident aged 18-25 gets compared with one aged 26-59,
# and one aged 60-64 compared with one 65+. Those two ratios and the population move the lines to 26 and 65.
bands = every({y: split([float(r["amount"]) * float(r["times"] or 1) for r in rows]) for y, rows in ROWS["snap_bands"].items()})
each = [[float(r["amount"]) / n for r, n in zip(rows, PEOPLE[y][1:])] for y, rows in ROWS["snap_records"].items()]
young, near = mean([e[0] / e[1] for e in each]), mean([e[2] / e[3] for e in each]); AGE["snap"] = {}
for y, (child, adult, old) in bands.items():
    _, a, b, c, d = PEOPLE[y]; u, n = a * young / (a * young + b), c * near / (c * near + d)
    AGE["snap"][y] = child + adult * u, adult * (1 - u) + old * n, old * (1 - n)

# Three programs are made of parts with different ages (rows marked "weights")
SPENDING = read("spending.csv"); mixed = {}
for r in SPENDING:
    if r["part"] == "weights":
        for y in YEARS: mixed.setdefault(r["program"], {}).setdefault(y, []).append([float(r[str(y)]) * float(r["times"]) * s for s in AGE[r["age_rule"]][y]])
for rule, d in mixed.items(): AGE[rule] = {y: split([sum(v) for v in zip(*parts)]) for y, parts in d.items()}

# 3. Dollars, $ billions. A program's pieces are added or subtracted.
DOLLARS = {}
def add(y, part, program, rule, billions): DOLLARS.setdefault((y, part, program, rule), []).append(billions)
for r in SPENDING:
    for y in YEARS:
        if r["part"] != "weights" and r[str(y)]: add(y, r["part"], r["program"], r["age_rule"], float(r[str(y)]) * float(r["times"]) / 1000)
for r in read("tax_expenditures.csv"):
    if r["age_rule"] != "left_out": add(int(r["fiscal_year"]), "tax break", r["provision"], r["age_rule"], float(r["billions"]))

# 4. Dollars per person: federal, federal plus tax breaks, federal plus state and local, and all three together (state and local end in 2024)
(HERE / "results").mkdir(exist_ok=True); SUM = {}
def write(name, head, rows):
    with open(HERE / "results" / name, "w", newline="") as f: csv.writer(f).writerows([head, *rows])
programs = []
for (y, part, program, rule), pieces in sorted(DOLLARS.items()):
    shares = AGE[rule][y]; person = [sum(pieces) * 1e9 * s / n for s, n in zip(shares, GROUP[y])]
    SUM[y, part] = [a + b for a, b in zip(SUM.get((y, part), (0, 0, 0)), person)]
    if sum(pieces): programs.append([y, part, program, round(sum(pieces), 3), *(round(s, 4) for s in shares), *(round(x, 2) for x in person)])
write("by_program.csv", ["year", "part", "program", "billions", *("share_" + g for g in GROUPS), *("per_person_" + g for g in GROUPS)], programs)
MEASURES = {"federal": (), "federal_tax": ("tax break",), "federal_state_local": ("state and local",), "all_three": ("tax break", "state and local")}
PRICES = {int(r["year"]): float(r["index_2017_is_100"]) for r in read("pce.csv")}; table = []
for y in YEARS:
    table.append([y, *GROUP[y]])
    for parts in MEASURES.values():
        v = [sum(x) for x in zip(SUM[y, "federal"], *(SUM.get((y, p), (0, 0, 0)) for p in parts))]; known = y < 2025 or "state and local" not in parts
        table[-1] += [*map(round, v), round(v[2] / v[0], 2)] if known else [""] * 4
    table[-1] += [round(x * PRICES[2024] / PRICES[y]) for x in v] if known else [""] * 3        # the last measure, all three, in 2024 dollars
write("per_person.csv", ["year", *("population_" + g for g in GROUPS), *(f"{m}_{g}" for m in MEASURES for g in (*GROUPS, "ratio")),
                         *("all_three_2024_dollars_" + g for g in GROUPS)], table)

# 5. Check: Penn Wharton's published dollars per person, from its own workbook (copyrighted, so downloaded and not stored here)
path = HERE / "data/wharton.xlsx"
url = "https://budgetmodel.wharton.upenn.edu/downloads/how-federal-spending-is-distributed-by-age-group-in-fy2025.xlsx"
if not path.exists(): urllib.request.urlretrieve(url, path)
theirs = [r for r in openpyxl.load_workbook(path, data_only=True)["Table 1 Details"].iter_rows(min_row=2, values_only=True) if r[0]]
assert [round(sum(r[2] * r[i] for r in theirs) / n) for i, n in ((3, 104), (4, 168), (5, 62))] == [4317, 7263, 43687]
print("Wharton's Table 1 reproduced. FY2025 per person here:", [round(v) for v in SUM[2025, "federal"]])

"""Optional: reads the official OMB, Census, CMS and SHEEO files in originals/ and rebuilds every number in data/ that comes from them:
all of population.csv, and the matching rows of spending.csv and ages.csv. Other rows (SSA, USDA, VA and so on) are left as they are.
Usage: pip install openpyxl xlrd pypdf; python3 extract.py"""
import csv, re, warnings, zipfile
from pathlib import Path
import openpyxl, pypdf, xlrd
warnings.filterwarnings("ignore", module="openpyxl")
HERE, YEARS = Path(__file__).parent, range(1977, 2026)
FILES, CENSUS = HERE / "originals", HERE / "originals/census"

def num(x):
    try: return float(str(x).replace(",", "").replace("$", ""))
    except ValueError: return 0.0
def sheet(path, tab=0):                                              # every row of an Excel tab, old or new format
    if path.suffix == ".xls": s = xlrd.open_workbook(path).sheet_by_index(0); return [s.row_values(i) for i in range(s.nrows)]
    book = openpyxl.load_workbook(path, data_only=True); return [list(r) for r in (book[tab] if tab else book.worksheets[0]).iter_rows(values_only=True)]
def rows(path, encoding="latin-1"): return list(csv.DictReader(open(path, encoding=encoding)))
def text(x): return f"{x:.8g}"
def load(name): return rows(HERE / "data" / name, "utf-8")
def save(name, table):
    with open(HERE / "data" / name, "w", newline="") as f: w = csv.DictWriter(f, list(table[0])); w.writeheader(); w.writerows(table)
SPENDING, AGES = load("spending.csv"), load("ages.csv")
def fill(source, piece, values, years=YEARS, times=None):            # put {year: amount} in the spending rows with this source and piece
    found = [r for r in SPENDING if r["source"].startswith(source) and r["piece"] == piece]; assert found, (source, piece)
    for r in found:
        for y in years: r[str(y)] = text(values[y])
        if times: r["times"] = text(times)

# ---------------------------------------------------------------- OMB Historical Tables 3.2, 11.3 and 12.3, $ millions
def omb(name):                                                       # {row label: {year: amount}}
    table, out = sheet(FILES / "omb" / name), {}
    head = next(h for h in ([str(c).strip() for c in r] for r in table) if "1977" in h and "2025" in h)
    col = {y: head.index(str(y)) for y in YEARS}                     # where Table 11.3 repeats a year, the first column is the total
    for r in table:
        if any(isinstance(r[c], (int, float)) for c in col.values()): out.setdefault(" ".join(str(r[0]).split()), {y: num(r[c]) for y, c in col.items()})
    return out
federal, payments, grants = (omb(f"table_{n}.xlsx") for n in ("3.2", "11.3", "12.3"))
for number, table in (("3.2", federal), ("11.3", payments)):         # these rows of spending.csv carry OMB's own row label
    for r in SPENDING:
        if r["source"] == f"OMB Historical Table {number}, FY2027 Budget": fill(r["source"], r["piece"], table[r["piece"]])
STATE_YEARS = range(1977, 2025)
fill("OMB", "less Education Department grants", grants["Subtotal, Education"], STATE_YEARS)
fill("OMB", "less school meal grants", grants["***Child Nutrition Programs"], STATE_YEARS)
for label in ("Rehabilitation Services", "Higher education (including college housing loans)", "***Student Financial Assistance", "Institute of Education Sciences"):
    fill("OMB", "add back Education grants not for schools: " + label.strip("*"), grants[label], STATE_YEARS)
# Veterans' compensation and pensions are divided between veterans and survivors with VA's dollars, and a straight line between VA's reports
def line(d, y):
    y = min(max(y, min(d)), max(d)); lo, hi = max(k for k in d if k <= y), min(k for k in d if k >= y); return d[lo] + (d[hi] - d[lo]) * (y - lo) / (hi - lo or 1)
va = {(r["item"], int(r["year"])): float(r["amount"]) for r in AGES if r["item"] in ("va_compensation", "va_survivors") and r["from_age"] == "all"}
dic = {y: v / (v + va["va_compensation", y]) for (item, y), v in va.items() if item == "va_survivors" and ("va_compensation", y) in va}
widows = {y: s / (s + v) for y, s, v in ((2005, 681354689, 2579596356), (2010, 1075346355, 3160780316), (2024, 1100513254, 1996374504))}    # Annual Benefits Reports
for label, share, veterans, survivors in (("Veterans service-connected compensation", dic, "Compensation to veterans", "Compensation to survivors (DIC)"),
                                          ("Veterans non-service connected pensions", widows, "Pensions to veterans", "Pensions to survivors")):
    fill("OMB", veterans, {y: payments[label][y] * (1 - line(share, y)) for y in YEARS}); fill("OMB", survivors, {y: payments[label][y] * line(share, y) for y in YEARS})
# OMB Public Budget Database, $ thousands: student loan accounts (listed in the row's source), and the 1985 public housing loan payoff
accounts = sheet(FILES / "omb/outlays_by_account.xlsx"); col = {str(c): i for i, c in enumerate(accounts[0])}
def outlays(subfunction, codes, y, kinds=("Grant", "Nongrant")):
    return sum(num(r[col[str(y)]]) for r in accounts if str(r[col["Subfunction Code"]]) == subfunction and (not codes or str(r[col["Account Code"]]) in codes)
               and r[col["Grant/non-grant split"]] in kinds) / 1000
loans = next(r["source"] for r in SPENDING if r["piece"] == "less student loans").split(") ")[1].split()
fill("OMB", "less student loans", {y: outlays("502", loans, y) for y in YEARS})
fill("OMB", "less one-time payoff of public housing loans", {1985: outlays("604", ["4098"], 1985, ["Nongrant"])}, [1985])
for y in YEARS: assert abs(outlays("502", None, y) - federal["502 Higher education"][y]) < 2, "the accounts must add up to Table 3.2"

# ---------------------------------------------------------------- Census Bureau: state and local spending, $ thousands to $ millions
spending, revenue = ({int(r["Year4"]): r for r in rows(CENSUS / f"1977_2008_{n}.csv")} for n in ("expenditure", "revenue"))
K12, PENSION, OLD = "Direct spending", "Benefits and withdrawals paid", "Census historical database"
fill(OLD, K12, {y: num(r["Elem Educ-Direct Exp"]) / 1000 for y, r in spending.items()}, range(1977, 2009))
fill(OLD, PENSION, {y: num(r["Emp Ret-Total Expend"]) / 1000 for y, r in spending.items()}, range(1977, 2009))
school, pensions = {}, {}
for y in range(2009, 2023):                                          # Table 1: each row's label, and its first number, the U.S. state and local total
    items = []
    for r in sheet(next(CENSUS.glob(f"{y}.xls*"))):
        label = next((re.sub("[^a-z]", "", c.lower()) for c in r[:3] if isinstance(c, str) and re.search("[A-Za-z]", c)), "")
        items.append((label, next((c for c in r[1:5] if isinstance(c, (int, float)) and abs(c) > 100), 0)))
    items = items[max(i for i, (k, v) in enumerate(items) if k.startswith("directexpenditure") and v):]
    school[y], pensions[y] = (next(v for k, v in items if re.fullmatch(name, k) and v) / 1000 for name in ("elementary(and)?secondary", "employeeretirement"))
TABLE1, CODES = "Census State and Local Government Finances, Table 1", "Census State and Local Government Finances, item-code"
fill(TABLE1, K12, school, range(2009, 2022)); fill(TABLE1, PENSION, pensions, range(2009, 2023))
# Item codes: letters E, F, G and K are direct spending, and 12 is elementary and secondary education
codes = lambda y: sum(float(l[7:].split()[0]) for l in open(CENSUS / f"{y}_us_state_local.txt") if l[4] in "EFGK" and l[5:7] == "12") / 1000
fill(CODES, K12, {y: codes(y) for y in range(2022, 2025)}, range(2022, 2025))
def survey(y):                                                       # Annual Survey of Public Pensions, $: RX40 is benefits, RX80 is withdrawals
    z = zipfile.ZipFile(CENSUS / f"aspp{y}.zip"); lines = z.read(z.namelist()[0]).decode("utf-8-sig").splitlines()
    return sum(num(r["ITEM_VALUE"]) * num(r["FINAL_WEIGHT"]) for r in csv.DictReader(lines) if r["ITEM_CODE"] in ("RX40", "RX80")) / 1e6
fill("Census Annual Survey", PENSION, {y: survey(y) for y in (2023, 2024)}, (2023, 2024))

# ---------------------------------------------------------------- SHEEO: state support for colleges, $ to $ millions. Before 1980, Census scaled to match.
report = sheet(FILES / "sheeo/SHEEO_SHEF_FY25_Report_Data.xlsx", "Report Data"); us = {int(r[1]): r for r in report[1:] if str(r[0]).strip() == "U.S."}
support, research = ({y: num(r[next(i for i, c in enumerate(report[0]) if str(c).startswith(s))]) / 1e6 for y, r in us.items()}
                     for s in ("Total State and Local Support Excl", "Research - Agriculture"))
fill("SHEEO", "State and local support", support, range(1980, 2025)); fill("SHEEO", "less research, agriculture and medical", research, range(1980, 2025))
direct, charges = ({y: num(t[y][c]) / 1000 for y in range(1977, 1985)} for t, c in ((spending, "Total High Ed-Dir Exp"), (revenue, "Chg-Total High Ed")))
ratio = sum((support[y] - research[y]) / (direct[y] - charges[y]) for y in range(1980, 1985)) / 5
fill(OLD, "Direct spending on colleges", direct, range(1977, 1980), ratio); fill(OLD, "less charges to students and others", charges, range(1977, 1980), -ratio)

# ---------------------------------------------------------------- CMS: state Medicaid and CHIP dollars, and health spending by age, $ millions
nhe = list(csv.reader(open(FILES / "cms/NHE2025.csv", encoding="latin-1")))
for piece, name in (("medicaid", "Medicaid (Title XIX)"), ("chip", "CHIP (Title XIX and Title XXI)")):
    i = next(i for i, r in enumerate(nhe) if r[0].strip() == name); assert nhe[i + 2][0].strip() == "State and Local"
    for r in SPENDING:
        if r["source"].startswith("CMS") and r["age_rule"] == piece: r.update({str(y): text(num(nhe[i + 2][nhe[1].index(str(y))])) for y in STATE_YEARS})
health = {}                                                          # {(payer, year): ages 0-18, 19-44, 45-64, 65+}
detail = {(r["Payer"], r["Age Group"]): r for r in rows(FILES / "cms/age and Sex.csv") if r["Sex"] == "Total" and r["Service"] == "Total Personal Health Care"}
for payer, name in (("medicare", "Medicare"), ("medicaid", "Medicaid"), ("private_insurance", "Private health Insurance")):
    for y in range(2002, 2021, 2): a, b, c, d, e = (num(detail[name, g][str(y)]) for g in ("0-18", "19-44", "45-64", "65-84", "85+")); health[payer, y] = a, b, c, d + e
for page in pypdf.PdfReader(FILES / "cms/cms_2004_age_tables.pdf").pages:
    t = page.extract_text(); y = re.search(r"Age Group and Source of Payment, Calendar Year (1987|1996|1999)", t)
    if y:                                                            # columns: total, private, private insurance, out of pocket, other, public, Medicare, Medicaid, other
        ages = {}
        for l in t.splitlines(): ages.setdefault(l.split()[0] if l.split() else "", [num(x) for x in l.split()[1:]])
        for payer, c in (("private_insurance", 2), ("medicare", 6), ("medicaid", 7)):
            health[payer, int(y[1])] = ages["0-18"][c], ages["19-44"][c], ages["45-54"][c] + ages["55-64"][c], ages["65+"][c]
BAND = {"0": 0, "19": 1, "45": 2, "65": 3}; recent = {}
for r in AGES:
    v = health.get((r["item"], int(float(r["year"]))))
    if v and r["source"].startswith("CMS"): r["amount"] = text(sum(v) if r["from_age"] == "all" else sum(v[:3]) if r["to_age"] == "25" else v[BAND[r["from_age"]]])
    if r["item"] == "medicaid" and "2020 shares from CMS" in r["source"]: recent.setdefault(r["year"], []).append(r)
share = [x / sum(health["medicaid", 2020]) for x in health["medicaid", 2020]]
for child, mid1, mid2, aged in recent.values():                      # 2021-2024: CMS's 2020 shares, moved by MACPAC's yearly change for children and the aged
    for r, s in zip((child, mid1, mid2, aged), share): r["amount"] = text(s)
    mid1["times"] = mid2["times"] = text((1 - share[0] * float(child["times"]) - share[3] * float(aged["times"])) / (share[1] + share[2]))
save("spending.csv", SPENDING); save("ages.csv", AGES)

# ---------------------------------------------------------------- Census Bureau: population by single year of age, July 1
PEOPLE, folder = {y: {} for y in YEARS}, CENSUS / "population"; age = lambda s: s.strip().rstrip("+")
for y in range(1977, 1980):
    for r in csv.reader(open(folder / f"pe-11-{y}.csv", encoding="latin-1")):
        if len(r) > 1 and age(r[0]).isdigit() and num(r[1]) > 1000: PEOPLE[y].setdefault(int(age(r[0])), num(r[1]))
for y in range(1980, 1990):
    z = zipfile.ZipFile(folder / f"e{y - 1900}{y - 1899}rqi.zip")
    for l in z.read(z.namelist()[0]).decode("latin-1").splitlines():
        if l[2:6].strip() == f"7{y - 1900}": PEOPLE[y][int(l[6:9])] = num(l[10:20])
for y in range(1990, 2000):
    for r in csv.reader(open(folder / f"i{y}.csv", encoding="latin-1")):
        if r and r[0].strip() == f"July 1, {y}" and age(r[1]).isdigit(): PEOPLE[y][int(age(r[1]))] = num(r[2])
for r in rows(folder / "i2000.csv"):
    if r["MONTH"] == "7" and r["YEAR"] < "2010": PEOPLE[int(r["YEAR"])][int(r["AGE"])] = num(r["TOT_POP"])
for name, years in (("nc-est2020int-agesex-res", range(2010, 2020)), ("nc-est2025-agesex-res", range(2020, 2026))):
    for r in rows(folder / f"{name}.csv", "utf-8-sig"):
        if r["SEX"] == "0": [PEOPLE[y].update({int(r["AGE"]): num(r[f"POPESTIMATE{y}"])}) for y in years]
population = load("population.csv")
for r in population:
    for band in ("0-17", "18-25", "26-59", "60-64", "65+"):          # age 999 is the total
        a, b = (65, 998) if band == "65+" else map(int, band.split("-")); r[band] = round(sum(v for k, v in PEOPLE[int(r["year"])].items() if a <= k <= b))
save("population.csv", population); print("Rebuilt data/spending.csv, data/ages.csv and data/population.csv from the original files")

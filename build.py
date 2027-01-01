"""Government spending per person by age (under 26, 26-64, 65 and older), 1977-2025, in each year's own dollars.
Run: python3 build.py      Reads data/, writes results/by_program.csv and results/per_person.csv. METHODS.md explains each choice.

AGE[program][year] is the share of a program's dollars going to each of the three age groups. Each amount is multiplied by its shares
and divided by the number of people in the group. Years between two sources are a straight line; before the first and after the last, the
nearest one is held. A source band that crosses age 26 is divided by years of age, which is Penn Wharton's rule."""
import csv, re, urllib.request, warnings, zipfile
from pathlib import Path
import openpyxl, xlrd
warnings.filterwarnings("ignore", module="openpyxl")
HERE, YEARS = Path(__file__).parent, range(1977, 2026)
DATA = HERE / "data"

def num(x):
    try: return float(str(x).replace(",", ""))
    except ValueError: return 0.0
def read(name): return list(csv.DictReader(open(DATA / name, encoding="utf-8-sig")))
def table(name, *keys, value=None):                     # {year: row of numbers}, or {year: {group: value}} when a group and value are named
    out = {}
    for r in read(name):
        if value: out.setdefault(int(r[keys[0]]), {})[r[keys[1]]] = num(r[value])
        else: out[int(r[keys[0]])] = {k: num(v) for k, v in r.items()}
    return out
def sheet(name, tab=0):                                 # every row of an Excel tab, old or new format
    if name.endswith(".xls"): s = xlrd.open_workbook(DATA / name).sheet_by_index(0); return [s.row_values(i) for i in range(s.nrows)]
    book = openpyxl.load_workbook(DATA / name, data_only=True); return [list(r) for r in (book[tab] if tab else book.worksheets[0]).iter_rows(values_only=True)]
def line(d, y):                                         # straight line between the years in d
    y = min(max(y, min(d)), max(d)); lo, hi = max(k for k in d if k <= y), min(k for k in d if k >= y); f = (y - lo) / (hi - lo) if hi > lo else 0
    return [a + f * (b - a) for a, b in zip(d[lo], d[hi])] if isinstance(d[lo], (list, tuple)) else d[lo] + f * (d[hi] - d[lo])
def every(d): return {y: line(d, y) for y in YEARS}
def split(*v): return [x / sum(v) for x in v]           # dollars to shares
def mean(v): return sum(v) / len(v)

# ---------------------------------------------------------------- population by single year of age, July 1 (Census Bureau)
PEOPLE = {y: {} for y in YEARS}
for y in range(1977, 1980):
    for r in csv.reader(open(DATA / f"population/pe-11-{y}.csv", encoding="latin-1")):
        if len(r) > 1 and r[0].strip().rstrip("+").isdigit() and num(r[1]) > 1000: PEOPLE[y].setdefault(int(r[0].strip().rstrip("+")), num(r[1]))
for y in range(1980, 1990):
    z = zipfile.ZipFile(DATA / f"population/e{y - 1900}{y - 1899}rqi.zip")
    for l in z.read(z.namelist()[0]).decode("latin-1").splitlines():
        if l[2:6].strip() == f"7{y - 1900}": PEOPLE[y][int(l[6:9])] = num(l[10:20])
for y in range(1990, 2000):
    for r in csv.reader(open(DATA / f"population/i{y}.csv", encoding="latin-1")):
        if r and r[0].strip() == f"July 1, {y}" and r[1].strip().rstrip("+").isdigit(): PEOPLE[y][int(r[1].strip().rstrip("+"))] = num(r[2])
for r in read("population/i2000.csv"):
    if r["MONTH"] == "7" and r["YEAR"] < "2010": PEOPLE[int(r["YEAR"])][int(r["AGE"])] = num(r["TOT_POP"])
for name, years in (("nc-est2020int-agesex-res", range(2010, 2020)), ("nc-est2025-agesex-res", range(2020, 2026))):
    for r in read(f"population/{name}.csv"):
        if r["SEX"] == "0":
            for y in years: PEOPLE[y][int(r["AGE"])] = num(r[f"POPESTIMATE{y}"])
for d in PEOPLE.values(): d.pop(999, None)              # 999 is the total
def people(y, a, b): return sum(v for k, v in PEOPLE[y].items() if a <= k <= b)
POP = {y: (people(y, 0, 25), people(y, 26, 64), people(y, 65, 200)) for y in YEARS}

# ---------------------------------------------------------------- federal outlays, $ millions (OMB Historical Tables and Public Budget Database)
def omb(name):                                          # {row label: {year: amount}}. Where Table 11.3 repeats a year, the first column is the total
    rows = sheet(name); head = next([str(c).strip() for c in r] for r in rows if sum(bool(re.fullmatch(r"(19|20)\d\d", str(c).strip())) for c in r) > 20)
    col, out = {y: head.index(str(y)) for y in YEARS}, {}
    for r in rows:
        if any(isinstance(r[c], (int, float)) for c in col.values()): out.setdefault(" ".join(str(r[0]).split()), {y: num(r[c]) for y, c in col.items()})
    return out
FUNCTION, PAYMENT, GRANT = omb("omb/table_3.2.xlsx"), omb("omb/table_11.3.xlsx"), omb("omb/table_12.3.xlsx")
def row(t, start): return next(v for k, v in t.items() if k.startswith(start))
# Student loan accounts: Direct Loans, guaranteed loans, Sallie Mae guarantees, health education loans, repayments of Perkins and similar loans
LOANS = {"0243", "278110", "278130", "0230", "0231", "271810", "271830", "4256", "4257", "022100", "7005",
         "0247", "0340", "4299", "4305", "279830", "4248", "291500"}
accounts = sheet("omb/outlays_by_account.xlsx"); col = {str(c): i for i, c in enumerate(accounts[0])}
accounts = [r for r in accounts if str(r[col["Subfunction Code"]]) == "502"]
student_loans = {y: sum(num(r[col[str(y)]]) for r in accounts if str(r[col["Account Code"]]) in LOANS) / 1000 for y in YEARS}
for y in YEARS: assert abs(sum(num(r[col[str(y)]]) for r in accounts) / 1000 - row(FUNCTION, "502 ")[y]) < 2, "the accounts must add up to Table 3.2"

# ---------------------------------------------------------------- age shares
SHARE = {}                                              # data/shares.csv: simple "part of the whole" counts
for r in read("shares.csv"): SHARE.setdefault(r["item"], {})[int(r["year"])] = num(r["part"]) / num(r["whole"])
AGE = {k: {y: v for y in YEARS} for k, v in {"children": (1, 0, 0), "workers": (0, 1, 0), "seniors": (0, 0, 1), "chip": (.95, .05, 0)}.items()}
AGE["eitc"] = {y: (1, 0, 0) if y < 1995 else (.97, .03, 0) for y in YEARS}                 # workers without children qualify from tax year 1994
AGE["tanf"] = every({y: (s, 1 - s, 0) for y, s in SHARE["tanf_children"].items()})

# Social Security and SSI: monthly benefit dollars in December, used for the next fiscal year (SSA Annual Statistical Supplement)
adults, kids, disabled, ssi, types, dac, ssi_n = (table(f"{n}.csv", "december") for n in ("ssa_adults", "ssa_children", "ssa_disabled_workers", "ssi_payments",
                                                  "ssa_by_type_1975_2002", "ssa_disabled_adult_children", "ssi_recipients"))
def ssi_split(child, adult, old): band = adult * 8 / 47; return split(child + band, adult - band, old)
def young(d, a, b, c): return sum(d[f"n_{g}"] * d[f"avg_{g}"] * w for g, w in ((a, 1), (b, 1), (c, 1 / 5)))    # two full bands and a fifth of 25-29
def young_dac(y): return young(kids[y], "dac_18_19", "dac_20_24", "dac_25_29")             # disabled adult children
def young_disabled(y): return young(disabled[y], "under20", "20_24", "25_29")
social, supplemental = {}, {}
for y, a in adults.items():
    k, unit = kids[y], 1000 if y <= 2015 else 1                                            # thousands of people through 2015
    minors = k["n_under18"] * k["avg_under18"] + k["n_students"] * k["avg_students"]
    # The adult table includes every child in 2003 and disabled adult children through 2007. From 2008 it has no children.
    total = a["n_all"] * a["avg_all"] * unit + (0 if y == 2003 else minors if y <= 2007 else k["n_all"] * k["avg_all"])
    under = minors + young_dac(y) + young_disabled(y); over = a["n_65plus"] * a["avg_65plus"] * unit + (k["dollars_dac_65plus"] if y >= 2008 else 0)
    social[y + 1] = split(under, total - under - over, over)
    supplemental[y + 1] = ssi_split(ssi[y]["under18"], ssi[y]["age18_64"], ssi[y]["age65plus"])
# Before December 2002: dollars by type of benefit. Retired workers use each year's ages; other types keep their December 2002 ages.
DAC, DISABLED = 748660 * 551.0, 5535860 * 834.1         # all disabled adult children and all disabled workers, December 2002
SPOUSE65, WIDOW65 = (2350 * 456.80 + 22 * 292.74) / (2681 * 451.34 + 152 * 212.44), 4113 * 864.17 / (4563 * 861.09 + 207 * 548.07)
by_type = {}
for y, b in types.items():
    men, women = b["n_retired_men"], b["n_retired_women"]
    early = (b["pct_retired_men_62_64"] * men + b["pct_retired_women_62_64"] * women) / (men + women) / 100 * 831.46 / 895.00    # dollars at ages 62-64
    d = line({q: r["disabled_adult_children"] / r["all_children"] for q, r in dac.items()}, y)
    total = sum(b[x] for x in ("retired", "disabled", "spouses", "children", "mothers_fathers", "widowers", "parents", "age72_special"))
    under = b["children"] * (1 - d + d * young_dac(2002) / DAC) + b["disabled"] * young_disabled(2002) / DISABLED
    over = (b["retired"] * (1 - early) + b["spouses"] * SPOUSE65 + b["widowers"] * WIDOW65 + b["parents"] + b["age72_special"]
            + b["children"] * d * kids[2002]["dollars_dac_65plus"] / DAC)
    by_type[y] = split(under, total - under - over, over)
for y in range(1976, 2002):
    social[y + 1] = line(by_type, y)
    pairs = ("n_under18", "under18"), ("n_18_64", "age18_64"), ("n_65plus", "age65plus")    # recipients times the December 2002 average payment
    supplemental[y + 1] = ssi_split(*(ssi_n[y][n] * ssi[2002][p] / ssi_n[2002][n] for n, p in pairs))
AGE["social_security"], AGE["ssi"] = social, supplemental

# Medicare, Medicaid and private insurance: spending by age and payer (federal health accounts), then MedPAC and MACPAC after 2020
BANDS, health = ("0-18", "19-44", "45-64", "65+"), {"medicare": {}, "medicaid": {}, "private_insurance": {}}
for r in read("health_by_age_1977_1999.csv"): health[r["payer"]][int(r["year"])] = split(*(num(r[b]) for b in BANDS))
cms = {(r["Payer"], r["Age Group"]): r for r in read("cms_health_by_age_2002_2020.csv") if r["Sex"] == "Total" and r["Service"] == "Total Personal Health Care"}
for payer, name in (("medicare", "Medicare"), ("medicaid", "Medicaid"), ("private_insurance", "Private health Insurance")):
    for y in range(2002, 2021, 2):
        a, b, c, d, e = (num(cms[name, g][str(y)]) for g in ("0-18", "19-44", "45-64", "65-84", "85+")); health[payer][y] = split(a, b, c, d + e)
recent = {(r["series"], int(r["year"])): num(r["percent"]) for r in read("health_by_age_2020_2024.csv")}
child, mid1, mid2, aged = health["medicaid"][2020]
for y in range(2021, 2025):                             # the 2020 shares, moved by MACPAC's change in the child and aged shares
    c, o = child * recent["medicaid_child", y] / recent["medicaid_child", 2020], aged * recent["medicaid_aged", y] / recent["medicaid_aged", 2020]
    health["medicaid"][y] = [c, (1 - c - o) * mid1 / (mid1 + mid2), (1 - c - o) * mid2 / (mid1 + mid2), o]
for payer in ("medicaid", "private_insurance"): AGE[payer] = every({y: (a + b * 7 / 26, b * 19 / 26 + c, d) for y, (a, b, c, d) in health[payer].items()})
def by_old(old, under): return every({y: ((1 - s) * under, (1 - s) * (1 - under), s) for y, s in old.items()})    # under: Wharton's under-26 part of ages 0-64
medicare = {y: v[3] for y, v in health["medicare"].items()} | {y: 1 - recent["medicare_under65", y] / 100 for y in (2021, 2022, 2023)}
AGE["medicare"] = by_old(medicare, .002877558 / .162)
AGE["va_health"] = by_old(SHARE["va_health"], .060444444 / .509)

# SNAP: dollars for ages 0-17, 18-59 and 60+ (USDA; before 1998, recipients times 1998 benefits). USDA's household records for 2020-2024 show
# how much more a resident aged 18-25 gets than one aged 26-59, and one aged 60-64 than one 65+. Those ratios move the lines to 26 and 65.
usda, G = table("snap_usda.csv", "fiscal_year"), ("children", "adults_18_59", "age60plus")
three = {y: split(*(r[g + "_ben"] for g in G)) for y, r in usda.items()}
for y, r in table("snap_hhs.csv", "fiscal_year").items():
    counts = [r[k] for k in ("age0_17_k", "age18_59_k", "age60plus_k")]
    if y < 1998 and counts[0]: three[y] = split(*(n * usda[1998][g + "_ben"] / usda[1998][g + "_k"] for n, g in zip(counts, G)))
records = table("snap_records.csv", "fiscal_year", "age", value="benefit_dollars_per_month")
def rate(y, a, b): return sum(v for k, v in records[y].items() if a <= int(k) <= b) / people(y, a, b)
YOUNG, NEAR = mean([rate(y, 18, 25) / rate(y, 26, 59) for y in records]), mean([rate(y, 60, 64) / rate(y, 65, 200) for y in records])
AGE["snap"] = {}
for y in YEARS:
    (c, a, o), u, n = line(three, y), people(y, 18, 25) * YOUNG, people(y, 60, 64) * NEAR
    u, n = u / (u + people(y, 26, 59)), n / (n + people(y, 65, 200)); AGE["snap"][y] = (c + a * u, a * (1 - u) + o * n, o * (1 - n))

# Census Bureau's Current Population Survey (survey.py): several years pooled, each with equal weight. Income is for the year before the survey.
cps = {}
for r in read("cps.csv"): cps.setdefault((r["item"], int(r["survey_year"])), {})[r["age_group"]] = num(r["weighted_total"])
def pooled(item, periods, lag=1):
    each = lambda a, b: [split(*(cps[item, y + lag].get(g, 0) for g in ("under26", "26_64", "65plus"))) for y in range(a, b + 1) if (item, y + lag) in cps]
    return {(a + b) / 2: [mean(c) for c in zip(*each(a, b))] for a, b in periods}
HOUSING = [(1980, 1983), (1984, 1987), (1989, 1995), (1998, 2004), (2007, 2010), (2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026)]
AGE["housing"] = every(pooled("housing_homes", HOUSING, lag=0))
s = SHARE["veterans_education_under26"][1976]
AGE["veterans_education"] = every({1976: (s, 1 - s, 0), **pooled("va_education", [(1988, 1994), (1997, 2009), (2010, 2017), (2018, 2025)])})
PENSIONS = [(1988, 1994), (1997, 2003), (2006, 2009), (2010, 2013), (2014, 2017), (2018, 2021), (2022, 2025)]
AGE["state_local_pensions"], civil, military = every(pooled("state_local", PENSIONS)), pooled("civil", PENSIONS), pooled("military", PENSIONS)
def fill(system, d): u = mean([v[0] for v in d.values()]); return {y: (u, 1 - u - s, s) for y, s in SHARE[system].items()}    # only the 65+ share is published
civil, military = every({**fill("civil", civil), **civil}), every({**{y: v for y, v in military.items() if y < 2004}, **fill("military", military)})
paid = row(PAYMENT, "Civil service retirement"), row(PAYMENT, "Military retirement")
AGE["federal_retirement"] = {y: [(c * paid[0][y] + m * paid[1][y]) / (paid[0][y] + paid[1][y]) for c, m in zip(civil[y], military[y])] for y in YEARS}

# Veterans' income benefits: compensation, its survivors (DIC), pensions and their survivors. VA gives dollars for ages 55-74 and 75+;
# the count of recipients 65+ shows how many of the 55-74 group are 65 or older. Nobody is under 26, as in Wharton.
va = {(int(r["fiscal_year"]), r["part"], r["group"]): (num(r["dollars"]), num(r["recipients"])) for r in read("va_benefits_by_age.csv")}
def years(part): return sorted({k[0] for k in va if k[1] == part})
def dollars(y, part, *groups): return sum(va[y, part, g][0] for g in groups if (y, part, g) in va)
recipients = SHARE["va_compensation_recipients"]; comp = {y: s for y, s in recipients.items() if 1975 <= y < 1999}
for y in years("compensation"):
    (dt, nt), (dm, nm) = (va[y, "compensation", g] for g in (("70+", "60-69") if y == 1999 else ("75+", "56-75" if y == 2005 else "55-74")))
    if y < 2025: within = (va[y, "compensation", "all"][1] * recipients[y] - nt) / nm      # 2025 uses the 2024 split
    comp[y] = (dt + within * dm) / dollars(y, "compensation", "all")
band = dollars(1999, "survivors_dic", "66-75") / dollars(1999, "survivors_dic", "56-65", "66-75")     # the only year that divides 56-75
def survivors(part, y): return (dollars(y, part, "75+") + band * dollars(y, part, "56-75", "56-65", "66-75")) / dollars(y, part, "all")
dic = {y: survivors("survivors_dic", y) for y in years("survivors_dic")}; widow = {y: survivors("survivors_pension", y) for y in (2005, 2010)}
widow[2024] = dollars(2024, "survivors_pension", "65+") / dollars(2024, "survivors_pension", "all")
def part_of(a, b, ys): return {y: dollars(y, a, "all") / (dollars(y, a, "all") + dollars(y, b, "all")) for y in ys}
w_dic, w_widow = part_of("survivors_dic", "compensation", dic), part_of("survivors_pension", "pension", widow)
AGE["veterans_income"] = {}
for y in YEARS:
    a, b, wa, wb = line(comp, y), line(SHARE["va_pension"], y), line(w_dic, y), line(w_widow, y)
    c, p = row(PAYMENT, "Veterans service-connected compensation")[y], row(PAYMENT, "Veterans non-service connected pensions")[y]
    s = ((a * (1 - wa) + line(dic, y) * wa) * c + (b * (1 - wb) + line(widow, y) * wb) * p) / (c + p); AGE["veterans_income"][y] = (0, 1 - s, s)

# ACA credits: enrollees times the federal premium-by-age curve. People 65+ pay the age-64 premium.
curve = table("aca_age_curve.csv", "age"); AGE["aca_credits"] = {y: (0, 0, 0) for y in YEARS}
for y, r in table("aca_enrollees.csv", "year").items():
    c = "ratio_2014_2017" if y < 2018 else "ratio_2018_on"
    cost = [r[f"age_{a}_{b}"] * mean([curve[k][c] for k in range(a, b + 1)]) for a, b in ((0, 17), (18, 25), (26, 34), (35, 44), (45, 54), (55, 64))]
    AGE["aca_credits"][y] = split(sum(cost[:2]), sum(cost[2:]), r["age_65_plus"] * curve[64][c])

# Federal college aid: Pell recipients by age to 2013, then federal grant dollars. State college support: students, part-time as one third.
OLD, college = .003, {}                                 # 65 and older: 0.3% of grant dollars (2016-2024) and of students (1999)
for y, d in table("pell_recipients_by_age.csv", "award_year_ending", "age", value="recipients").items():
    college[y] = sum(v for k, v in d.items() if k == "under 17" or k.isdigit() and int(k) < 26) / (d["total"] - d["unknown"])
    if y == 2013: age25 = d["25"] / (sum(d[str(a)] for a in range(25, 31)) + .4 * d["31-40"])                     # age 25 as part of 25-34
for y, d in table("college_grants_by_age.csv", "award_year_ending", "age", value="grants_bn").items():
    college[y] = (d["18 or younger"] + d["19 to 24"] + age25 * d["25 to 34"]) / sum(d.values())
students = {}
for r in read("students_by_age.csv"):                   # fall enrollment, used for the next fiscal year
    w = 0 if r["age"].startswith(("30", "35")) else .2 if r["age"].startswith("25") else 1    # one fifth of ages 25-29
    n = num(r["full_time_thousands"]) + num(r["part_time_thousands"]) / 3
    if "unknown" not in r["age"]: t = students.setdefault(int(r["fall"]) + 1, [0, 0]); t[0] += w * n; t[1] += n
for name, d in ("college_aid", college), ("college_students", {y: a / b for y, (a, b) in students.items()}):
    AGE[name] = every({y: (u, 1 - u - OLD, OLD) for y, u in d.items()})

# WIC and food boxes (CSFP): infants and children are under 26. Women aged 18-34 are divided at 26 with the CPS. A food box costs 0.4 of WIC.
women = {y: d["18_25"] / (d["18_25"] + d["26_34"]) for (item, y), d in cps.items() if item == "wic_women"}; wic = {}; AGE["wic"] = {}
for y, r in table("wic_by_age.csv", "year").items():
    u = (r["women_under_15"] + r["women_15_17"] + line(women, y) * r["women_18_34"]) / (r["women"] - r["women_age_unknown"])
    wic[y] = (r["infants"] + r["children"] + u * r["women"]) / (r["infants"] + r["children"] + r["women"])
for y, r in table("wic_participants.csv", "fiscal_year").items():
    n, u = r["wic_participants_k"] + .4 * r["csfp_women_infants_children_k"], line(wic, y); AGE["wic"][y] = split(u * n, (1 - u) * n, .4 * r["csfp_elderly_k"])

# ---------------------------------------------------------------- state and local spending, $ millions, federal grants already taken out
school, pensions = {}, {}                               # Census: direct K-12 spending; pension benefits and withdrawals
spending, revenue = table("census/1977_2008_expenditure.csv", "Year4"), table("census/1977_2008_revenue.csv", "Year4")
for y in range(1977, 2009): school[y], pensions[y] = spending[y]["Elem Educ-Direct Exp"] / 1000, spending[y]["Emp Ret-Total Expend"] / 1000
for y in range(2009, 2023):                             # Table 1: each row's label, and its first number, the U.S. state and local total
    items = []
    for r in sheet(f"census/{next(DATA.glob(f'census/{y}.xls*')).name}"):
        label = next((re.sub("[^a-z]", "", c.lower()) for c in r[:3] if isinstance(c, str) and re.search("[A-Za-z]", c)), "")
        items.append((label, next((c for c in r[1:5] if isinstance(c, (int, float)) and abs(c) > 100), 0)))
    items = items[max(i for i, (k, v) in enumerate(items) if k.startswith("directexpenditure") and v):]
    school[y], pensions[y] = (next(v for k, v in items if re.fullmatch(name, k) and v) / 1000 for name in ("elementary(and)?secondary", "employeeretirement"))
for y in range(2022, 2025):                             # item codes: letters E, F, G, K, J are direct spending; 12 is K-12
    school[y] = sum(float(l[7:].split()[0]) for l in open(DATA / f"census/{y}_us_state_local.txt") if l[4] in "EFGKJ" and l[5:7] == "12") / 1000
for y, r in table("census/pensions_2023_2025.csv", "year").items(): pensions[y] = r["benefits_musd"] + r["withdrawals_musd"]
def k12(y):                                             # less Education Department grants for schools and all child nutrition grants
    other = ("Rehabilitation Services", "Higher education (including college housing loans)", "***Student Financial Assistance",
             "Institute of Education Sciences")
    return school[y] - GRANT["Subtotal, Education"][y] + sum(GRANT[k][y] for k in other) - GRANT["***Child Nutrition Programs"][y]
rows = sheet("sheeo_college_support.xlsx", "Report Data")
support, research = (next(i for i, c in enumerate(rows[0]) if str(c).startswith(s)) for s in ("Total State and Local Support Excl", "Research - Agriculture"))
colleges = {int(r[1]): (num(r[support]) - num(r[research])) / 1e6 for r in rows[1:] if str(r[0]).strip() == "U.S."}
census = {y: (spending[y]["Total High Ed-Dir Exp"] - revenue[y]["Chg-Total High Ed"]) / 1000 for y in range(1977, 1985)}     # college spending less charges
ratio = mean([colleges[y] / census[y] for y in range(1980, 1985)]); colleges |= {y: ratio * census[y] for y in range(1977, 1980)}    # no SHEEO data before 1980
health_state = table("state_medicaid_chip.csv", "calendar_year")
welfare = {y: r["state_musd"] for y, r in table("state_cash_welfare.csv", "fiscal_year").items()}

# ---------------------------------------------------------------- put it together
PROGRAMS = read("federal_programs.csv")                 # each federal program, its row in the OMB tables and its age rule
entries = [(y, "federal", r["program"], row({"3.2": FUNCTION, "11.3": PAYMENT}[r["omb_table"]], r["omb_row_starts_with"])[y] / 1000 - (student_loans[y] / 1000 if r["omb_row_starts_with"] == "502" else 0),
            AGE[r["age_rule"]][y]) for r in PROGRAMS for y in YEARS]
for y in range(1977, 2025):
    h = health_state[y]
    for name, amount, key in (("K-12 education", k12(y), "children"), ("College support", colleges[y], "college_students"),
            ("Medicaid", h["medicaid_state_local_musd"], "medicaid"),
            ("CHIP", h["chip_state_local_musd"], "chip"), ("Pensions", pensions[y], "state_local_pensions"), ("Cash welfare", line(welfare, y), "tanf")):
        entries.append((y, "state and local", name, amount / 1000, AGE[key][y]))
for r in read("tax_expenditures.csv"):                  # Joint Committee on Taxation, $ billions
    y, rule = int(r["fiscal_year"]), None if r["age_rule"] == "left_out" else AGE[r["age_rule"]]
    entries.append((y, "tax break" if rule else "left out", r["provision"], num(r["billions"]), rule and rule[y]))
entries += [(y, "left out", "Student loans", student_loans[y] / 1000, None) for y in YEARS]

(HERE / "results").mkdir(exist_ok=True); SUM = {}; GROUPS = ("under_26", "26_64", "65_plus")
with open(HERE / "results/by_program.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "part", "program", "billions", *("share_" + g for g in GROUPS), *("per_person_" + g for g in GROUPS)])
    for y, part, name, billions, shares in sorted(entries, key=lambda e: e[:3]):
        if shares:
            assert abs(sum(shares) - 1) < 1e-6 or not sum(shares), (y, name)
            pc = [billions * 1e9 * s / n for s, n in zip(shares, POP[y])]; SUM[y, part] = [a + b for a, b in zip(SUM.get((y, part), (0, 0, 0)), pc)]
        w.writerow([y, part, name, round(billions, 3), *([round(s, 4) for s in shares] + [round(x) for x in pc] if shares else [""] * 6)])
with open(HERE / "results/per_person.csv", "w", newline="") as f:
    measures = ("federal", "federal_tax", "federal_state_local")
    w = csv.writer(f); w.writerow(["year", *("population_" + g for g in GROUPS), *(f"{m}_{g}" for m in measures for g in (*GROUPS, "ratio"))])
    for y in YEARS:
        cells = []
        for part in (None, "tax break", "state and local"):
            v = [a + b for a, b in zip(SUM[y, "federal"], SUM.get((y, part), (0, 0, 0)))]
            cells += [""] * 4 if part == "state and local" and y == 2025 else [*map(round, v), round(v[2] / v[0], 2)]
        w.writerow([y, *map(round, POP[y]), *cells])

# ---------------------------------------------------------------- check against Penn Wharton's workbook, which is copyrighted and so downloaded, not stored
path = DATA / "wharton.xlsx"
url = "https://budgetmodel.wharton.upenn.edu/downloads/how-federal-spending-is-distributed-by-age-group-in-fy2025.xlsx"
if not path.exists(): urllib.request.urlretrieve(url, path)
wharton = [r for r in sheet("wharton.xlsx", "Table 1 Details")[1:] if r[0]]; table1 = [sum(r[2] * r[i] for r in wharton) for i in (3, 4, 5)]
assert [round(a / n) for a, n in zip(table1, (104, 168, 62))] == [4317, 7263, 43687], "Wharton's published dollars per person"
for r in PROGRAMS:
    start = r["wharton_row_with_the_same_shares"]; theirs = next(w[3:6] for w in wharton if w[0].startswith(start))
    assert not start or max(abs(a - b) for a, b in zip(theirs, AGE[r["age_rule"]][2025])) < 1e-4, (start, "should use Wharton's shares")
print("Wharton's Table 1 reproduced. FY2025 per person here:", [round(v) for v in SUM[2025, "federal"]])

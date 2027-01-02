"""Writes the chart settings in this folder from results/. Run after build.py: python3 charts/make.py
Each .json becomes a page with the same name in the main folder, drawn by the house chart template."""
import csv, json, warnings
from pathlib import Path
import openpyxl
warnings.filterwarnings("ignore", module="openpyxl")
HERE = Path(__file__).parent
def read(name): return list(csv.DictReader(open(HERE.parent / name, encoding="utf-8")))
TOTALS, PROGRAMS = read("results/per_person.csv"), read("results/by_program.csv")
PRICES = {r["year"]: float(r["index_2017_is_100"]) for r in read("data/pce.csv")}
AGENCIES = "Author's calculations from OMB, Census, CMS, SSA, JCT, BEA and other agency data"
PARTS = "Federal, state and local spending plus federal tax breaks"
METHOD = "Method follows the Penn Wharton Budget Model."
LEFT_OUT = "Counts programs with a clear age group and leaves out defense, roads, police and student loans."
DOLLARS = {"prefix": "$", "suffix": "", "decimals": 0, "compact": False}

def chart(name, kind, headline, subhead, note, series, form=DOLLARS, source=AGENCIES, **more):
    json.dump({"type": kind, "headline": headline, "subhead": subhead, "note": note, "source": source,
               "sourceUrl": "https://github.com/EconChrisClarke/Government-Spending-By-Age", "handle": "@EconChrisClarke", "xType": "year",
               "yZero": True, "format": form, "series": series, **more}, open(HERE / f"{name}.json", "w"), indent=1)
def total(name, column): return {"name": name, "data": [[int(r["year"]), float(r[column])] for r in TOTALS if r[column]]}

def programs(group, rules):                                          # dollars per person in 2024 dollars, through 2024, by kind of program
    """rules: {name: (color, text to look for in the program's name)}. The first match counts, and the last name takes what is left."""
    out = {name: {y: 0 for y in range(1977, 2025)} for name in rules}
    for r in PROGRAMS:
        if r["year"] != "2025":
            name = next((n for n, (_, words) in rules.items() if any(w in r["program"] for w in words)), list(rules)[-1])
            out[name][int(r["year"])] += float(r["per_person_" + group]) * PRICES["2024"] / PRICES[r["year"]]
    return [{"name": n, "color": rules[n][0], "data": [[y, round(v, 2)] for y, v in d.items()]} for n, d in out.items()]

chart("senior-vs-young-spending-ratio", "line", "Federal spending per senior is 8 times that per young person, down from 16 in 1987",
      "Spending per person 65 and older, divided by spending per person under 26",
      f"An 8 means $8 per senior for every $1 per young person. {LEFT_OUT} Retirement tax breaks count as going to seniors. State and local data end in 2024. {METHOD}",
      [total("Federal", "federal_ratio"), total("Federal + tax breaks", "federal_tax_ratio"), total("Federal + state and local", "federal_state_local_ratio")],
      {"prefix": "", "suffix": "x", "decimals": 1, "compact": False}, AGENCIES.replace("BEA and", "and").replace("JCT, and", "JCT and"))
chart("government-spending-per-senior-and-young-person", "line", "Government spends $53,000 a year per senior and $17,000 per person under 26", f"{PARTS}, in 2024 dollars",
      f"Adjusted for inflation with the PCE price index. {LEFT_OUT} Retirement tax breaks count as going to seniors. {METHOD}",
      [total("65 and older", "all_three_2024_dollars_65_plus"), total("Under 26", "all_three_2024_dollars_under_26")])
chart("spending-on-young-people-by-program", "area", "Schools drove nearly half the growth in spending on young people since 1977", f"{PARTS}, per person under 26, 2024 dollars",
      f"Adjusted for inflation with the PCE price index. Child credit and EITC include refunds. Stimulus checks are left out. {METHOD}",
      programs("under_26", {"K-12 schools": ("#1B3A5C", ["K-12"]), "Medicaid and CHIP": ("#2E8B7A", ["Medicaid", "CHIP"]),
                            "Child credit, EITC": ("#C71E1D", ["Child tax credit", "arned income"]), "College": ("#E8A33D", ["College", "Tuition credits", "cholarship"]),
                            "Food aid": ("#7C4A8D", ["SNAP", "School meals", "WIC"]), "Everything else": ("#9AA1AC", [])}), stacked=True)
chart("spending-on-seniors-by-program", "area", "Social Security and Medicare drove over half the growth in spending on seniors", f"{PARTS}, per person 65 and older, 2024 dollars",
      f"Adjusted for inflation with the PCE price index. Government pensions are federal, military, state and local. Retirement tax breaks all count as going to seniors, and their jump in the early 1980s is partly a change in estimates. {METHOD}",
      programs("65_plus", {"Social Security": ("#C71E1D", ["Social Security"]), "Medicare": ("#1B3A5C", ["Medicare"]), "Government pensions": ("#E8A33D", ["Pensions", "Federal retirement"]),
                           "Retirement tax breaks": ("#2E8B7A", ["pension plans", "contribution plans", "benefit plans", "IRAs", "Keogh", "aver's", "aver’s"]),
                           "Medicaid": ("#7C4A8D", ["Medicaid"]), "Veterans": ("#5B7DB1", ["Veterans"]), "Everything else": ("#9AA1AC", [])}), stacked=True)

# Wealth and income by age: medians from the Federal Reserve's Survey of Consumer Finances, in thousands of 2025 dollars
SCF = openpyxl.load_workbook(HERE.parent / "originals/scf/scf2025_tables_public_real_historical.xlsx", data_only=True)
AGES = {"35–44": ("Ages 35 to 44", "#5B7DB1"), "45–54": ("Ages 45 to 54", "#1B3A5C"), "65–74": ("Ages 65 to 74", "#E07A6E"), "75 or more": ("75 and older", "#C71E1D")}
def medians(*tabs):                                                  # a survey year heads each group of columns, and the median comes first
    out = {age: [] for age in AGES}
    for rows in (list(SCF[tab].iter_rows(values_only=True)) for tab in tabs):
        for row in rows:
            if str(row[0]).strip() in AGES: out[str(row[0]).strip()] += [[year, round(row[c], 1)] for c, year in enumerate(rows[2]) if isinstance(year, int)]
    return [{"name": AGES[age][0], "color": AGES[age][1], "data": d} for age, d in out.items()]
def survey_chart(name, headline, subhead, note, table, series):
    chart(name, "line", headline, subhead, note + " Ages are of one adult in the household. Adjusted for inflation by the Federal Reserve. The survey is done every three years.", series,
          {"prefix": "$", "suffix": "k", "decimals": 0, "compact": False}, f"Federal Reserve, Survey of Consumer Finances, 2025 historical tables (public data), {table}",
          sourceUrl="https://www.federalreserve.gov/econres/scfindex.htm")
survey_chart("median-wealth-middle-age-vs-seniors", "Middle-aged wealth is about where it was in 1989. Seniors' has more than doubled",
             "Median household net worth by age, 2025 dollars", "Net worth leaves out Social Security and traditional pensions.", "Table 4", medians("Table 4"))
survey_chart("median-income-middle-age-vs-seniors", "Seniors' incomes are up 66% to 95% since 1989. Middle-aged incomes are up 6% to 12%",
             "Median household income before taxes by age, 2025 dollars", "Income is for the year before each survey.", "Table 1", medians("Table 1 89-98", "Table 1 01-25"))

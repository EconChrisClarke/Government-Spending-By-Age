"""Federal spending plus tax expenditures per person by age, 1977-2025. Nominal dollars.

Amounts   Joint Committee on Taxation (JCT), Estimates of Federal Tax Expenditures. Each year uses the report whose first year is that fiscal
          year, or the report before it (1985, 2010, 2013, 2021). Copied into data/raw/jct/tax_expenditures_1977_2024.csv with report and
          page. 2025 comes from script 06.
Ages      Each provision has one age rule. Shares are for the same year as the amount:
  children            All under 26
  eitc                Children's families only through fiscal 1994, all under 26. From 1995, 97% under 26 and 3% ages 26-64 (Urban Institute)
  college             Ages of students, as for state college support (script 15)
  workers             All 26-64, as Wharton does for unemployment and training
  private_insurance   Private health insurance spending by age (CMS, 1987-2020). Years between are straight lines; the ends are held
  ptc                 Ages of ACA credit dollars (script 14)
  social_security     SSA (script 08)
  vet_disability      VA (script 11)
  vet_education       CPS (script 14)
  seniors, retirement All 65 and older (retirement: decision of 2026-12-30)
  left_out            Untaxed Medicare benefits. JCT stopped listing them in December 2015, so they are left out of every year and shown separately
Provisions without an age rule stay in "all ages" and are not in these figures.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data")
read = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p))))
def line(d, y):
    ks = sorted(d); y = min(max(y, ks[0]), ks[-1]); lo, hi = max(k for k in ks if k <= y), min(k for k in ks if k >= y)
    return d[lo] if lo == hi else d[lo] + (y - lo) / (hi - lo) * (d[hi] - d[lo])
AGES = ("under26", "age26_64", "age65plus")
def ages(file, program): return {int(r["fiscal_year"]): [float(r[k]) for k in AGES] for r in read("processed/" + file) if r["program"] == program}
pop = {int(r["year"]): [int(r[k]) for k in ("under_26", "age_26_64", "age_65_plus")] for r in read("processed/population.csv")}
federal = {int(r["year"]): r for r in read("processed/federal_per_person_by_age.csv")}
ssa, vets = ages("ssa_age_shares.csv", "social_security"), ages("veterans_income_age_shares.csv", "veterans_income")
vet_ed, aca = ages("aca_college_vets_ed_wic_age_shares.csv", "veterans_education"), ages("aca_college_vets_ed_wic_age_shares.csv", "aca_credits")

fte = {}                                                               # students, as in script 15
for r in read("raw/higher_ed/nces_enrollment_by_age.csv"):
    if "unknown" not in r["age"]: fte.setdefault(int(r["fall"]), {})[r["age"]] = float(r["full_time_thousands"]) + float(r["part_time_thousands"]) / 3
young = {y: 1 - sum(v * (1 if a.startswith(("30", "35")) else 0.8 if a.startswith("25") else 0) for a, v in d.items()) / sum(d.values()) for y, d in fte.items()}

phi = {}
for r in read("raw/health_by_age/private_insurance_by_age.csv"):
    if r["age"] != "Total": phi.setdefault(int(r["year"]), {})[r["age"]] = float(r["musd"])
phi_u, phi_o = {}, {}
for y, d in phi.items():
    t = sum(d.values()); phi_u[y] = (d["0-18"] + d["19-44"] * 7 / 26) / t; phi_o[y] = sum(v for a, v in d.items() if a[:2] in ("65", "75", "85")) / t

def share(rule, y):
    if rule == "children": return (1, 0, 0)
    if rule == "eitc": return (1, 0, 0) if y <= 1994 else (0.97, 0.03, 0)
    if rule == "college": u = line(young, y - 1); return (u, 1 - u - 0.003, 0.003)
    if rule == "workers": return (0, 1, 0)
    if rule == "private_insurance": return (line(phi_u, y), 1 - line(phi_u, y) - line(phi_o, y), line(phi_o, y))
    if rule == "ptc": return aca[y]
    if rule == "social_security": return ssa[y]
    if rule == "vet_disability": return vets[y]
    if rule == "vet_education": return vet_ed[y]
    if rule in ("seniors", "retirement"): return (0, 0, 1)
    raise KeyError(rule)

items = [(int(r["fiscal_year"]), r["provision"], float(r["billions"]), r["age_rule"]) for r in read("raw/jct/tax_expenditures_1977_2024.csv")]
items += [(2025, r["provision"][-90:], float(r["amount_added_bn"]), "retirement" if r["rule"].startswith("retirement") else r["rule"])
          for r in read("processed/jct_fy2025_assignments.csv") if r["rule"] != "all_ages"]
GROUPS = ("children", "eitc", "college", "workers", "private_insurance", "ptc", "social_security", "seniors", "vet_disability", "vet_education", "retirement")
by_rule, total = [], []
for y in range(1977, 2026):
    other, ret = [0, 0, 0], [0, 0, 0]
    for g in GROUPS:
        amount = sum(a for yy, _, a, rule in items if yy == y and rule == g)
        if not amount: continue
        pc = [amount * 1e9 * s / n for s, n in zip(share(g, y), pop[y])]
        by_rule.append([y, g, round(amount, 3), *[round(x) for x in pc]])
        if g == "retirement": ret = pc
        else: other = [a + b for a, b in zip(other, pc)]
    fed = [float(federal[y][k]) for k in ("pc_under_26", "pc_26_64", "pc_65_plus")]; both = [a + b + c for a, b, c in zip(fed, other, ret)]
    medicare = sum(a for yy, _, a, rule in items if yy == y and rule == "left_out")
    total.append([y, *[round(x) for x in other], round(ret[2]), *[round(x) for x in both], round(both[2] / both[0], 2), round(medicare, 1) if medicare else ""])
def write(name, head, rows):
    with open(os.path.join(ROOT, "processed", name), "w", newline="") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
write("tax_expenditures_by_rule_and_age.csv", ["year", "age_rule", "billions", "pc_under_26", "pc_26_64", "pc_65_plus"], by_rule)
write("federal_plus_tax_per_person_by_age.csv", ["year", "other_tax_pc_under_26", "other_tax_pc_26_64", "other_tax_pc_65_plus", "retirement_tax_pc_65_plus",
      "all_pc_under_26", "all_pc_26_64", "all_pc_65_plus", "ratio_65_to_under_26", "medicare_exclusion_left_out_bn"], total)
print("private insurance shares", {y: (round(phi_u[y], 3), round(phi_o[y], 3)) for y in sorted(phi_u)})
for r in total: print(r)

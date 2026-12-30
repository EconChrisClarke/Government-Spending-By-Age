"""State and local spending per person by age, 1977-2024, and the total with federal spending added. Nominal dollars.

Only programs with a clear age group are assigned. Federal grants are already taken out of every line.
  K-12                 Census school spending less federal grants (script 04). All under 26, as Wharton does for federal K-12.
  College              State and local support without research, farm programs and medical schools (SHEEO, script 05). Split by the ages of
                       students, a part-time student counting as one third. 1977-1979: Census college spending less charges times 0.69,
                       the average ratio of the two series in 1980-1984.
  Medicaid and CHIP    The state and local share as reported by CMS, by calendar year. Medicaid uses the same ages as the federal series.
  Pensions             Benefits and withdrawals paid by state and local systems. Ages from the CPS (script 12).
  Cash welfare         State money in AFDC and TANF (HHS, CRS). Same ages as the federal series. 2015-2020 is a straight line.
Everything else (police, roads, parks, prisons, public health, hospitals and so on) benefits all ages and is not assigned.
State unemployment benefits are left out here because the federal budget already counts them.
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data")
read = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p))))
def line(d, y):
    ks = sorted(d); y = min(max(y, ks[0]), ks[-1]); lo, hi = max(k for k in ks if k <= y), min(k for k in ks if k >= y)
    return d[lo] if lo == hi else d[lo] + (y - lo) / (hi - lo) * (d[hi] - d[lo])
YEARS = range(1977, 2025); AGES = ("under26", "age26_64", "age65plus")
pop = {int(r["year"]): [int(r[k]) for k in ("under_26", "age_26_64", "age_65_plus")] for r in read("processed/population.csv")}
census = {int(r["year"]): r for r in read("processed/state_local_by_function.csv")}
def ages(file, program): return {int(r["fiscal_year"]): [float(r[k]) for k in AGES] for r in read("processed/" + file) if r["program"] == program}
medicaid, tanf, pension = ages("health_age_shares.csv", "medicaid"), ages("snap_tanf_age_shares.csv", "tanf"), ages("retirement_va_health_age_shares.csv", "state_local_pensions")

# Students: full-time plus one third of part-time. Age 25 is one fifth of ages 25-29, as in Wharton. 65 and older: 0.3% (NCES, fall 1999).
fte = {}
for r in read("raw/higher_ed/nces_enrollment_by_age.csv"):
    if "unknown" not in r["age"]: fte.setdefault(int(r["fall"]), {})[r["age"]] = float(r["full_time_thousands"]) + float(r["part_time_thousands"]) / 3
young = {}
for y, d in fte.items():
    older = sum(v for a, v in d.items() if a.startswith(("30", "35"))); mid = sum(v for a, v in d.items() if a.startswith("25"))
    young[y] = 1 - (older + 0.8 * mid) / sum(d.values())

sheeo = {int(r["year"]): float(r["sheeo_less_research_ag_medical_musd"]) for r in read("processed/higher_ed_state_local.csv")}
net = lambda y: float(census[y]["higher_ed"]) - float(census[y]["tuition_and_college_charges"])
ratio = sum(sheeo[y] / net(y) for y in range(1980, 1985)) / 5
k12 = {int(r["year"]): float(r["k12_net_musd"]) for r in read("processed/k12_state_local_net.csv")}
cms = {int(r["calendar_year"]): r for r in read("raw/state_welfare/cms_state_local_medicaid_chip.csv")}
welfare = {int(r["fiscal_year"]): float(r["state_musd"]) for r in read("raw/state_welfare/afdc_tanf_state_money.csv")}
federal = {int(r["year"]): r for r in read("processed/federal_per_person_by_age.csv")}

detail, total = [], []
for y in YEARS:
    u = line(young, y - 1)                                             # fall of the year before = the fiscal year's students
    programs = {"K-12": (k12[y], (1, 0, 0)), "College": (sheeo.get(y) or ratio * net(y), (u, 1 - u - 0.003, 0.003)),
                "Medicaid": (float(cms[y]["medicaid_state_local_musd"]), medicaid[y]), "CHIP": (float(cms[y]["chip_state_local_musd"]), (0.95, 0.05, 0)),
                "Pensions": (float(census[y]["employee_retirement"]), pension[y]), "Cash welfare": (line(welfare, y), tanf[y])}
    sl = [0, 0, 0]
    for name, (musd, share) in programs.items():
        pc = [musd * 1e6 * s / n for s, n in zip(share, pop[y])]; sl = [a + b for a, b in zip(sl, pc)]
        detail.append([y, name, round(musd, 1), *[round(x) for x in pc]])
    fed = [float(federal[y][k]) for k in ("pc_under_26", "pc_26_64", "pc_65_plus")]; both = [a + b for a, b in zip(fed, sl)]
    total.append([y, *[round(x) for x in sl], *[round(x) for x in both], round(both[2] / both[0], 2)])
def write(name, head, rows):
    with open(os.path.join(ROOT, "processed", name), "w", newline="") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
write("state_local_by_program_and_age.csv", ["year", "program", "state_local_musd", "pc_under_26", "pc_26_64", "pc_65_plus"], detail)
write("federal_state_local_per_person_by_age.csv", ["year", "state_local_pc_under_26", "state_local_pc_26_64", "state_local_pc_65_plus", "all_pc_under_26", "all_pc_26_64", "all_pc_65_plus", "ratio_65_to_under_26"], total)
print("SHEEO to Census ratio, 1980-1984", round(ratio, 3), "students under 26", {y: round(v, 3) for y, v in sorted(young.items())})
for r in detail:
    if r[0] in (1977, 2000, 2024): print(r)
for r in total: print(r)

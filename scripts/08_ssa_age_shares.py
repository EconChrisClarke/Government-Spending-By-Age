"""Social Security and SSI: share of monthly benefit dollars going to each age group.

Input: four tables copied from SSA's Annual Statistical Supplement (data/raw/ssa/).
Output: data/processed/ssa_age_shares.csv. The December of year Y is used for fiscal
year Y+1, as Wharton does (December 2024 for FY2025).
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def load(name):
    with open(os.path.join(ROOT, "data/raw/ssa", name + ".csv")) as f:
        return {int(r["december"]): {k: float(v) for k, v in r.items() if k not in ("december", "source_url")}
                for r in csv.DictReader(f)}

adults, kids = load("table_5a16_adults"), load("table_5a1_4_children")
dw, ssi = load("table_5a1_2_disabled_workers"), load("table_7a1_ssi_payments")
rows = []
for y in sorted(adults):
    a, k, d, s = adults[y], kids[y], dw[y], ssi[y]
    unit = 1000 if y <= 2015 else 1            # Table 5.A16 is in thousands through December 2015
    young_kids = k["n_under18"] * k["avg_under18"] + k["n_students"] * k["avg_students"]
    all_adults = a["n_all"] * a["avg_all"] * unit
    if y == 2003:                               # that edition's row also counts children and students
        all_adults -= young_kids
    all_kids = k["n_all"] * k["avg_all"]
    total = all_adults + all_kids
    # Under 26: children, students, and disabled people under 25, plus one fifth of ages 25-29
    under26 = (young_kids
               + k["n_dac_18_19"] * k["avg_dac_18_19"] + k["n_dac_20_24"] * k["avg_dac_20_24"]
               + k["n_dac_25_29"] * k["avg_dac_25_29"] / 5
               + d["n_under20"] * d["avg_under20"] + d["n_20_24"] * d["avg_20_24"]
               + d["n_25_29"] * d["avg_25_29"] / 5)
    over65 = a["n_65plus"] * a["avg_65plus"] * unit + k["dollars_dac_65plus"]
    rows.append(["social_security", y, y + 1, round(total * 12 / 1e9, 1),
                 *(round(x / total, 5) for x in (under26, total - under26 - over65, over65))])
    band = s["age18_64"] * 8 / 47               # Wharton's rule: 18-25 is 8 of the 47 years in 18-64
    rows.append(["ssi", y, y + 1, round(s["total"] * 12 / 1e6, 1),
                 *(round(x / s["total"], 5) for x in (s["under18"] + band, s["age18_64"] - band, s["age65plus"]))])
rows.sort()
with open(os.path.join(ROOT, "data/processed/ssa_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["program", "december", "fiscal_year", "annualized_billions", "under26", "age26_64", "age65plus"])
    w.writerows(rows)

last = [r for r in rows if r[0] == "ssi"][-1]
assert [round(x, 4) for x in last[4:]] == [0.2606, 0.4805, 0.2589], "SSI must match Wharton's FY2025 shares"
print("SSI matches Wharton's FY2025 shares: 26.06 / 48.05 / 25.89")
print("Social Security, December 2024:", [r for r in rows if r[0] == "social_security"][-1][4:], "vs Wharton .02209/.13678/.84099")

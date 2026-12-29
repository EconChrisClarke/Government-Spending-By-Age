"""Social Security and SSI: share of monthly benefit dollars going to each age group.

Input: tables copied from SSA's Annual Statistical Supplement (data/raw/ssa/).
December 2002 on: benefit dollars by age, straight from the tables.
Before that, Social Security is built from benefit dollars by type (retired, disabled, widowed...). Retired workers use
their own ages each year. Other types keep their December 2002 age split. SSI uses recipients by age each year times
the December 2002 average payment. Years between benchmarks are a straight line.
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
    # What Table 5.A16 counts changes by edition: through December 2007 it includes disabled adult children
    # (listed in its rows), and December 2003 includes every child. From 2008 it excludes all children.
    if y == 2003: total = all_adults
    elif y <= 2007: total = all_adults + young_kids
    else: total = all_adults + k["n_all"] * k["avg_all"]
    # Under 26: children, students, and disabled people under 25, plus one fifth of ages 25-29
    under26 = (young_kids
               + k["n_dac_18_19"] * k["avg_dac_18_19"] + k["n_dac_20_24"] * k["avg_dac_20_24"]
               + k["n_dac_25_29"] * k["avg_dac_25_29"] / 5
               + d["n_under20"] * d["avg_under20"] + d["n_20_24"] * d["avg_20_24"]
               + d["n_25_29"] * d["avg_25_29"] / 5)
    over65 = a["n_65plus"] * a["avg_65plus"] * unit + (k["dollars_dac_65plus"] if y >= 2008 else 0)
    rows.append(["social_security", y, y + 1, round(total * 12 / 1e9, 1),
                 *(round(x / total, 5) for x in (under26, total - under26 - over65, over65))])
    band = s["age18_64"] * 8 / 47               # Wharton's rule: 18-25 is 8 of the 47 years in 18-64
    rows.append(["ssi", y, y + 1, round(s["total"] * 12 / 1e6, 1),
                 *(round(x / s["total"], 5) for x in (s["under18"] + band, s["age18_64"] - band, s["age65plus"]))])

# ---- before December 2002 ----
bytype, dac, n = load("table_5a4_5b5_by_type_1975_2002"), load("table_5f4_children"), load("table_7a9_ssi_recipients")
def line(d, y):
    lo, hi = max(k for k in d if k <= y), min(k for k in d if k >= y)
    return d[lo] if lo == hi else d[lo] + (y - lo) / (hi - lo) * (d[hi] - d[lo])
dac_share = {y: r["disabled_adult_children"] / r["all_children"] for y, r in dac.items()}
# December 2002 dollars by age within each type, 2003 Supplement, Tables 5.A16, 5.A1.2 and 5.A1.4
SPOUSE65 = (2350 * 456.80 + 22 * 292.74) / (2681 * 451.34 + 152 * 212.44)
WIDOW65 = 4113 * 864.17 / (4563 * 861.09 + 207 * 548.07)
EARLY = 831.46 / 895.00                         # average benefit of retirees 62-64 relative to all retirees
k, d = kids[2002], dw[2002]
DAC26 = (k["n_dac_18_19"] * k["avg_dac_18_19"] + k["n_dac_20_24"] * k["avg_dac_20_24"] + k["n_dac_25_29"] * k["avg_dac_25_29"] / 5) / (748660 * 551.0)
DAC65 = k["dollars_dac_65plus"] / (748660 * 551.0)
DIS26 = (d["n_under20"] * d["avg_under20"] + d["n_20_24"] * d["avg_20_24"] + d["n_25_29"] * d["avg_25_29"] / 5) / (5535860 * 834.1)
early = {}
for y, b in bytype.items():
    pct = (b["pct_retired_men_62_64"] * b["n_retired_men"] + b["pct_retired_women_62_64"] * b["n_retired_women"]) / (b["n_retired_men"] + b["n_retired_women"]) / 100
    total = sum(b[x] for x in ("retired", "disabled", "spouses", "children", "mothers_fathers", "widowers", "parents", "age72_special"))
    ds = line(dac_share, y)
    under26 = b["children"] * (1 - ds + ds * DAC26) + b["disabled"] * DIS26
    over65 = (b["retired"] * (1 - pct * EARLY) + b["spouses"] * SPOUSE65 + b["widowers"] * WIDOW65
              + b["parents"] + b["age72_special"] + b["children"] * ds * DAC65)
    early[y] = (under26 / total, over65 / total, total * 12 / 1e6)
direct = next(r for r in rows if r[0] == "social_security" and r[1] == 2002)
print("Check, December 2002: built from types", [round(x, 4) for x in early[2002][:2]], " direct", direct[4], direct[6])
assert abs(early[2002][0] - direct[4]) < .002 and abs(early[2002][1] - direct[6]) < .005
for y in range(1976, 2002):
    a, c, t = (line({q: v[i] for q, v in early.items()}, y) for i in range(3))
    rows.append(["social_security", y, y + 1, round(t, 1), round(a, 5), round(1 - a - c, 5), round(c, 5)])
    pay = [n[y][g] * ssi[2002][h] / n[2002][g] for g, h in (("n_under18", "under18"), ("n_18_64", "age18_64"), ("n_65plus", "age65plus"))]
    band = pay[1] * 8 / 47
    rows.append(["ssi", y, y + 1, "", *(round(x / sum(pay), 5) for x in (pay[0] + band, pay[1] - band, pay[2]))])
rows.sort()
with open(os.path.join(ROOT, "data/processed/ssa_age_shares.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["program", "december", "fiscal_year", "annualized_billions", "under26", "age26_64", "age65plus"])
    w.writerows(rows)

last = [r for r in rows if r[0] == "ssi"][-1]
assert [round(x, 4) for x in last[4:]] == [0.2606, 0.4805, 0.2589], "SSI must match Wharton's FY2025 shares"
print("SSI matches Wharton's FY2025 shares: 26.06 / 48.05 / 25.89")
print("Social Security, December 2024:", [r for r in rows if r[0] == "social_security"][-1][4:], "vs Wharton .02209/.13678/.84099")

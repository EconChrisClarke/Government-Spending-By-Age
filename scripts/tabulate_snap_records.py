"""Optional. Count SNAP people and benefit dollars by single year of age from USDA's public quality-control records.
Writes data/raw/snap/qc_records_by_age.csv, which is already in the repo, so this only needs to be run to check it.
Usage: python3 scripts/tabulate_snap_records.py FOLDER, where FOLDER holds the unzipped files from
  https://snapqcdata.net/datafiles : qc_pub_fy2020.csv, qc_pub_fy2022.csv, qc_pub_fy2023.csv, qc_pub_fy2024.csv
Each household's benefit is divided equally among its participating members, as USDA does."""
import csv, sys, os
from collections import defaultdict
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/raw/snap/qc_records_by_age.csv")
with open(out, "w", newline="") as g:
    w = csv.writer(g); w.writerow(["fiscal_year", "age", "people", "benefit_dollars_per_month"])
    for y in (2020, 2022, 2023, 2024):
        n, d = defaultdict(float), defaultdict(float)
        for r in csv.DictReader(open(os.path.join(sys.argv[1], f"qc_pub_fy{y}.csv"))):
            members = [r[f"AGE{i}"] for i in range(1, 19) if (r.get(f"FSAFIL{i}") or "").strip() == "1"]
            wt = float(r["FYWGT"] or 0)
            for a in members:
                if a.strip():
                    n[int(float(a))] += wt; d[int(float(a))] += wt * float(r["FSBEN"] or 0) / len(members)
        for a in sorted(n): w.writerow([y, a, round(n[a]), round(d[a])])

"""State and local support for higher education, U.S. total, FY1980-2025 (millions of nominal dollars).
SHEEO State Higher Education Finance FY2025 data: total state and local support, excluding federal stimulus.
This is government money only: no tuition, dormitories, athletics, donations or federal research grants.
Compared here with Census public-college spending, gross and net of charges (item codes A16 + A18)."""
import csv, warnings
from pathlib import Path
import openpyxl
warnings.filterwarnings('ignore')
R=Path(__file__).resolve().parents[1]
rows=list(openpyxl.load_workbook(R/'data/raw/higher_ed/SHEEO_SHEF_FY25_Report_Data.xlsx',read_only=True,data_only=True)['Report Data'].iter_rows(values_only=True))
h=list(rows[0]); c=h.index(next(x for x in h if str(x).startswith('Total State and Local Support Excl'))); m=h.index(next(x for x in h if str(x).startswith('Research - Agriculture - Medical')))
d={}; states={}; ram={}
for r in rows[1:]:
    if not r[0]: continue
    y=int(r[1]); v=float(r[c] or 0)
    if str(r[0]).strip().upper() in ('U.S.','US','UNITED STATES','U.S'): d[y]=v; ram[y]=float(r[m] or 0)
    elif 'D.C' not in str(r[0]) and 'District' not in str(r[0]): states[y]=states.get(y,0)+v
print('non-state labels:',sorted({str(r[0]) for r in rows[1:] if r[0]})[-8:])
if d: print('US row vs sum of states, 2024:',d[2024]/1e9,states[2024]/1e9)
use=d or states
sl={r['year']:r for r in csv.DictReader(open(R/'data/processed/state_local_by_function.csv'))}
with open(R/'data/processed/higher_ed_state_local.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['year','sheeo_state_local_support_musd','sheeo_less_research_ag_medical_musd','census_college_spending_musd','census_net_of_charges_musd'])
    for y in sorted(use):
        s=sl.get(str(y)); g=float(s['higher_ed']) if s else None; n=g-float(s['tuition_and_college_charges']) if s else None
        w.writerow([y,round(use[y]/1e6,1),round((use[y]-ram[y])/1e6,1),g,round(n,1) if n else None])
        if y in (1980,1990,2000,2010,2019,2024,2025): print(y,round(use[y]/1e9,1),g and round(g/1e3,1),n and round(n/1e3,1))

"""Federal outlays by subfunction and program, and federal grants to state/local governments, FY1977-2025.
OMB Historical Tables (FY2027 Budget): 3.2 (function/subfunction), 11.3 (payments for individuals, total/direct/grants),
12.3 (grants by program). Actual outlays only; estimates (2026+) are dropped. Millions of nominal dollars."""
import csv, re, warnings
from pathlib import Path
import openpyxl
warnings.filterwarnings('ignore')
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw/omb'; YEARS=range(1977,2026)
def rows(t): return list(openpyxl.load_workbook(RAW/f'hist{t}_fy2027.xlsx',data_only=True).worksheets[0].iter_rows(values_only=True))
def head(rs):
    h=next(r for r in rs[:8] if sum(bool(re.fullmatch(r'(19|20)\d\d',str(c).strip())) for c in r)>20)
    return {int(str(c)):i for i,c in enumerate(h) if re.fullmatch(r'(19|20)\d\d',str(c).strip()) and int(str(c)) in YEARS}
num=lambda x: float(x) if isinstance(x,(int,float)) else 0.0
def write(name,recs):
    with open(ROOT/'data/processed'/name,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['series','measure']+list(YEARS)); w.writerows(recs)
def t32():
    rs=rows('03z2'); h=head(rs); out=[]
    for r in rs:
        s=re.sub(r'\s+',' ',str(r[0] or '')).strip()
        if re.match(r"\d{3} |Total",s) and any(isinstance(r[h[y]],(int,float)) for y in YEARS): out.append([s,'outlays']+[num(r[h[y]]) for y in YEARS])
    return out
def t113():
    rs=rows('11z3'); h=head(rs); out=[]
    for r in rs:
        s=re.sub(r'\s+',' ',str(r[0] or '')).strip()
        if s and any(isinstance(r[h[y]],(int,float)) for y in YEARS):
            for k,m in enumerate(('total','direct','grants')): out.append([s,m]+[num(r[h[y]+k]) for y in YEARS])
    return out
def t123():
    rs=rows('12z3'); h=head(rs); out=[]; fn=''
    for r in rs:
        s=re.sub(r'\s+',' ',str(r[0] or '')).strip()
        if re.match(r'\d{3} ',s): fn=s[:3]
        if s and any(isinstance(r[h[y]],(int,float)) for y in YEARS): out.append([f'{fn}|{s}','grants']+[num(r[h[y]]) for y in YEARS])
    return out
if __name__=='__main__':
    for n,f in (('federal_by_subfunction.csv',t32),('federal_payments_for_individuals.csv',t113),('federal_grants_by_program.csv',t123)):
        o=f(); write(n,o); print(n,len(o))

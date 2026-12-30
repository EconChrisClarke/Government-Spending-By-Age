"""Federal outlays by subfunction and program, and federal grants to state/local governments, FY1977-2025.
OMB Historical Tables (FY2027 Budget): 3.2 (function/subfunction), 11.3 (payments for individuals, total/direct/grants),
12.3 (grants by program). Also splits higher education (502) into student loans and everything else, using OMB's
Public Budget Database (outlays by account). Actual outlays only; estimates (2026+) are dropped. Millions of nominal dollars."""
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
# Student loan accounts inside subfunction 502, by OMB account code: Direct Loans, guaranteed (FFEL) loans, Sallie Mae guarantees,
# Health Education Assistance Loans, and repayments of Perkins and similar campus loans. Loans to colleges for buildings are not student loans.
LOANS={'0243','278110','278130','0230','0231','271810','271830','4256','4257','022100','7005','0247','0340','4299','4305','279830','4248','291500'}
def loans():
    rs=openpyxl.load_workbook(RAW/'outlays_by_account_fy2027.xlsx',read_only=True,data_only=True).worksheets[0].iter_rows(values_only=True)
    h=[str(c) for c in next(rs)]; i=h.index; acct={}
    for r in rs:
        if str(r[i('Subfunction Code')])=='502':
            v=acct.setdefault((str(r[i('Account Code')]),r[i('Account Name')]),[0.0]*len(YEARS))
            for k,y in enumerate(YEARS): v[k]+=num(r[i(str(y))])/1000                 # thousands to millions
    assert LOANS=={c for c,n in acct if c in LOANS},'missing account'
    add=lambda keep: [round(sum(v[k] for (c,n),v in acct.items() if keep(c)),3) for k in range(len(YEARS))]
    out=[['Student loans','outlays']+add(lambda c: c in LOANS),['Higher education without student loans','outlays']+add(lambda c: c not in LOANS)]
    published=next(r for r in t32() if r[0].startswith('502 '))[2:]                     # must match Table 3.2
    worst=max(abs(a+b-p) for a,b,p in zip(out[0][2:],out[1][2:],published)); print('502 accounts vs Table 3.2, largest gap $M',round(worst,1)); assert worst<=2
    return out+[[f'account {c}: {n}','outlays']+[round(x,3) for x in v] for (c,n),v in sorted(acct.items()) if c in LOANS]
if __name__=='__main__':
    for n,f in (('federal_by_subfunction.csv',t32),('federal_payments_for_individuals.csv',t113),('federal_grants_by_program.csv',t123),('higher_education_student_loans.csv',loans)):
        o=f(); write(n,o); print(n,len(o))

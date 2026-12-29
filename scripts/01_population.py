"""Resident population by Wharton's age groups (<26, 26-64, 65+), July 1 of each year, 1977-2025.
Census Bureau single-year-of-age estimates. 1977-1979 include armed forces overseas (the only single-age
series published for those years); all later years are residents only."""
import csv, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw/population'
n=lambda s:int(str(s).replace(',','').strip())
P={}; ONE={}
def put(y,ages,total):
    ONE[y]=ages
    assert sum(ages.values())==total or abs(sum(ages.values())-total)<=60,(y,sum(ages.values()),total)
    g=lambda a,b:sum(v for k,v in ages.items() if a<=k<=b)
    P[y]=dict(year=y,under_26=g(0,25),age_26_64=g(26,64),age_65_plus=g(65,200),total=total)
for y in (1977,1978,1979):
    ages={};tot=None
    for r in csv.reader(open(RAW/f'pe-11-{y}.csv',encoding='latin-1')):
        if not r: continue
        a=r[0].strip().rstrip('+')
        if a.lower()=='all ages': tot=n(r[1])
        elif a.isdigit() and len(r)>1 and r[1].strip() and tot: ages.setdefault(int(a),n(r[1]))
    put(y,ages,tot)
for y in range(1980,1990):
    a,b=str(y)[2:],str(y+1)[2:]; z=zipfile.ZipFile(RAW/f'e{a}{b}rqi.zip'); ages={};tot=None
    for l in z.read(z.namelist()[0]).decode('latin-1').splitlines():
        f=l.split()
        # layout: series, month+yy, age, total ...   month 7 = July 1
        head=l[2:10].split(); 
        if l[2:6].strip()==f'7{a}':
            age=int(l[6:9]); v=int(l[10:20])
            if age==999: tot=v
            else: ages[age]=v
    put(y,ages,tot)
for y in range(1990,2000):
    ages={};tot=None
    for r in csv.reader(open(RAW/f'i{y}.csv',encoding='latin-1')):
        if r and r[0].strip()==f'July 1, {y}':
            k=r[1].strip().rstrip('+')
            if k.lower().startswith('all'): tot=n(r[2])
            elif k.isdigit(): ages[int(k)]=n(r[2])
    put(y,ages,tot)
D={}
for r in csv.DictReader(open(RAW/'i2000.csv')):
    if r['MONTH']=='7' and 2000<=int(r['YEAR'])<=2009: D.setdefault(int(r['YEAR']),{})[int(r['AGE'])]=int(r['TOT_POP'])
for y,a in D.items(): t=a.pop(999); put(y,a,t)
for f,ys in (('nc-est2020int-agesex-res.csv',range(2010,2020)),('nc-est2025-agesex-res.csv',range(2020,2026))):
    rows=[r for r in csv.DictReader(open(RAW/f)) if r['SEX']=='0']
    for y in ys:
        a={int(r['AGE']):int(r[f'POPESTIMATE{y}']) for r in rows}; t=a.pop(999); put(y,a,t)
assert sorted(P)==list(range(1977,2026))
with open(ROOT/'data/processed/population.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(P[1977])); w.writeheader(); [w.writerow(P[y]) for y in sorted(P)]
with open(ROOT/'data/processed/population_single_age.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['year','age','people']); [w.writerow([y,a,ONE[y][a]]) for y in sorted(ONE) for a in sorted(ONE[y])]
for y in (1977,1979,1980,1989,1990,1999,2000,2009,2010,2019,2020,2024,2025): print(P[y])

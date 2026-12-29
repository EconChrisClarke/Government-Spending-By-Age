"""State and local spending by function, U.S. total, 1977-2024 (millions of nominal dollars).

Sources (all Census Bureau, Annual Survey / Census of State and Local Government Finances):
  1977-2008  Govt_Finances historical database, record 00-1 "US STATE-LOCAL TOTAL"
  2009-2021  Table 1, "State and Local Government Finances by Level of Government"
  2022-2024  Public-use file, state-by-level estimates, record 001 (item codes, July 2026 revision)
  Pensions 2023-2025: Annual Survey of Public Pensions unit files (benefits RX40 + withdrawals RX80, weighted)

Level break: the July 2026 revision raises 2022 K-12 from $832.7B (Table 1, Oct 2024) to $859.0B, close to the
school finance survey ($856.1B). Years through 2021 have no such revision.
No year is rescaled, interpolated or inflation-adjusted.
"""
import csv, glob, re
from pathlib import Path
import openpyxl, xlrd
ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT/'data/raw/census_finance'

# concept: (database column, Table 1 row label, item-code suffixes, item-code prefixes)
EXP = 'EFGKJ'
SPEND = {
 'k12':            ('Elem Educ-Direct Exp', 'elementary & secondary', ['12']),
 'higher_ed':      ('Total High Ed-Dir Exp', 'higher education', ['16','18']),
 'other_ed':       ('Total Other Education', 'other education', ['19','21']),
 'public_welfare': ('Public Welf-Direct Exp', 'public welfare', ['67','68','73','74','75','77','79']),
 'hospitals':      ('Total Hospital-Dir Exp', 'hospitals', ['36','38']),
 'health':         ('Health-Direct Expend', 'health', ['32']),
 'corrections':    ('Total Correct-Dir Exp', 'correction', ['04','05']),
 'police':         ('Police Prot-Direct Exp', 'police protection', ['62']),
 'highways':       ('Total Highways-Dir Exp', 'highways', ['44','45']),
}
def clean(s): return re.sub(r'[^a-z& ]','',str(s or '').lower()).replace(' and ',' & ').strip()
def num(x):
    try: return float(str(x).replace(',',''))
    except ValueError: return 0.0

def database():
    ex = {int(r['Year4']):r for r in csv.DictReader(open(RAW/'govt_finances_db_us_expenditure_1972_2008.csv'))}
    rv = {int(r['Year4']):r for r in csv.DictReader(open(RAW/'govt_finances_db_us_revenue_1972_2008.csv'))}
    out = {}
    for y in sorted(ex):
        if y < 1977: continue
        e, v = ex[y], rv[y]
        o = {k:num(e[c[0]])/1e3 for k,c in SPEND.items()}
        o |= {'direct_general':num(e['Direct General Expend'])/1e3, 'total_expenditure':num(e['Direct Expenditure'])/1e3,
              'employee_retirement':num(e['Emp Ret-Total Expend'])/1e3, 'unemployment_comp':num(e['Unemp Comp-Total Exp'])/1e3,
              'insurance_trust':num(e['Total Insur Trust Ben'])/1e3,
              'tuition_and_college_charges':num(v['Chg-Total High Ed'])/1e3, 'school_lunch_charges':num(v['Chg-Elem Ed-Sch Lunch (A09)'])/1e3,
              'hospital_charges':num(v['Chg-Hospitals (A36)'])/1e3, 'federal_grants_census':num(v['Total Fed IG Revenue'])/1e3,
              'source':'Govt_Finances database'}
        out[y] = o
    return out

def table1(path):
    if path.suffix == '.xls':
        ws = xlrd.open_workbook(path).sheet_by_index(0); rows = [ws.row_values(i) for i in range(ws.nrows)]
    else:
        rows = [list(r) for r in openpyxl.load_workbook(path, data_only=True, read_only=True).worksheets[0].iter_rows(values_only=True)]
    items = []
    for r in rows:
        lab = next((clean(c) for c in r[:3] if isinstance(c,str) and re.search('[A-Za-z]',c)), None)
        val = next((float(c) for c in r[1:5] if isinstance(c,(int,float)) and abs(c) > 100), None)
        if lab and val is not None: items.append((lab,val/1e3))
    start = next(i for i,(l,_) in enumerate(items) if l.startswith('direct expenditure') and i > 40)
    first = lambda name, a=0, b=None: next((v for l,v in items[a:b] if l == name), None)
    o = {k:first(c[1], start) for k,c in SPEND.items()}
    o |= {'direct_general':first('direct general expenditure',start), 'total_expenditure':items[start][1],
          'employee_retirement':first('employee retirement',start), 'unemployment_comp':first('unemployment compensation',start),
          'insurance_trust':first('insurance trust expenditure',start),
          'tuition_and_college_charges':next((v for l,v in items[:start] if l.replace('  ',' ').startswith('institutions of higher')),None),
          'school_lunch_charges':next((v for l,v in items[:start] if l.startswith('school lunch')),None),
          'hospital_charges':first('hospitals',0,start), 'federal_grants_census':first('from federal government',0,start), 'source':'Table 1'}
    return o

def unit(path):
    u = {}
    for l in open(path):
        u[l[4:7].strip()] = u.get(l[4:7].strip(),0) + float(l[7:].split()[0])/1e3
    g = lambda pre, suf: sum(u.get(p+s,0) for p in pre for s in suf)
    o = {k:g(EXP,c[2]) for k,c in SPEND.items()}
    o |= {'employee_retirement':g('X',['11','12']) or None, 'unemployment_comp':u.get('Y05'),
          'tuition_and_college_charges':g('A',['16','18']), 'school_lunch_charges':u.get('A09'), 'hospital_charges':u.get('A36'),
          'federal_grants_census':sum(v for k,v in u.items() if k[0]=='B'), 'source':'Public-use item codes'}
    return o

if __name__ == '__main__':
    data = database()
    for y in range(2009,2023): data[y] = table1(next(RAW.glob(f'{y}.xls*')))
    a, b = data[2022], unit(RAW/'2022_us_state_local.txt')
    for y in (2022,2023,2024): data[y] = unit(RAW/f'{y}_us_state_local.txt')
    data[2022]['employee_retirement'] = a['employee_retirement']; data[2022]['unemployment_comp'] = a['unemployment_comp']
    for r in csv.DictReader(open(ROOT/'data/raw/pensions/aspp_us_benefits_withdrawals.csv')):
        if int(r['year']) in data: data[int(r['year'])]['employee_retirement'] = float(r['benefits_musd'])+float(r['withdrawals_musd'])
    print('Format check, 2022 (Table 1 vs revised item codes):')
    for k in b:
        if k!='source': print(f'  {k:30s} {a.get(k)!s:>16.16} {b[k]!s:>16.16}')
    cols = ['year']+[k for k in data[1990]]
    for y in (2023,2024): data[y]['unemployment_comp'] = None   # item code Y05 is narrower than the Table 1 line
    with open(ROOT/'data/processed/state_local_by_function.csv','w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for y in sorted(data): w.writerow({'year':y, **{k:(round(v,1) if isinstance(v,float) else v) for k,v in data[y].items()}})
    for y in (1977,1985,1995,2001,2003,2005,2008,2009,2015,2018,2022,2023,2024):
        d=data.get(y); print(y, d and {k:(round(d[k]/1e3,1) if isinstance(d.get(k),float) else d.get(k)) for k in ('k12','higher_ed','public_welfare','hospitals','employee_retirement','tuition_and_college_charges','federal_grants_census')})
    print('years', len(data), 'gaps', [(y,k) for y in data for k,v in data[y].items() if v in (None,0)])

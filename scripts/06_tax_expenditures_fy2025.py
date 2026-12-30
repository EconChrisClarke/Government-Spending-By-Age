"""Method 2 draft, FY2025: Wharton's federal outlays plus all JCT tax expenditures (JCX-45-25, Table 1).
Any provision not listed in data/assumptions/tax_expenditure_age_rules.csv stays in "all ages", as Wharton does with
programs that lack a credible age split. Wharton's row 43 (refundable credits) is left untouched in "all ages", so the
full JCT value of the child credit and EITC is added to the age groups without counting any dollar twice there."""
import csv, re, warnings
from pathlib import Path
import openpyxl
warnings.filterwarnings('ignore')
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'
TOK=r'(?:---|\[2\]|-?[\d,]+\.\d)'
txt=(R/'data/raw/jct/x-45-25.txt').read_text().split('\n')
a=next(i for i,l in enumerate(txt) if 'Table 1.--Tax Expenditure' in l and '---' in ''.join(txt[i:i+20])); b=next(i for i,l in enumerate(txt) if i>a and l.strip().startswith('Joint Committee on Taxation'))
val=lambda t: 0.0 if t in('---','[2]') else float(t.replace(',',''))
def parse(lines):
    items=[]; buf=[]
    for l in lines:
        s=re.sub(r'\s+',' ',l).strip()
        m=re.search(rf'((?:{TOK}\s*){{11}})$',s)
        if m:
            t=re.findall(TOK,m.group(1)); lab=re.sub(r'[.…]{2,}.*$','',s[:m.start()]).strip(' .…')
            full=re.sub(r'\s+',' ',' '.join(buf+[lab])).strip(); items.append((full,val(t[0]),val(t[5]))); buf=[]
        elif not s or re.fullmatch(r'\d{1,3}',s) or s.startswith(('Table 1','[Billions','Corporations','Function')): continue
        else: buf.append(s)
        if s.endswith(':') : buf=[]
    return items
items=parse(txt[a:b])
with open(P/'jct_tax_expenditures_fy2025.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['provision','corporations_bn','individuals_bn']); w.writerows(items)
print(len(items),'provisions; corporate',round(sum(i[1] for i in items),1),'individual',round(sum(i[2] for i in items),1))
# refundable (outlay) part of the premium tax credit, JCX-45-25 Table 1 footnote 3, FY2025
PTC_OUTLAY=115.8
# --- age shares: under 26, 26-64, 65+ ---
wb=openpyxl.load_workbook(R/'data/raw/wharton/pwbm_fy2025_by_age.xlsx',data_only=True)
W={r[0]:r[3:6] for r in wb['Table 1 Details'].iter_rows(min_row=2,values_only=True) if r[0]}
wh=lambda k: next(v for n,v in W.items() if n.startswith(k))
def norm(v): t=sum(v); return tuple(x/t for x in v)
pi={r['Age Group']:float(r['2020']) for r in csv.DictReader(open(R/'data/raw/cms/nhe_age_detailed.csv')) if r['Payer']=='Private health Insurance' and r['Sex']=='Total' and r['Service']=='Total Personal Health Care'}
y=pi['0-18']+pi['19-44']*7/26                       # Wharton's rule: split only the band that crosses 26
priv=(y,pi['19-44']*19/26+pi['45-64'],pi['65-84']+pi['85+'])
def dfa(col):                                        # average of the four quarters of FY2025, by age of household head
    q=[r for r in csv.DictReader(open(R/'data/raw/fed_dfa/dfa-age-levels-detail.csv')) if r['Date'] in('2024:Q4','2025:Q1','2025:Q2','2025:Q3')]
    g={k:sum(float(r[col]) for r in q if r['Category']==k) for k in('ageunder40','age40to54','age55to69','age70plus')}
    return norm((g['ageunder40']*8/22, g['ageunder40']*14/22+g['age40to54']+g['age55to69']*10/15, g['age55to69']*5/15+g['age70plus']))
SSA=next(tuple(float(r[k]) for k in('under26','age26_64','age65plus')) for r in csv.DictReader(open(P/'ssa_age_shares.csv')) if r['program']=='social_security' and r['fiscal_year']=='2025')
VET=next(tuple(float(r[k]) for k in('under26','age26_64','age65plus')) for r in csv.DictReader(open(P/'veterans_income_age_shares.csv')) if r['fiscal_year']=='2025')
SH={'children':(1,0,0),'workers':(0,1,0),'seniors':(0,0,1),'eitc':(.97,.03,0),'college':norm(wh('Education 502')),'ptc':norm(wh('Health 551: refundable')),
    'private_insurance':norm(priv),'social_security':SSA,'vet_disability':VET,'vet_education':norm(wh('Veterans 702'))}
# Decision (2026-12-30): retirement tax breaks go to people 65 and older, who receive the money. The other two are kept for comparison.
MAIN='c. All to seniors'
VERS={'a. Current account holder':{'retirement_dc':dfa('DC pension entitlements'),'retirement_db':dfa('DB pension entitlements')},
      'b. All to working age':{'retirement_dc':(0,1,0),'retirement_db':(0,1,0)},
      'c. All to seniors':{'retirement_dc':(0,0,1),'retirement_db':(0,0,1)}}
print('account-holder shares  DC',[round(x,3) for x in VERS['a. Current account holder']['retirement_dc']],' DB',[round(x,3) for x in VERS['a. Current account holder']['retirement_db']],' private insurance',[round(x,3) for x in SH['private_insurance']])
rules=list(csv.DictReader(open(R/'data/assumptions/tax_expenditure_age_rules.csv'))); used=set(); lines=[]
for n,c,i in items:
    r=[x for x in rules if x['match'] in n]; assert len(r)<=1,(n,[x['match'] for x in r])
    amt=c+i
    if r: used.add(r[0]['match']); amt-= PTC_OUTLAY if r[0]['rule']=='ptc' else 0
    lines.append((n,amt,r[0]['rule'] if r else 'all_ages'))
assert len(used)==len(rules),set(x['match'] for x in rules)-used
base=next(r for r in csv.DictReader(open(P/'wharton_replication.csv')) if r['version'].startswith('P.'))
pop={r['year']:r for r in csv.DictReader(open(P/'population.csv'))}['2025']; pop=[int(pop[k]) for k in('under_26','age_26_64','age_65_plus')]
B=[float(base[k]) for k in('under_26_bn','age_26_64_bn','age_65_plus_bn')]
out=[['Method 1: federal outlays only',*B,0,*[round(B[k]*1e9/pop[k]) for k in range(3)]]]
for v,x in VERS.items():
    T=[0,0,0]; al=0
    for n,amt,rule in lines:
        s=SH.get(rule) or x.get(rule)
        if s: T=[T[k]+amt*s[k] for k in range(3)]
        else: al+=amt
    out.append([f'Method 2{v}',*[round(B[k]+T[k],1) for k in range(3)],round(al,1),*[round((B[k]+T[k])*1e9/pop[k]) for k in range(3)]])
with open(P/'method2_fy2025_draft.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['version','under_26_bn','age_26_64_bn','age_65_plus_bn','tax_expenditures_all_ages_bn','pc_under_26','pc_26_64','pc_65_plus']); w.writerows(out)
with open(P/'jct_fy2025_assignments.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['provision','amount_added_bn','rule']); w.writerows([(n,round(a,1),r) for n,a,r in lines])
m=next(r for r in out if MAIN in r[0])
with open(P/'federal_plus_tax_per_person_by_age_fy2025.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['year','pc_under_26','pc_26_64','pc_65_plus','ratio_65_to_under_26']); w.writerow([2025,*m[5:],round(m[7]/m[5],2)])
for r in out: print(r, 'ratio', round(r[7]/r[5],1))
ret=sum(a for n,a,r in lines if r.startswith('retirement')); print('retirement total',round(ret,1),' assigned',round(sum(a for n,a,r in lines if r!='all_ages'),1),' all ages',round(sum(a for n,a,r in lines if r=='all_ages'),1))
print('largest left in all ages:',sorted([(round(a,1),n[:60]) for n,a,r in lines if r=='all_ages'],reverse=True)[:12])
# --- the same table in steps, dollars per person: outlays, then other tax breaks, then retirement tax breaks ---
def per_person(test, shares):
    return [round(sum(a*shares(r)[k] for n,a,r in lines if test(r))*1e9/pop[k]) for k in range(3)]
is_ret=lambda r: r.startswith('retirement')
steps=[['Federal outlays only',*out[0][5:]]]
names={'children':'Child credit and child care','eitc':'Earned income credit','private_insurance':'Private health insurance','college':'College',
       'social_security':'Untaxed Social Security benefits','seniors':'Extra deductions for seniors'}
for rule,label in names.items(): steps.append(['  '+label,*per_person(lambda r:r==rule,lambda r:SH[r])])
steps.append(['  Everything else',*per_person(lambda r:r in SH and r not in names,lambda r:SH[r])])
steps.append(['All non-retirement tax breaks',*per_person(lambda r:r in SH,lambda r:SH[r])])
for v,x in VERS.items(): steps.append([f'Retirement tax breaks: {v[3:]}',*per_person(is_ret,lambda r:x[r])])
with open(P/'method2_fy2025_steps.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['step','pc_under_26','pc_26_64','pc_65_plus']); w.writerows(steps)
for s in steps: print(s)

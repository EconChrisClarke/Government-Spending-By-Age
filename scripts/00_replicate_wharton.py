"""Replicate Penn Wharton Budget Model Table 1 from its 52-row workbook, then rerun the same age shares on
actual FY2025 outlays (no rescaling from FY2024) and Census mid-2025 population."""
import csv, warnings
from pathlib import Path
import openpyxl
warnings.filterwarnings('ignore')
ROOT=Path(__file__).resolve().parents[1]; P=ROOT/'data/processed'
wb=openpyxl.load_workbook(ROOT/'data/raw/wharton/pwbm_fy2025_by_age.xlsx',data_only=True)
W=[r[:9] for r in wb['Table 1 Details'].iter_rows(min_row=2,values_only=True) if r[0]]
assert len(W)==52
for r in W: assert abs(sum(r[3:7])-1)<1e-3, r[0]
tot=lambda rows,pop: ([sum(a*s[i] for a,s in rows) for i in range(4)], pop)
def show(name,rows,pop):
    t=[sum(a*s[i] for a,s in rows)/1e3 for i in range(4)]
    pc=[t[i]*1e3/pop[i] for i in range(3)]
    print(f'{name:52s} <26 {t[0]:7.1f}  26-64 {t[1]:7.1f}  65+ {t[2]:7.1f}  all-ages {t[3]:7.1f}  total {sum(t):7.1f} | per person {pc[0]:,.0f} {pc[1]:,.0f} {pc[2]:,.0f} | 65+/<26 {pc[2]/pc[0]:.1f}')
    return [name]+[round(x,1) for x in t]+[round(x) for x in pc]+[round(pc[2]/pc[0],2)]
WPOP=(104,168,62)                      # millions, as stated in Wharton's table note
pop={r['year']:r for r in csv.DictReader(open(P/'population.csv'))}['2025']
CPOP=tuple(int(pop[k])/1e6 for k in ('under_26','age_26_64','age_65_plus'))
base=[(r[2],r[3:7]) for r in W]
out=[show('A. Wharton as published',base,WPOP), show('B. A with Census mid-2025 population',base,CPOP)]
sub={r['series']:float(r['2025']) for r in csv.DictReader(open(P/'federal_by_subfunction.csv'))}
pay={r['series']:float(r['2025']) for r in csv.DictReader(open(P/'federal_payments_for_individuals.csv')) if r['measure']=='total'}
S=lambda c: next(v for k,v in sub.items() if k.startswith(c+' '))
L=lambda t: next(v for k,v in pay.items() if k.startswith(t))
ACT={'Education 501':S('501'),'Education 502':S('502'),'Education 504':S('504'),'Education 505':S('505'),
 'Health 551: Medicaid':L('Medicaid'),'Health 551: CHIP':L("Children's health"),'Health 551: refundable premium':L('Refundable Premium'),
 'Medicare':S('571'),'Income Security 602':S('602'),'Income Security 603':S('603'),'Income Security 604':S('604'),
 'Income Security 605 proxy: SNAP':L('SNAP'),'Income Security 605 proxy: Child nutrition':L('Child nutrition'),'Income Security 605 proxy: WIC':L('Supplemental feeding'),
 'Income Security 609: SSI':L('Supplemental security'),'Income Security 609: TANF':L('Family support'),'Income Security 609: Child care':L('Child care assistance'),
 'Income Security 609: Foster':L('Payments to States--Foster'),'Income Security 609: Aging':L('Aging services'),'Social Security':S('651'),
 'Veterans 701':S('701'),'Veterans 702':S('702'),'Veterans 703':S('703')}
rows=[]; used=0; comp=[]
for k,v in ACT.items():
    w=[r for r in W if r[0].startswith(k)]; assert len(w)==1,k
    rows.append((v,w[0][3:7])); used+=v; comp.append([w[0][0],round(w[0][2]),round(v),round(v-w[0][2])])
assigned={r[0] for r in W if r[6]<0.5}; assert len(assigned)==len(ACT),(len(assigned),len(ACT))
grand=next(v for k,v in sub.items() if k=='Total outlays'); rows.append((grand-used,(0,0,0,1)))
out.append(show('C. Actual FY2025 outlays, Census population',rows,CPOP))
no=[(a,s) for (a,s),k in zip(rows,list(ACT)+['x']) if k!='Education 502']+[(S('502'),(0,0,0,1))]
out.append(show('D. C with higher education (502) unassigned',no,CPOP))
own={(r['program'],r['fiscal_year']):[float(r[k]) for k in ('under26','age26_64','age65plus')]+[0] for f in ('ssa_age_shares.csv','health_age_shares.csv','snap_tanf_age_shares.csv','veterans_income_age_shares.csv','retirement_va_health_age_shares.csv','housing_age_shares.csv','aca_college_vets_ed_wic_age_shares.csv') for r in csv.DictReader(open(P/f))}
SWAP={'Social Security':'social_security','Income Security 609: SSI':'ssi','Medicare':'medicare','Health 551: Medicaid':'medicaid','Income Security 605 proxy: SNAP':'snap','Income Security 609: TANF':'tanf','Veterans 701':'veterans_income','Income Security 602':'federal_retirement','Veterans 703':'va_health','Income Security 604':'housing','Health 551: refundable premium':'aca_credits','Education 502':'college_aid','Veterans 702':'veterans_education','Income Security 605 proxy: WIC':'wic'}
def swap(which): return [(a,own[SWAP[k],'2025'] if k in which else s) for (a,s),k in zip(rows,list(ACT)+['x'])]
out.append(show('E. C with SSA shares for Social Security',swap(['Social Security']),CPOP))
out.append(show('F. E with CMS shares for Medicare',swap(['Social Security','Medicare']),CPOP))
H4=['Social Security','Medicare','Health 551: Medicaid']
out.append(show('G. F with CMS shares for Medicaid',swap(H4),CPOP))
out.append(show('H. G with USDA ages for SNAP',swap(H4+['Income Security 605 proxy: SNAP']),CPOP))
I=list(SWAP)[:7]
out.append(show('I. H with VA and HHS ages',swap(I),CPOP))
out.append(show('J. I with actual ages for federal retirement',swap(I+['Income Security 602']),CPOP))
out.append(show('K. J with VA health dollars by age',swap(I+['Income Security 602','Veterans 703']),CPOP))
K=I+['Income Security 602','Veterans 703','Income Security 604']
out.append(show('L. K with housing split among all residents',swap(K),CPOP))
out.append(show('M. L with ACA credits by premium cost',swap(K+['Health 551: refundable premium']),CPOP))
out.append(show('N. M with ages for veterans education and WIC',swap([k for k in SWAP if k!='Education 502']),CPOP))
out.append(show('O. N with ages for college aid',swap(list(SWAP)),CPOP))
LOAN=next(float(r['2025']) for r in csv.DictReader(open(P/'higher_education_student_loans.csv')) if r['series']=='Student loans')
no_loans=[(a-LOAN,s) if k=='Education 502' else (a,s) for (a,s),k in zip(swap(list(SWAP)),list(ACT)+['x'])]+[(LOAN,(0,0,0,1))]
out.append(show('P. O without student loans (project series)',no_loans,CPOP))   # used in this project's own series
with open(P/'wharton_replication.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['version','under_26_bn','age_26_64_bn','age_65_plus_bn','all_ages_bn','pc_under_26','pc_26_64','pc_65_plus','ratio_65_to_under_26']); w.writerows(out)
with open(P/'wharton_vs_actual_fy2025.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['program','wharton_scaled_musd','omb_actual_musd','difference_musd']); w.writerows(comp)
print(); [print(f'{c[0][:62]:62s} {c[1]:>10,} {c[2]:>10,} {c[3]:>+9,}') for c in sorted(comp,key=lambda c:-abs(c[3]))]

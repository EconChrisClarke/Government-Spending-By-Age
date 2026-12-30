"""PREVIEW ONLY. Federal outlays per person by age, FY1977-2025. Dollars and population are actual for each year.
Social Security, SSI, Medicare, Medicaid, SNAP, TANF, veterans' income and health benefits, federal retirement, housing, ACA credits, college aid, veterans' education and WIC
use their own shares for each year (scripts 08 to 14). The other
programs serve one age group (school meals, child care, unemployment insurance and so on) and use Wharton's fixed shares. College aid
(502) is not counted as settled, because student loan accounting is undecided. Its purpose is to test the pipeline and to size the student loan effect."""
import csv, warnings
from pathlib import Path
import openpyxl
warnings.filterwarnings('ignore')
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'
wb=openpyxl.load_workbook(R/'data/raw/wharton/pwbm_fy2025_by_age.xlsx',data_only=True)
W={r[0]:r[3:6] for r in wb['Table 1 Details'].iter_rows(min_row=2,values_only=True) if r[0]}
wh=lambda k: next(v for n,v in W.items() if n.startswith(k))
sub=list(csv.DictReader(open(P/'federal_by_subfunction.csv'))); pay=[r for r in csv.DictReader(open(P/'federal_payments_for_individuals.csv')) if r['measure']=='total']
S=lambda c: next(r for r in sub if r['series'].startswith(c+' ')); L=lambda t: next(r for r in pay if r['series'].startswith(t))
M=[('Education 501',S('501')),('Education 502',S('502')),('Education 504',S('504')),('Education 505',S('505')),('Health 551: Medicaid',L('Medicaid')),
 ('Health 551: CHIP',L("Children's health")),('Health 551: refundable',L('Refundable Premium')),('Medicare',S('571')),('Income Security 602',S('602')),('Income Security 603',S('603')),
 ('Income Security 604',S('604')),('Income Security 605 proxy: SNAP',L('SNAP')),('Income Security 605 proxy: Child',L('Child nutrition')),('Income Security 605 proxy: WIC',L('Supplemental feeding')),
 ('Income Security 609: SSI',L('Supplemental security')),('Income Security 609: TANF',L('Family support')),('Income Security 609: Child care',L('Child care assistance')),
 ('Income Security 609: Foster',L('Payments to States--Foster')),('Income Security 609: Aging',L('Aging services')),('Social Security',S('651')),('Veterans 701',S('701')),('Veterans 702',S('702')),('Veterans 703',S('703'))]
OWN={(r['program'],r['fiscal_year']):[float(r[k]) for k in('under26','age26_64','age65plus')] for f in('ssa_age_shares.csv','health_age_shares.csv','snap_tanf_age_shares.csv','veterans_income_age_shares.csv','retirement_va_health_age_shares.csv','housing_age_shares.csv','aca_college_vets_ed_wic_age_shares.csv') for r in csv.DictReader(open(P/f))}
SWAP={'Social Security':'social_security','Income Security 609: SSI':'ssi','Medicare':'medicare','Health 551: Medicaid':'medicaid','Income Security 605 proxy: SNAP':'snap','Income Security 609: TANF':'tanf','Veterans 701':'veterans_income','Income Security 602':'federal_retirement','Veterans 703':'va_health','Income Security 604':'housing','Health 551: refundable':'aca_credits','Education 502':'college_aid','Veterans 702':'veterans_education','Income Security 605 proxy: WIC':'wic'}
share=lambda k,y: ([0,0,0] if k=='Health 551: refundable' and int(y)<2014 else OWN[SWAP[k],y]) if k in SWAP else wh(k)   # no ACA credits before 2014
pop={r['year']:r for r in csv.DictReader(open(P/'population.csv'))}
with open(P/'PREVIEW_method1.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['year','pc_under_26','pc_26_64','pc_65_plus','ratio_65_to_under_26','pc_under_26_without_502','ratio_without_502','pct_of_assigned_dollars_settled'])
    for y in map(str,range(1977,2026)):
        n=[int(pop[y][k]) for k in('under_26','age_26_64','age_65_plus')]
        t=[sum(float(r[y])*share(k,y)[i] for k,r in M)*1e6/n[i] for i in range(3)]
        z=[t[i]-float(S('502')[y])*share('Education 502',y)[i]*1e6/n[i] for i in range(3)]
        cov=sum(abs(float(r[y])) for k,r in M if (k in SWAP and k!='Education 502') or (k!='Education 502' and max(wh(k))>.949))/sum(abs(float(r[y])) for k,r in M)*100
        w.writerow([y,*[round(x) for x in t],round(t[2]/t[0],2),round(z[0]),round(z[2]/z[0],2),round(cov)])
        if y in('1977','1990','2000','2010','2015','2019','2020','2021','2022','2023','2024','2025'): print(y,[round(x) for x in t],round(t[2]/t[0],1),'| without 502:',round(z[0]),round(z[2]/z[0],1),'| settled',round(cov),'%')

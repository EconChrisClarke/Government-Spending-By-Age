"""K-12 spending financed by state and local governments, per person under 26, 1977-2024 (nominal dollars).
Net = Census direct K-12 spending - federal K-12 grants - federal child nutrition grants, all in the same fiscal year.
Federal K-12 grants = Education Department grants (OMB Table 12.3) less rehabilitation, higher education, student aid and IES.
Child nutrition is removed in full because Census K-12 spending includes school meals and Wharton already counts the federal
dollars; about a third goes to non-school sites, so this slightly understates K-12."""
import csv
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'data/processed'
sl={r['year']:r for r in csv.DictReader(open(P/'state_local_by_function.csv'))}
pop={r['year']:r for r in csv.DictReader(open(P/'population.csv'))}
g={r['series']:r for r in csv.DictReader(open(P/'federal_grants_by_program.csv'))}
nut=next(r for k,r in g.items() if 'Child Nutrition Programs' in k)
OUT=['500|Rehabilitation Services','500|Higher education (including college housing loans)','500|***Student Financial Assistance','500|Institute of Education Sciences']
sub=g['500|Subtotal, Education']; out=[]
for y in sorted(sl):
    gross=float(sl[y]['k12']); fed=float(sub[y])-sum(float(g[k][y]) for k in OUT); cn=float(nut[y]); net=gross-fed-cn
    out.append([y,round(gross),round(fed),round(cn),round(net),round(gross*1e6/int(pop[y]['under_26'])),round(net*1e6/int(pop[y]['under_26']))])
with open(P/'k12_state_local_net.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['year','k12_gross_musd','federal_k12_grants_musd','child_nutrition_grants_musd','k12_net_musd','gross_per_person_under_26','net_per_person_under_26']); w.writerows(out)
for r in out:
    if int(r[0]) in (1977,1980,1990,2000,2010,2019,2021,2022,2023,2024): print(r)

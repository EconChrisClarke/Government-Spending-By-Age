# Methods

## Rules

1. Every number stays in its own year, in that year's dollars.
2. Each program's dollars are split by the share going to each age group, then divided by everyone in the group (Census population, July 1).
3. Shares are recomputed for each year. Years between two sources are a straight line. Before the first source and after the last, the nearest one is held.
4. Dollars are split by who receives the money or care, not by who counts as enrolled.
5. A dollar is counted once. Federal grants count as federal and are subtracted from state and local spending.
6. Programs without a clear age group are left out of every age group.

## Federal spending

Amounts are actual outlays from OMB Historical Tables 3.2 (by function number) and 11.3 (by program), FY2027 Budget. Each program's row and age rule is listed in `data/federal_programs.csv`.

| Program | Who gets the dollars |
|---|---|
| K-12 (501), school meals, child care, foster care | All under 26 (Wharton) |
| Job training (504), labor services (505), unemployment benefits (603) | All 26 to 64 (Wharton) |
| Aging services | All 65 and older (Wharton) |
| CHIP | 95% under 26, 5% ages 26 to 64 (Wharton) |
| Social Security (651), SSI | Benefit dollars by age, SSA Annual Statistical Supplement, each December. Before 2002, Social Security is built from dollars by type of benefit: retired workers use each year's ages, other types keep their December 2002 ages |
| Medicare (571, net of premiums), Medicaid | Spending by actual age: federal health accounts for 1977, 1987, 1996, 1999 and every second year 2002-2020, then MedPAC (Medicare) and MACPAC (Medicaid) |
| SNAP | Benefit dollars by age, USDA. Each home's benefit is split evenly among its members. Before 1998, HHS recipient counts times 1998 benefits. USDA's groups start at 18 and 60; exact ages in its household records for 2020-2024 move the lines to 26 and 65 |
| TANF and AFDC | Child recipients are under 26 and adults are 26 to 64 (HHS) |
| WIC and food boxes | Infants and children are under 26; women by age (USDA, CPS). Food boxes for older people go to 65 and older |
| Housing assistance (604) | Each home's benefit is split evenly among everyone living there, and every home counts equally (CPS) |
| Federal retirement (602) | Civil service: pension dollars by age (CPS). Military: Defense Department reports from 2010, CPS before that |
| Veterans' income benefits (701) | VA dollars by age, and SSA and VA counts of recipients 65 and older |
| Veterans' education (702) | VA education dollars by age (CPS); 1976 from CBO |
| Veterans' health care (703) | Share of VA spending on people 65 and older: 1977, 1978, 2000, 2019 |
| ACA premium credits | Enrollees by age times the federal premium-by-age curve |
| College aid (502) | Pell recipients by age through 2013, then federal grant dollars by age |

**CPS** is the Census Bureau's Current Population Survey, March supplement. Several years are pooled because the samples are small.

**Student loans are left out of every year.** The budget records revised forecasts of gains and losses, not yearly spending decisions, and they swing widely: 2022 includes $379 billion for a cancellation plan that was blocked, and $333 billion was reversed in 2023. The yearly amounts are in `by_program.csv` as "left out".

## Tax breaks

Amounts are from the Joint Committee on Taxation's (JCT) yearly reports. Each year uses the report whose first year is that fiscal year. There is none for 1985, 2010, 2013 and 2021, so those use the second year of the report before. Every line, with its report and link, is in `data/tax_expenditures.csv`.

| Tax break | Who gets it |
|---|---|
| Retirement accounts and pensions | All 65 and older, because savers generally cannot use the money until they retire |
| Extra deductions for the elderly, military retiree health | All 65 and older |
| Child credit, child care, adoption, foster care | All under 26 |
| Earned income credit | All under 26 through 1994, then 97% under 26 and 3% ages 26 to 64 (Urban Institute, Kids' Share 2026) |
| College credits, scholarships, tuition plans | Ages of college students |
| Employer and self-employed health insurance, health savings accounts | Private insurance spending by age (CMS, 1987-2020) |
| Workers' compensation, unemployment benefits, hiring credits, student loan interest | All 26 to 64 |
| Untaxed Social Security, veterans' benefits, ACA credits | Same ages as the spending program |

- **Refunds.** The child and earned income credits include the part paid as refunds. The ACA credit counts only the part not already in federal spending.
- **Retirement is the choice that matters most.** Most of these accounts belong to people under 65, and a pre-tax contribution lowers the saver's tax bill right away. Giving the FY2025 break to current account holders would change the ratio from 6.6 to 6.0 ([earlier version of this project](https://github.com/EconChrisClarke/Government-Spending-By-Age/tree/8f258f3307dfef10774357f0c194ce37952d3ebc)).
- **Untaxed Medicare benefits are left out of every year,** because JCT stopped counting them as a tax break in December 2015. They are in `by_program.csv` as "left out".

## State and local spending

| Program | Amount | Who gets the dollars |
|---|---|---|
| K-12 | Census direct spending, less Education Department grants for schools and all child nutrition grants (OMB Table 12.3) | All under 26 |
| College | State and local support excluding research, farm programs, hospitals and medical schools (SHEEO). 1977-1979: Census college spending less charges, times 0.69 | Ages of students, a part-time student counting as one third |
| Medicaid and CHIP | State and local share (CMS) | Same as federal |
| Pensions | Benefits and withdrawals paid (Census) | Pension dollars by age (CPS) |
| Cash welfare | State money in AFDC and TANF (HHS, CRS) | Same as federal |

These cover less than half of what states and localities spend from their own money. State unemployment benefits are already in the federal budget.

## Where this differs from Wharton

`build.py` reproduces Wharton's published $4,317, $7,263 and $43,687 per person for FY2025 from its workbook. This project gets $4,961, $7,338 and $41,560. The main reasons:

- **Actual amounts.** Wharton scaled FY2024 education spending to FY2025, which put K-12 at $24 billion instead of $68 billion.
- **Actual ages.** Wharton assigns some programs by eligibility, enrollment, or the age of the head of household. Its SNAP row treats everyone 60 and older as 65 and older.
- **Student loans** are left out here.
- **Population.** Wharton uses 104, 168 and 62 million people. Census counts 109, 168 and 65 million.

## Limits

- **JCT's figures are estimates made in advance.** It raised its pension estimates sharply in 1981 and 1983, which added about $800 per person 65 and older in 1983 with no change in policy. The 2009 market crash cut the retirement break by more than half for one year. The 1987 figures predate the Tax Reform Act. The 2021 and 2022 figures miss part of the expanded child credit, about $290 per person under 26 each year.
- **Housing, 1985.** One account, public housing construction loans, jumped from $1.2 billion to $13.9 billion for a single year because the government paid off old loans. It is included. Without it the 1985 federal ratio would be 15.8 instead of 14.6.
- **Housing, 2021-2022** includes pandemic rental and homeowner aid, split by the ages of people in public and subsidized housing.
- **Medicare, 2020** includes advance payments to hospitals that were paid back in 2021 and 2022.
- **Aging services** are not listed separately by OMB before the mid-1990s, which leaves out about $25 per person 65 and older.
- **Pension payments are partly counted twice.** Census counts a school district's payment into a state pension system, then the benefit when it is paid ($28.6 billion of such payments in 2008). Wharton's federal table has the same overlap.
- **Pensions in the CPS** capture only about half of the dollars paid. Only the age split is used.
- **Early years rest on fewer sources.** Civil service ages before 1988 come from 1979, state pension ages before 1991 from 1988-1994, and military ages for 1977 from 44 survey respondents.
- **State cash welfare for 2015-2020** is a straight line between 2014 and 2021.
- **Calendar and fiscal years** are treated as the same. Most state fiscal years end in June and the federal year ends in September.
- **SSA and some Education Department tables** were copied from web pages by hand because those sites block downloads by script.

## Official files in `data/`

| Files | Source |
|---|---|
| `omb/` | [OMB Historical Tables](https://www.whitehouse.gov/omb/information-resources/budget/historical-tables/) 3.2, 11.3, 12.3 and the [Public Budget Database](https://www.whitehouse.gov/omb/information-resources/budget/supplemental-materials/), outlays, FY2027 Budget |
| `population/` | Census Bureau, by single year of age: [1977-1979](https://www2.census.gov/programs-surveys/popest/tables/1900-1980/national/asrh/) (includes armed forces overseas), [1980s](https://www2.census.gov/programs-surveys/popest/datasets/1980-1990/national/asrh/), [1990s](https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/), [2000s](https://www2.census.gov/programs-surveys/popest/datasets/2000-2010/intercensal/national/), [2010s](https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/intercensal/national/asrh/), [2020-2025](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/national/asrh/) |
| `census/` | Census Bureau: [historical database](https://www2.census.gov/programs-surveys/gov-finances/datasets/historical/_IndFin_1967-2012.zip) 1977-2008, [Table 1](https://www.census.gov/programs-surveys/gov-finances/data/datasets.html) 2009-2022, item-code files 2022-2024, [pension survey](https://www.census.gov/programs-surveys/aspp.html) 2023-2025 |
| `sheeo_college_support.xlsx` | [SHEEO State Higher Education Finance](https://shef.sheeo.org/data-downloads/), FY2025 |
| `cms_health_by_age_2002_2020.csv` | [CMS National Health Expenditures by Age and Sex](https://www.cms.gov/data-research/statistics-trends-and-reports/national-health-expenditure-data/age-and-sex) |

The other files are tables copied from published reports. Each row names its source, except `wic_participants.csv` and `wic_by_age.csv` (USDA Food and Nutrition Service) and `aca_age_curve.csv` (45 CFR 147.102).

# Methods

## Rules

1. Every number stays in its own year, in that year's dollars. Only the columns named `2024_dollars` are adjusted for inflation.
2. Each program's dollars are split by the share going to each age group, then divided by everyone in the group (Census population, July 1).
3. Shares are recomputed for each year. Years between two sources are a straight line. Before the first source and after the last, the nearest one is held.
4. Dollars are split by who receives the money or care, not by who counts as enrolled.
5. A dollar is counted once. Federal grants count as federal and are subtracted from state and local spending.
6. Programs without a clear age group are left out of every age group.

## Federal spending

Amounts are actual outlays from OMB Historical Tables 3.2 (by function number) and 11.3 (by program), FY2027 Budget. Each program's row, amounts and age rule are in `data/spending.csv`.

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
| WIC and food boxes | Infants and children are under 26; women by age (USDA). Food boxes for older people go to 65 and older |
| Housing assistance (604) | Each home's benefit is split evenly among everyone living there, and every home counts equally (CPS) |
| Federal retirement (602) | Civil service: pension dollars by age (CPS). Military: Defense Department reports from 2010, CPS before that |
| Veterans' income benefits (701) | VA dollars by age, and SSA and VA counts of recipients 65 and older |
| Veterans' education (702) | VA education dollars by age (CPS); 1976 from CBO |
| Veterans' health care (703) | Share of VA spending on people 65 and older: 1977, 1978, 2000, 2019 |
| ACA premium credits | Enrollees by age times the federal premium-by-age curve |
| College aid (502) | Pell recipients by age through 2013, then federal grant dollars by age |

**CPS** is the Census Bureau's Current Population Survey, March supplement. Several years are pooled because the samples are small.

**Two loan items are left out,** because they are financing entries and not spending decisions. Both are in `data/spending.csv` as subtractions.

- **Student loans, every year.** The budget records revised forecasts of gains and losses, and they swing widely: 2022 includes $379 billion for a cancellation plan that was blocked, and $333 billion was reversed in 2023.
- **Public housing loans, 1985.** One account jumped from $1.2 billion to $13.9 billion for a single year, which matches the administration's plan that year to pay off old construction loans. Counting it would lower the 1985 federal ratio from 15.8 to 14.6.

## Tax breaks

Amounts are from the Joint Committee on Taxation's (JCT) yearly reports. Each year uses the report whose first year is that fiscal year. There is none for 1985, 2010, 2013 and 2021, so those use the second year of the report before. The child credit in 2021 also adds what Treasury paid (see below). Every line, with its report and link, is in `data/tax_expenditures.csv`.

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
- **Untaxed Medicare benefits are left out of every year,** because JCT stopped counting them as a tax break in December 2015. They are in `data/tax_expenditures.csv`, marked `left_out`.

### The 2021 child credit: Treasury's payments added to JCT's estimate

**This is the one tax break that does not come from JCT alone.** The American Rescue Plan Act, signed on March 11, 2021, raised the child credit for 2021 and paid half of it in advance, as monthly checks from July to December 2021.

- **Fiscal year 2021 is $160.9 billion: JCT's $115.4 billion plus $45.5 billion that Treasury paid from July to September 2021.** JCT published no estimate for 2021. The $115.4 billion is a forecast from [JCX-23-20](https://www.jct.gov/publications/2020/jcx-23-20/), which covers laws enacted through September 30, 2020 (page 1), so the checks are not in it. The payments are from [Treasury's October 2021 table](https://home.treasury.gov/system/files/131/Advance-CTC-Payments-Disbursed-October-2021-by-State-10142021.pdf): $61.019 billion through October, less $15.489 billion paid in October. They are on their own row in `data/tax_expenditures.csv`.
- **Fiscal year 2022 is JCT's $184.7 billion, unchanged.** [JCX-22-22](https://www.jct.gov/publications/2022/jcx-22-22/) covers laws through August 16, 2022 (page 1), so it includes the expansion. It is a forecast, but actual returns come close: $124.6 billion claimed on 2021 returns ([IRS Statistics of Income, Table 3.3, 2021](https://www.irs.gov/pub/irs-soi/21in33ar.xls), nonrefundable $8.7 billion plus refundable $115.9 billion), plus $48.1 billion in checks from October to December 2021, is $172.7 billion. The checks total $93.6 billion ([IRS, Table 1](https://www.irs.gov/pub/irs-soi/21in01actc.xls)), less the $45.5 billion above.
- **Why not use the budget's refund line for both years?** The budget (OMB, "Payment Where Child Tax Credit Exceeds Liability for Tax") shows $79.0 billion in 2021 and $131.4 billion in 2022, against JCT's $45.9 billion and $105.3 billion. The two are not measured the same way, and they differ in every year: in 2019 the budget shows $28.9 billion and JCT $46.2 billion. Swapping one for the other would mix definitions. The budget figures also appear to count whole checks, including the part that replaced a tax cut, which JCT's other line already holds.

## State and local spending

| Program | Amount | Who gets the dollars |
|---|---|---|
| K-12 | Census direct spending, less Education Department grants for schools and all child nutrition grants (OMB Table 12.3) | All under 26 |
| College | State and local support excluding research, farm programs, hospitals and medical schools (SHEEO). 1977-1979: Census college spending less charges, times 0.69 | Ages of students, a part-time student counting as one third |
| Medicaid and CHIP | State and local share (CMS) | Same as federal |
| Pensions | Benefits and withdrawals paid (Census) | Pension dollars by age (CPS) |
| Cash welfare | State money in AFDC and TANF (HHS, CRS) | Same as federal |

These cover less than half of what states and localities spend from their own money. State unemployment benefits are already in the federal budget.

## All three together, adjusted for inflation

The `all_three` columns add federal spending, federal tax breaks, and state and local spending from their own money. They end in 2024 with the state and local data. The `2024_dollars` columns multiply each year by the 2024 PCE price index over that year's index (Bureau of Economic Analysis, yearly averages, [FRED series PCEPI](https://fred.stlouisfed.org/series/PCEPI)). Calendar-year prices are used for fiscal years. Fiscal-year prices would change no year by more than 2%.

## Where this differs from Wharton

`build.py` reproduces Wharton's published $4,317, $7,263 and $43,687 per person for FY2025 from its workbook. This project gets $4,963, $7,337 and $41,560. The main reasons:

- **Actual amounts.** Wharton scaled FY2024 education spending to FY2025, which put K-12 at $24 billion instead of $68 billion.
- **Actual ages.** Wharton assigns some programs by eligibility, enrollment, or the age of the head of household. Its SNAP row treats everyone 60 and older as 65 and older.
- **Student loans** are left out here.
- **Population.** Wharton uses 104, 168 and 62 million people. Census counts 109, 168 and 65 million.

## Wealth and income by age (charts 5 and 6)

Medians are copied unchanged from the Federal Reserve's [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm), 2025 historical tables, public data version: Table 4 for net worth and Table 1 for income before taxes. They are in 2025 dollars, adjusted by the Federal Reserve with the consumer price index (CPI-U-RS), not the PCE index used elsewhere here. Net worth leaves out Social Security and defined-benefit pensions. Income is for the year before the survey. `charts/make.py` reads the numbers from `originals/scf/`. Ages under 35 and 55 to 64 are in the same tables and are not charted.

## Limits

- **JCT's figures are estimates made in advance.** It raised its pension estimates sharply in 1981 and 1983, which added about $800 per person 65 and older in 1983 with no change in policy. The 2009 market crash cut the retirement break by more than half for one year. The 1987 figures predate the Tax Reform Act.
- **Housing, 2021-2022** includes pandemic rental and homeowner aid, split by the ages of people in public and subsidized housing.
- **Medicare, 2020** includes advance payments to hospitals that were paid back in 2021 and 2022.
- **Aging services** are not listed separately by OMB before the mid-1990s, which leaves out about $25 per person 65 and older.
- **Pension payments are partly counted twice.** Census counts a school district's payment into a state pension system, then the benefit when it is paid ($28.6 billion of such payments in 2008). Wharton's federal table has the same overlap.
- **Pensions in the CPS** capture only about half of the dollars paid. Only the age split is used.
- **Early years rest on fewer sources.** Civil service ages before 1988 come from 1979, state pension ages before 1991 from 1988-1994, and military ages for 1977 from 44 survey respondents.
- **State cash welfare for 2015-2020** is a straight line between 2014 and 2021.
- **Calendar and fiscal years** are treated as the same. Most state fiscal years end in June and the federal year ends in September.
- **SSA and some Education Department tables** were copied from web pages by hand because those sites block downloads by script.

## The data tables

Every row names its source table, and most have a link. In each table, `amount` or the yearly figure is a published number, a sum of published numbers, or a calculation described in its `note` or `source`. `times` is what it is multiplied by.

- **How a rule becomes shares.** Ages under 26, 26 to 64, and 65 and older are added up. A band that crosses 26 or 65 is divided by years of age (Wharton). Where a row says `all`, ages 26 to 64 are the total less the other two.
- **Population** is the Census Bureau's estimate by single year of age, added up. 1977-1979 includes armed forces overseas.

## Original files

`extract.py` reads these and fills in all of `population.csv`, and the rows of `spending.csv` and `ages.csv` that name them as a source. Other rows (SSA, USDA, VA, Education Department, HHS, JCT and so on) were copied from published reports, and the report is named on each row.

| In `originals/` | What it is |
|---|---|
| `omb/` | [OMB Historical Tables](https://www.whitehouse.gov/omb/information-resources/budget/historical-tables/) 3.2, 11.3 and 12.3, and the [Public Budget Database](https://www.whitehouse.gov/omb/information-resources/budget/supplemental-materials/) outlays file, FY2027 Budget |
| `census/1977_2008_*.csv` | The U.S. total rows of Census's [historical finance database](https://www2.census.gov/programs-surveys/gov-finances/datasets/historical/_IndFin_1967-2012.zip), unchanged. The full Access file is 66 MB |
| `census/2009.xls` to `2022.xlsx` | Census [State and Local Government Finances](https://www.census.gov/programs-surveys/gov-finances/data/datasets.html), Table 1 |
| `census/*_us_state_local.txt` | The U.S. total lines of Census's [Individual Unit Files](https://www2.census.gov/programs-surveys/gov-finances/tables/2024/2024_Individual_Unit_Files.zip) for 2022-2024 (`22statetypepu.txt`, `23statetypepu.txt`, `24statetypepu.txt`), unchanged |
| `census/aspp*.zip` | Census [Annual Survey of Public Pensions](https://www.census.gov/programs-surveys/aspp/data/datasets.html) unit files, zipped |
| `census/population/` | Census population estimates. The link for each year is in `population.csv` |
| `cms/NHE2025.csv` | CMS [National Health Expenditures](https://www.cms.gov/data-research/statistics-trends-and-reports/national-health-expenditure-data/historical) by type of service and source of funds |
| `cms/age and Sex.csv` | CMS [health spending by age and sex](https://www.cms.gov/data-research/statistics-trends-and-reports/national-health-expenditure-data/age-and-sex), 2002-2020 |
| `cms/cms_2004_age_tables.pdf` | CMS health spending by age, 1987, 1996 and 1999 |
| `sheeo/` | [SHEEO State Higher Education Finance](https://shef.sheeo.org/data-downloads/), FY2025 report data |
| `scf/` | Federal Reserve, [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm), 2025 historical tables, public data, real dollars |

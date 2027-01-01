# Methods

## The three measures

Each is reported per person for people under 26, 26 to 64, and 65 and older, using Census population for July 1 of the same year.

1. **Federal spending.** Exactly Wharton's method. Refundable tax credits stay in row 43, "all ages".
2. **Federal spending plus tax expenditures.** Measure 1 plus every provision in the Joint Committee on Taxation's Table 1.
3. **Federal plus state and local spending.** Measure 1 plus state and local spending, net of federal grants.

## Tax expenditures (measure 2)

Rules are in `data/assumptions/tax_expenditure_age_rules.csv`. Provisions with no credible age split stay in "all ages", following Wharton.

Row 43 already holds the outlay part of the EITC and Child Tax Credit, in "all ages". Measure 2 adds the full JCT value of those credits to the age groups. No age group counts a dollar twice, but a grand total of measure 2 would count the refunds twice, so no grand total is reported. The premium tax credit is different: Wharton assigns its outlays to age groups, so only the non-outlay part ($19.3 billion of $135.1 billion) is added.

JCT cautions that tax expenditures do not account for behavior or interactions, so sums are approximate.

### Retirement accounts

Christopher Clarke's decision (2026-12-30): all retirement tax breaks (401(k)-type plans, pensions and IRAs) go to people 65 and older, because savers generally cannot use the money until they retire.

The main objection: most of the accounts belong to people under 65, and a pre-tax contribution lowers the saver's own tax bill in the year it is made. JCT's estimate is that year's revenue loss. The table shows how much the choice matters.

FY2025, dollars per person, `data/processed/method2_fy2025_steps.csv`. Every version adds the same non-retirement tax breaks. Only the retirement line changes.

| Step | Under 26 | 26-64 | 65+ |
|---|---|---|---|
| 1. Federal outlays, no tax breaks | $4,961 | $7,338 | $41,560 |
| 2. Plus all non-retirement tax breaks | $2,483 | $1,296 | $1,750 |
| 3. Plus retirement tax breaks ($384.3 billion), if given to current account holders | $95 | $1,401 | $2,139 |
| 3. Plus retirement tax breaks ($384.3 billion), if given to working age only | $0 | $2,283 | $0 |
| 3. Plus retirement tax breaks ($384.3 billion), if given to people 65 and older (**used**) | $0 | $0 | $5,947 |

Step 2 for people under 26 is mostly the child credit, the earned income credit and family health insurance, not retirement accounts. Totals by version are in `method2_fy2025_draft.csv`.

Account-holder shares come from the Federal Reserve Distributional Financial Accounts, by age of household head, applying Wharton's rule for bands that cross 26 or 65. IRAs use the defined contribution shares because the Fed does not separate them.

### Every year, 1977-2025

Script: `16_tax_expenditures_by_age.py`. Output: `federal_plus_tax_per_person_by_age.csv`, and `tax_expenditures_by_rule_and_age.csv` by age rule. Ratio is people 65 and older to people under 26.

| Year | Under 26 | 26 to 64 | 65 and older | Ratio | Ratio, federal spending only | Retirement tax breaks per person 65+ |
|---|---|---|---|---|---|---|
| 1977 | $367 | $850 | $4,684 | 12.8 | 12.7 | $419 |
| 1982 | $579 | $1,273 | $8,735 | 15.1 | 14.8 | $1,057 |
| 1983 | $627 | $1,418 | $10,515 | 16.8 | 15.1 | $1,954 |
| 1990 | $953 | $1,513 | $13,721 | 14.4 | 15.0 | $1,914 |
| 2000 | $2,092 | $2,356 | $20,632 | 9.9 | 12.2 | $2,658 |
| 2008 | $3,483 | $3,836 | $28,615 | 8.2 | 10.8 | $3,105 |
| 2009 | $4,027 | $4,648 | $28,868 | 7.2 | 9.7 | $1,343 |
| 2010 | $4,553 | $5,237 | $30,630 | 6.7 | 8.4 | $2,618 |
| 2019 | $5,522 | $5,859 | $36,670 | 6.6 | 9.4 | $4,620 |
| 2022 | $8,211 | $7,344 | $41,755 | 5.1 | 6.6 | $5,522 |
| 2024 | $7,449 | $7,949 | $46,542 | 6.2 | 7.7 | $6,322 |
| 2025 | $7,437 | $8,634 | $49,267 | 6.6 | 8.4 | $5,947 |

**Amounts.** Each year uses the JCT report whose first year is that fiscal year. There is none for 1985, 2010, 2013 or 2021, so those use the second year of the report before. Every printed line used is in `data/raw/jct/tax_expenditures_1977_2024.csv` with its report and page or table. `data/raw/jct/reports.csv` links to each report. The pre-2001 reports are mostly scans and were read from the page images. An automated search then matched 1,013 of 1,079 figures to the scanned or published text, and the other 66 were compared with the pages again. For most text reports, each row was also checked against its printed five-year total.

**Ages.** Each provision keeps the same age rule in every year, with that year's shares. The rules are listed at the top of the script. Refunds paid through the earned income and child credits are included, as in the FY2025 version. Early reports give them in a footnote, and they are added back. The FY2025 figures differ from the table above by no more than $10 because this series uses yearly student ages instead of Wharton's.

**These are estimates made in advance, not final amounts.** Breaks to know about:

- **Retirement, 1981 and 1983.** JCT raised its pension estimates sharply. Its 1982 report put employer plans at $27.5 billion for 1983. Its 1983 report put them at $49.7 billion. That adds about $800 per person 65 and older in 1983 without any change in policy.
- **Retirement, 2009.** JCT shows -$28.0 billion for traditional IRAs and says the pattern reflects economic conditions in 2008 and 2009. The retirement amount per person 65 and older falls from $3,105 to $1,343 and recovers to $2,618 in 2010.
- **1987** uses a report written before the Tax Reform Act of 1986.
- **2021 and 2022 are too low for people under 26.** The 2021 figure comes from a report written before the child credit expansion. OMB Table 11.3 shows $79.0 billion in child and dependent care credit refunds paid in 2021 and $138.9 billion in 2022. JCT's advance estimates were $47.1 billion and $107.9 billion. The shortfall is about $290 per person under 26 in each year.
- **Outside check.** JCT's earned income credit refunds are within 7% of OMB's actual payments on average (1977-2001 and 2014-2024). The widest gaps are 1980 (30% too high) and 1989 (25% too high).
- **Untaxed Medicare benefits are left out of every year.** JCT listed them from 1987 to 2014 and dropped them in its December 2015 report because no provision of tax law excludes them. Keeping them would create a false drop in 2015. They were $61.0 billion in 2014, or $1,317 per person 65 and older, which would move that year's ratio from 6.7 to 7.0. The yearly amounts are in the last column of the output.
- **Cafeteria plans** are added to employer health insurance for 1984-1994 only. From the 1995 report on, JCT's health line already includes them.
- **1987 IRAs** come from the 1985 report because the line is cut off in the scan. **The 2016 premium credit** uses the average outlay share of 2015 and 2017 because the JCT footnote figure ($0.1 billion) is not plausible.
- **Private insurance ages** start in 1987. Earlier years use 1987's, and years after 2020 use 2020's.

## Medicare is net of premiums

OMB Table 13.1, FY2025: Medicare trust fund outgo was $1,189.0 billion. Subtracting premiums ($178.6 billion) and other receipts ($14.3 billion) gives $996.2 billion. Wharton's Medicare row is $996.7 billion, and the OMB function 570 figure is the same.

## Wharton's method, from its technical appendix

1. Start from Treasury outlays for the year ($7,010.0 billion in FY2025).
2. Split them into 52 program rows using OMB historical tables.
3. Assign programs with direct age targeting first, such as K-12, child nutrition and aging services.
4. Use official age shares for mixed programs.
5. If a source's age band crosses 26 or 65, split only that band, in proportion to years of age.
6. Assign spending to the person served, not the institution or household that is paid.
7. Leave public goods, financing costs and programs without a credible age split in "all ages".

Per-person figures divide by everyone in the age group, not by program participants.

## Findings from the replication

`data/processed/wharton_replication.csv` and `wharton_vs_actual_fy2025.csv`

- **The published table reproduces exactly.**
- **Education rows were rescaled.** Wharton applied FY2024 subfunction shares to the FY2025 education total. FY2024 higher education was $161.0 billion, inflated by student loan accounting. As a result, K-12 (501) appears as $24.4 billion against an actual $68.4 billion, and higher education (502) as $37.3 billion against an actual -$35.0 billion. The education total is about right ($71.0 billion against $72.0 billion), and the errors nearly cancel for people under 26.
- **Population.** Wharton states about 104 million people under 26 and 62 million aged 65 and older. Census estimates for mid-2025 are 108.9 and 64.6 million. The Census count under **25** in the prior vintage was 104.5 million (July 2024), so Wharton's denominator may be an under-25 count. That is an inference, not something Wharton states.
- **Refundable tax credits.** The outlay portions of the EITC and Child Tax Credit sit in "all ages" (row 43).

| FY2025 version | Under 26 | 26-64 | 65+ | 65+ to under 26 |
|---|---|---|---|---|
| A. Wharton as published | $4,317 | $7,263 | $43,687 | 10.1 |
| B. A with Census mid-2025 population | $4,124 | $7,250 | $41,918 | 10.2 |
| C. Actual FY2025 outlays, Census population | $4,036 | $7,264 | $41,975 | 10.4 |
| D. C with higher education left unassigned | $4,258 | $7,328 | $41,977 | 9.9 |
| E. C with SSA shares for Social Security | $3,990 | $7,128 | $42,411 | 10.6 |
| F. E with CMS and MedPAC shares for Medicare | $3,992 | $7,192 | $42,241 | 10.6 |
| G. F with CMS and MACPAC shares for Medicaid | $4,374 | $7,055 | $41,954 | 9.6 |
| H. G with exact ages for SNAP | $4,442 | $7,062 | $41,820 | 9.4 |
| I. H with VA and HHS ages for SSI, veterans' income and TANF | $4,433 | $7,051 | $41,867 | 9.4 |
| J. I with actual ages for federal retirement | $4,421 | $7,298 | $41,244 | 9.3 |
| K. J with VA health dollars by age | $4,405 | $7,221 | $41,472 | 9.4 |
| L. K with housing aid split among all residents | $4,514 | $7,146 | $41,482 | 9.2 |
| M. L with ACA credits by premium cost | $4,368 | $7,216 | $41,546 | 9.5 |
| N. M with ages for veterans' education and WIC | $4,404 | $7,189 | $41,556 | 9.4 |
| O. N with ages for college aid | $4,396 | $7,194 | $41,556 | 9.5 |
| P. O without student loans (this project's series) | $4,961 | $7,338 | $41,560 | 8.4 |

A to D use Wharton's own FY2025 age shares. P is the starting point for measures 2 and 3.

## Social Security and SSI age shares by year

`scripts/08_ssa_age_shares.py` computes the share of monthly benefit dollars by age from SSA's Annual Statistical Supplement, Tables 5.A1.2, 5.A1.4, 5.A16 and 7.A1, for December 2002 through December 2024. December of one year is used for the next fiscal year, as Wharton does.

- **SSI** reproduces Wharton's FY2025 shares exactly (26.06 / 48.05 / 25.89).
- **Social Security does not.** Wharton labels its row an estimate and does not publish the calculation.

| Social Security, FY2025 | Under 26 | 26-64 | 65+ |
|---|---|---|---|
| Wharton | 2.21% | 13.68% | 84.10% |
| SSA tables | 1.89% | 12.23% | 85.88% |
| Change in federal spending per person | -$46 | -$136 | +$435 |

Survivor and spouse beneficiaries under 26 who are not children are counted as 26-64. SSA tables do not separate them for every year, and the number is tiny.

**What the adult table counts changes over time.** Table 5.A16 includes disabled adult children through December 2007, and December 2003 includes every child. The script adjusts for both.

**Before December 2002** SSA's website has no table of benefit dollars by age, so shares are built from Table 5.A4 (dollars by benefit type), for December 1975, 1980 and every year from 1985.

- Retired workers: split by their actual ages each year (Table 5.B5).
- Children: under 26, except disabled adult children (Table 5.F4).
- Disabled workers, spouses, widows and widowers: December 2002 age split.
- SSI: recipients by age each year (Table 7.A9) times December 2002 average payments.
- Years between benchmarks: a straight line.

Check: for December 2002 this method gives 75.71% to people 65 and older. The direct tables give 75.68%.

## Medicare and Medicaid age shares by year

`scripts/09_health_age_shares.py`. All benchmark sources are the federal government's own health accounts, by age and payer.

| Years | Source |
|---|---|
| 1977 | Waldo et al., "Health expenditures by age group, 1977 and 1987", Health Care Financing Review 10(4), Table 2 |
| 1987, 1996, 1999 | CMS, 2004 Age Tables, "Personal Health Care Spending by Age Group and Source of Payment" |
| 2002-2020, every second year | CMS, National Health Expenditures by Age and Sex |
| Medicare 2021-2023 | MedPAC Data Books, 2024-2026, Chart 2-2 |
| Medicaid 2021-2024 | CMS 2020 shares moved by MACPAC's yearly change in child and aged shares, MACStats Exhibit 21 |

Years between benchmarks are a straight line. The last available year is held through FY2025. Calendar years are used for the fiscal year of the same number.

- **Under 26, Medicare:** Wharton's own split of the under-65 share in every year.
- **Under 26, Medicaid:** ages 0-18 plus 7/26 of ages 19-44, which is Wharton's rule for a band that crosses 26. For 1977, ages 19-64 are divided as in 1987.

Checks on 65+ shares:

| Overlap | Older source | Newer source |
|---|---|---|
| Medicare 2002 | 86.6% | 86.0% |
| Medicaid 2002 | 28.8% | 28.5% |
| Medicaid 1987 (1989 article, 2004 tables) | 39.5% | 41.4% |
| Medicare 2020 (MedPAC, CMS) | 82.2% | 82.1% |
| Medicaid 2020 (MACPAC, CMS) | 22.1% | 20.9% |

**Medicaid differs from Wharton.**

| Medicaid, FY2025 | Under 26 | 26-64 | 65+ |
|---|---|---|---|
| Wharton | 21.8% | 53.8% | 24.4% |
| Health accounts by age, updated with MACPAC | 28.0% | 50.4% | 21.6% |
| Change in federal spending per person | +$382 | -$137 | -$287 |

Both start from 2020 data published by the Centers for Medicare & Medicaid Services (CMS), the federal agency that runs Medicare and oversees Medicaid.

- **Wharton** uses CMS's 2023 Medicaid and CHIP Beneficiary Profile (slide 17), which groups people by why they qualify: children 0-20, 15.7%; adults 21-64, 29.8%; 65 and older, 21.6%; people with disabilities of any age, 32.8%. The profile gives no ages for the disability group, so Wharton assumes 8% under 26, 82% ages 26-64 and 10% 65 and older. It calls that split "inferential". Applying its rules to these figures gives 21.7 / 53.3 / 24.9, close to its published 21.8 / 53.8 / 24.4 but not exact.
- **This project** uses CMS's National Health Expenditures by Age and Sex, which groups everyone by actual age, so no assumption about disability is needed. It is also available for many years.

In the age data, ages 0-18 account for 19.5% of 2020 spending. That is 3.8 points more than the profile's 15.7% for children 0-20 without disabilities. The gap suggests that children with disabilities alone account for more than Wharton's 8% of the disability group. The two publications define spending slightly differently, so this is indicative.

The weak point of the age data is that ages 19-44 are one group. The 7/26 rule supplies 8.5 of the 28.0 points for people under 26.

## SNAP and TANF age shares by year

`scripts/10_snap_tanf_age_shares.py`

**Wharton's SNAP row counts ages 60 and older as 65 and older.** It uses USDA's figures of 39% children and 20% elderly for FY2023. USDA defines elderly as 60 or older. It also counts adults 18-25 as working age.

| SNAP, FY2023 | Under 26 | 26-64 | 65+ |
|---|---|---|---|
| Wharton (share of participants) | 39.0% | 41.0% | 20.0% |
| USDA household records (share of benefits, exact ages) | 46.4% | 42.0% | 11.6% |

- **1998-2024:** benefit dollars for children, adults 18-59 and people 60 and older, from USDA's yearly Characteristics reports. FY2004 and FY2021 are filled in with a straight line.
- **1980, 1985-1997:** recipients from HHS's Welfare Indicators report, Table 8, times 1998 benefits per person. 1977-1979 use 1980.
- **Moving to ages 26 and 65:** USDA's public household records for FY2020, 2022, 2023 and 2024 give exact ages. A resident aged 18-25 receives 0.84 times as much as one aged 26-59, and one aged 60-64 receives 1.37 times as much as one aged 65 or older. Those ratios are applied to each year's Census population. The result is within 1 percentage point of the exact records in all four years. For earlier years the ratios are an assumption.
- `scripts/tabulate_snap_records.py` reproduces USDA's published FY2023 and FY2024 age tables from the records.

**TANF** (AFDC before 1997): child recipients go to under 26 and adults to 26-64, as in Wharton. Recipients come from HHS, Table 7, for 1975, 1980 and 1985-2024. These include separate state programs, so the FY2023 child share is 71%, against Wharton's 75% for federal cash aid only.

## Veterans' income benefits by year (subfunction 701)

`scripts/11_veterans_income_age_shares.py`. Four parts, weighted by OMB outlays: disability compensation, payments to survivors, veterans' pensions and survivors' pensions.

- **Compensation, 1999-2025:** VA Annual Benefits Reports give dollars for ages 55-74 and 75 and older. The number of recipients aged 65 and older (SSA Table 9.F1 through 2016, VA county files for 2019, 2020 and 2024) shows how much of the 55-74 group is 65 or older. FY2025 uses the FY2024 split.
- **Compensation, 1977-1998:** the share of recipients who are 65 or older. In 1999 the recipient share (38.8%) and the dollar share (38.4%) are nearly the same.
- **Survivors and pensions:** VA dollars by age, and SSA counts for pensions through 2016. Before 1999 (survivors) and 2005 (survivors' pensions) the earliest split is held.
- **Under 26 is zero,** as in Wharton. VA's youngest reported group is 34 and under, so veterans under 26 cannot be separated.

FY2025: 38.9% to people 65 and older, against 37.4% in Wharton. The share was 34.7% in 1977, peaked near 54% in 1990 as World War II veterans aged, and fell to 39% by 2010.

## Federal retirement by year (subfunction 602)

`scripts/12_federal_retirement_va_health_age_shares.py`

| FY2025 | Under 26 | 26-64 | 65+ |
|---|---|---|---|
| Wharton | 1.0% | 9.0% | 90.0% |
| Actual ages | 0.2% | 30.9% | 68.8% |
| Change in federal spending per person | -$14 | +$248 | -$623 |

Wharton calls its split provisional and cites no table of payments by age. The row combines two systems, weighted here by OMB outlays (FY2025: civil service $110.1 billion, military $80.5 billion).

**Military.** Many people retire from the military in their 40s, and pay starts at once.

| Share going to people 65 and older | | Source |
|---|---|---|
| 1977 | 14% | Estimate from the March 1989 CPS: military pensioners aged 76 and older, divided by survival over 11 years. Only 44 respondents. |
| 1988-1994 | 34% | CPS, share of dollars |
| 1997-2003 | 44% | CPS, share of dollars |
| 2010 | 46.7% | DoD Statistical Report, pp. 25-26, share of pay |
| 2014 | 49.5% | DoD Statistical Report, pp. 26-27, share of pay |
| 2018 | 50.5% | DoD Statistical Report, pp. 24-25, share of pay |
| 2022 | 52.7% | DoD Statistical Report, share of retirees |

**Civil service.** OPM does not appear to publish annuitants by age.

| Share going to people 65 and older | | Source |
|---|---|---|
| 1979 | 57% | Social Security Bulletin 46(2), Table 1, share of annuitants |
| 1988-1994 | 69% | CPS, share of dollars |
| 1997-2003 | 69% | CPS, share of dollars |
| 2006-2009 | 65% | CPS, share of dollars |
| 2010-2013 | 67% | CPS, share of dollars |
| 2014-2017 | 70% | CPS, share of dollars |
| 2018-2021 | 74% | CPS, share of dollars |
| 2022-2025 | 81% | CPS, share of dollars |

CPS is the Census Bureau's Current Population Survey, which asks for each pension's source and amount. Respondents under-report total federal pensions, so only the age shares are used. The sample has 815 to 1,369 civil service pensions each year. Checks: for military pensions the CPS gives 45% for 2006-2009 and 48% for 2018-2021, against 46.7% and 50.5% from DoD. For civil service, the Social Security Bulletin counts 73% of employee annuitants as 65 or older in 1996, against 69% of dollars in the CPS for 1997-2003.

**State and local pensions** use the same CPS surveys and pooling. Total dollars are actual payments from the Census Bureau; only the age split comes from the CPS.

| CPS income years | Share of dollars to people 65 and older | Pensions reported in the sample, per year |
|---|---|---|
| 1988-1994 | 58% | 1,716-1,951 |
| 1997-2003 | 57% | 1,573-2,349 |
| 2006-2009 | 54% | 2,489-2,602 |
| 2010-2013 | 61% | 1,808-2,806 |
| 2014-2017 | 68% | 3,055-3,216 |
| 2018-2021 | 73% | 2,797-2,941 |
| 2022-2025 | 75% | 2,807-2,847 |

Under 26 is 0.25% in every year. Ages 26-64 is the rest. No source was found before 1988, so 1977-1990 use the 1988-1994 share.

Weakness: the CPS finds only about half of the dollars paid ($221 billion of $413 billion in 2024). The split is right only if under-reporting is similar at every age, which has not been tested for these pensions.

Dollars per person, under 26 / 26-64 / 65 and older:

| | Paid, $ billions | At 90/9/1 | With CPS ages |
|---|---|---|---|
| 1977 | 9.6 | $1 / $9 / $360 | $0 / $41 / $231 |
| 1990 | 38.4 | $4 / $28 / $1,105 | $1 / $131 / $707 |
| 2000 | 95.7 | $9 / $60 / $2,455 | $2 / $286 / $1,552 |
| 2010 | 204.8 | $19 / $115 / $4,553 | $5 / $528 / $2,964 |
| 2024 | 412.9 | $38 / $221 / $5,917 | $9 / $603 / $4,946 |

## Housing assistance by year (subfunction 604)

`scripts/13_housing_age_shares.py`

Each home's benefit is split evenly among everyone who lives there, children included, as for SNAP. Wharton gives the whole benefit to the age of the householder.

Source: CPS, which has asked since 1980 whether a home is public housing or has its rent reduced by a government payment. Every home counts equally.

| CPS surveys | Under 26 | 26-64 | 65 and older |
|---|---|---|---|
| 1980-1983 | 38.9% | 30.2% | 30.9% |
| 1984-1987 | 37.6% | 30.9% | 31.5% |
| 1989, 1992, 1995 | 36.8% | 33.1% | 30.0% |
| 1998, 2001, 2004 | 35.5% | 38.8% | 25.7% |
| 2007, 2010 | 31.8% | 42.7% | 25.5% |
| 2011-2014 | 31.0% | 44.4% | 24.6% |
| 2015-2018 | 26.9% | 46.1% | 27.0% |
| 2019-2022 | 23.5% | 46.2% | 30.4% |
| 2023-2026 | 22.8% | 43.8% | 33.4% |
| Wharton, by householder | 7.5% | 60.0% | 32.5% |

1977-1981 use the first row.

Dollars per person, under 26 / 26-64 / 65 and older:

| | Outlays, $ billions | Wharton's shares | This project |
|---|---|---|---|
| 1977 | 3.0 | $2 / $18 / $40 | $12 / $9 / $38 |
| 1990 | 15.9 | $13 / $77 / $165 | $62 / $42 / $155 |
| 2000 | 28.9 | $21 / $121 / $268 | $100 / $77 / $216 |
| 2010 | 58.7 | $40 / $220 / $471 | $169 / $159 / $365 |
| 2025 | 78.0 | $54 / $278 / $392 | $164 / $203 / $403 |

**Weakness 1: every home counts equally.** Larger families probably get larger subsidies, so the share for people under 26 is probably too low. The CPS file carries two Census estimates of each home's subsidy, saved in the `census_value` column. An older one (FHOUSSUB, not capped) gives people under 26 about 4 to 6 points more, 1992-2014. A newer one (SPM_CAPHOUSESUB) gives them 33.4% instead of 22.8% for 2023-2026, but it is capped at a poverty-measure housing need, and the cap applies to most of these homes (57% in a Census test, Working Paper 2016-01, p. 11). Neither covers every year, and they are not comparable with each other, so neither is used. Using the newer one would move 2025 by about +$76 / -$20 / -$75 per person.

**Weakness 2: homes are self-reported.** Census could match 65% of the households reporting this aid to HUD records (2,260 of 3,506; Working Paper 2016-01). Some of the rest get state, local or other federal aid; others may be misreporting.

**Check.** HUD's own count of householders aged 65 and older was 32.5% in 2021, the figure Wharton uses. The CPS gives 29.2% in the 2021 survey and 32.5% in the 2022 survey.

## ACA credits, college aid, veterans' education and WIC

`scripts/14_aca_college_veterans_education_wic_age_shares.py`

| Share of FY2025 dollars | Under 26 | 26-64 | 65 and older | Wharton (under 26 / 26-64 / 65+) |
|---|---|---|---|---|
| ACA premium credits | 11.8% | 85.0% | 3.2% | 24.2% / 75.8% / 0% |
| College aid (502) | 71.5% | 28.2% | 0.3% | 69.0% / 30.7% / 0.3% |
| Veterans' education (702) | 39.2% | 58.7% | 2.0% | 17.0% / 83.0% / 0% |
| WIC and CSFP | 81.5% | 14.6% | 3.9% | 77.6% / 22.4% / 0% |

**ACA premium credits, 2014-2025.** Enrollees by age for every year (HHS and CMS), multiplied by the federal premium-by-age curve (45 CFR 147.102). Under that curve a 64-year-old's premium is three times a 21-year-old's, and a child's is 0.765 of it (0.635 before 2018). Wharton counts people: under 26 is 21.5% of 2025 enrollees by exact age, but 11.8% of dollars.

- Check 1: across 1,050 counties in CMS's 2025 county file, compared within states, a 1% higher predicted cost goes with a 1.3% higher average credit. Credits rise with age at least as fast as the curve.
- Check 2: taking an equal payment by each enrollee ($58 to $116 a month) off the premium first lowers the under-26 share to 10-11%.
- Limits: ages are for everyone who picked a plan, not only those with credits. A few states use their own curve; New York and Vermont do not allow age rating. The OMB line also includes cost-sharing payments.
- 2014 percentages are rounded to whole numbers in the source. One state (Idaho) did not report all ages in 2018.

**College aid, 1977-2025.** Pell Grant recipients by single year of age (End-of-Year Reports for award years ending 1981, 1987, 1991-1997, 2000 and 2009-2013), then federal grant dollars by age (Federal Student Aid, 2016-2024). An award year is matched to the fiscal year in which it ends.

| Award year ending | 1981 | 1987 | 1991 | 2000 | 2011 | 2016 | 2024 |
|---|---|---|---|---|---|---|---|
| Under 26 | 81.0% | 67.4% | 64.3% | 67.4% | 60.1% | 68.7% | 71.5% |

- The 1980-81 and 1986-87 tables were read from the Education Department's PDF reports, because ed.gov refuses scripted downloads. In both, the ages add up to the published total.
- Federal Student Aid groups ages 25-34. Age 25 is taken as 17.5% of that group, from the 2012-13 Pell table.
- Through 2013 the figures count recipients, not dollars. In 2016, dollars gave about 3 points more to people under 26 than recipients did.
- Grant ages are applied to 502 without student loans, which are left out (see below).

**Veterans' education, 1977-2025.** CPS, people whose only VA payment is education assistance. The sample is small, so years are pooled.

| | Under 26 | Sample |
|---|---|---|
| 1976, veterans in college (CBO 1978, Table 14, p. 23) | 34% | |
| 1988-1994 | 37.1% | 211 |
| 1997-2009 | 24.5% | 215 |
| 2010-2017 | 27.4% | 473 |
| 2018-2025 | 39.2% | 256 |

CBO's age groups are 17-22 (4%), 23-26 (40%) and 27 and older (56%); three quarters of the middle group is counted as under 26. Wharton counts only children of veterans as under 26 and puts every veteran in 26-64.

**WIC and CSFP, 1977-2025.** Infants and children are under 26. Women are split with USDA's age table (WIC Participant and Program Characteristics 2022, Tables A.1 and A.2, 1992-2022). USDA reports ages 18-34 as one group; the CPS gives the part under 26 (55% in 2001, 29% in 2025). CSFP food boxes for older people, open from age 60, are assigned to 65 and older at 0.4 of a WIC participant's cost.

## Student loans are left out

`scripts/03_federal.py` writes `data/processed/higher_education_student_loans.csv`

Student loans are removed from higher education (502) in every year, 1977-2025. Grants, work-study, administration and the rest of 502 stay in. The amount left out is shown for each year in the last column of `federal_per_person_by_age.csv`.

**What the budget counts.** The money lent is not counted as spending. Since 1992 the budget has recorded the expected lifetime gain or loss on each year's new loans, plus revisions to the expected gain or loss on old loans. Before 1992 it recorded cash in and out.

**Why they are left out.** The recorded amounts are mostly revised forecasts and one-time entries, not yearly spending decisions, and they swing between large gains and losses.

| Years | Student loans, average per year, $ billions |
|---|---|
| 1977-1991 | 2.9 |
| 1992-2008 | 5.6 |
| 2009-2014 | -32.6 |
| 2015-2019 | 11.8 |
| 2020-2025 | 95.2 |

- 2022 includes $379 billion for a cancellation plan that the Supreme Court blocked. $333 billion was reversed in 2023 (CBO, Monthly Budget Review, September 2023).
- 2025 includes -$131 billion for changes in the 2025 reconciliation act (CBO, Monthly Budget Review, November 2025).

**What this misses.** Some of the cost was real help to borrowers. GAO put the pandemic payment pause at about $102 billion through April 2022 (GAO-22-105365, p. 14). Most of it went to people aged 26-64, who owed most of the debt. Leaving loans out therefore understates spending on ages 26-64 in 2020-2024. For people under 26 the difference is about $120 per person or less in every year since 2017, if old loans are divided by who owed them (Federal Student Aid, Portfolio by Age).

**How the accounts were chosen.** OMB's Public Budget Database lists outlays by account. The list of loan account codes is in `scripts/03_federal.py`: Direct Loans, guaranteed (FFEL) loans, Sallie Mae guarantees, Health Education Assistance Loans, and repayments of Perkins and similar campus loans. Loans to colleges for buildings are not student loans and stay in. Money the government put into campus loan funds is inside the Student Financial Assistance account and cannot be separated, so it also stays in. Loans plus everything else match Table 3.2 within $0.5 million in every year.

**This departs from Wharton**, which includes all of 502. Version O below keeps loans in; version P leaves them out.

## Veterans' health care by year (subfunction 703)

| FY2025 | Under 26 | 26-64 | 65+ |
|---|---|---|---|
| Wharton (share of enrollees) | 6.0% | 44.9% | 49.1% |
| Share of dollars | 4.9% | 36.1% | 59.0% |
| Change in federal spending per person | -$16 | -$78 | +$228 |

Wharton notes that its enrollee shares likely understate retirees because older enrollees use more care. VHA Directive 1140.11 confirms it: in FY2019 people 65 and older were 48% of enrollees and 59% of VA expenditures.

| Share going to people 65 and older | | Source |
|---|---|---|
| 1977, 1978 | 21.3% | Fisher, Health Care Financing Review 1(4), 1980, Table C |
| 2000 | 43.6% | $8.5 billion (American Journal of Managed Care, December 2004) over $19.5 billion of OMB outlays |
| 2019 | 59% | VHA Directive 1140.11 |

The 2000 share divides a study's cost estimate by OMB outlays, so it is approximate. Under 26 uses Wharton's split of the under-65 share, which assumes spending is even across ages 18-44 and is probably too high.

## Sources

| Data | Source | Years |
|---|---|---|
| Federal outlays by subfunction | OMB Historical Table 3.2, FY2027 Budget | 1977-2025 |
| Student loan outlays by account | OMB Public Budget Database, outlays, FY2027 Budget | 1977-2025 |
| Federal payments by program, split into direct and grants | OMB Table 11.3 | 1977-2025 |
| Federal grants by program | OMB Table 12.3 | 1977-2025 |
| State and local spending | Census Govt_Finances database | 1977-2008 |
| | Census Table 1, State and Local Government Finances | 2009-2021 |
| | Census public-use files, July 2026 revision | 2022-2024 |
| State and local pension payments, 2023 on | Census Annual Survey of Public Pensions | 2023-2025 |
| Social Security and SSI benefits by age | SSA Annual Statistical Supplement, 2003-2025 editions | 1975-2024 (December) |
| Medicare and Medicaid spending by age | HCFA, CMS, MedPAC, MACPAC (see above) | 1977-2024 |
| SNAP recipients and benefits by age | USDA Characteristics reports and household records; HHS Welfare Indicators | 1980-2024 |
| TANF/AFDC recipients | HHS Welfare Indicators, Table 7 | 1975-2024 |
| Veterans' benefits by age | VA Annual Benefits Reports and county files; SSA Supplement Table 9.F1 | 1977-2025 |
| ACA enrollees by age | HHS (ASPE) enrollment reports; CMS open enrollment public use files | 2014-2025 |
| College aid by age | Pell Grant End-of-Year Reports; Federal Student Aid disbursements by age | 1980-81 to 2023-24 |
| Veterans' education by age | CBO (October 1978); CPS Annual Social and Economic Supplement | 1976-2025 |
| WIC and CSFP participants | USDA Food and Nutrition Service; CPS | 1977-2025 |
| Housing aid by age | CPS Annual Social and Economic Supplement | 1980-2026 surveys |
| Federal, state and local retirement by age | DoD Statistical Reports; CPS Annual Social and Economic Supplement; Social Security Bulletin | 1977-2025 |
| Veterans' health spending by age | Health Care Financing Review; AJMC; VHA Directive 1140.11 | 1977-2019 |
| Population by single year of age | Census intercensal and Vintage 2025 estimates | 1977-2025 |

## Subtracting intergovernmental grants

Census reports federal grants received by broad category only: "Education" combines K-12 and higher education. OMB Table 12.3 lists grants by program for every year, so it is used here. Census categories serve as a cross-check.

Net state and local K-12 is Census direct K-12 spending, less Education Department grants (excluding rehabilitation, higher education, student aid and research), less child nutrition grants. Child nutrition is subtracted in full although some of it goes to non-school sites, so net K-12 is slightly understated.

## Public colleges

Census counts public universities as part of state and local government and reports their spending gross. That includes athletics: code 16 covers "athletic facilities, contests, or events", dormitories, cafeterias and bookstores, and code A16 covers the matching receipts. Donations (code U50) are one line for all of government and cannot be tied to colleges.

Subtracting charges therefore does not isolate the public subsidy, because spending funded by donations, endowments and research grants remains. The State Higher Education Executive Officers Association (SHEEO) reports state and local support directly for FY1980-2025.

| FY2024 | Billions |
|---|---|
| Census college spending, gross | $398.1 |
| Census, net of tuition and other charges | $262.0 |
| SHEEO state and local support, excluding federal stimulus | $140.0 |
| NCES state and local appropriations and grants to public institutions, 2023-24 | $136.9 |

Census measures what public colleges spend, whoever pays. SHEEO measures what state and local governments provide. NCES Digest 2025 Table 333.10, built from the colleges' own finance reports, is an independent check and lands near SHEEO. The roughly $122 billion gap is spending paid for by other money. In the same NCES table, public institutions received about $72 billion in federal grants and appropriations, $19 billion in local and private grants, $13 billion in gifts and $38 billion in investment income. These explain the gap but do not reconcile it line by line. The federal part would be counted twice if Census figures were added to measure 1.

### How the NCES figure is built

Table 333.10, public institutions, 2023-24. Column numbers count the year as column 1. The row is saved in `data/raw/higher_ed/nces_d25_table_333_10_2023_24.csv`.

| Column | Billions |
|---|---|
| 5. State operating grants and contracts | $13.475 |
| 12. State appropriations | $96.617 |
| 13. Local appropriations | $17.797 |
| 15. State nonoperating grants | $8.438 |
| 16. Local nonoperating grants | $0.633 |
| **State and local** | **$136.960** |
| 4 + 11 + 14. Federal ($45.456 + $2.475 + $24.070) | $72.000 |

Column 6 ($19.3 billion) mixes local government with private money, so it is left out. Column 20, capital appropriations ($9.8 billion, not split by level of government), is left out because SHEEO excludes capital spending.

### Where SHEEO's numbers come from

SHEEO does not use NCES data as its source. State higher education agencies fill in SHEEO's own annual survey, largely from state appropriations. SHEEO cross-checks against Census, NCES and other sources. FY1980-2000 comes from Kent Halstead's "State Profiles" study, which SHEEO took over in 2001. The Census Bureau's college figures, by contrast, do come partly from the NCES survey (IPEDS).

| SHEEO FY2024, excluding federal stimulus | Billions |
|---|---|
| Public college operations | $110.6 |
| Public student aid | $12.2 |
| Research, agriculture, hospitals, medical schools | $13.5 |
| Private colleges and their students | $3.1 |
| Other (medical student aid, out-of-state aid, noncredit) | $0.5 |
| **Total** | **$140.0** |

Three parts of the total overlap with other Census functions: hospitals (Census code 36), agricultural extension (code 59), and student and private college aid (code 19).

Christopher Clarke's decision (2026-12-30): assign SHEEO's total to age groups without the research, agriculture, hospital and medical line ($126.5 billion in FY2024), and drop Census code 19.

- Wharton leaves the matching federal rows in "all ages": education research (503), health research (552), general science and agriculture. Only student-facing higher education (502) goes to age groups.
- The line is reported for every year since 1980, but its components only since 2001, so medical schools ($6.0 billion) cannot be kept separately for the full series.

Effect on people under 26, using Wharton's 502 age shares: $883 per person with the line and $798 without it in FY2024, a difference of $85. In 1980 the figures are $137 and $114. There is no data for 1977-1979.

## State and local spending by age (measure 3)

Script: `15_state_local_per_person_by_age.py`. Per person, nominal dollars, federal grants counted once. Per-person amounts by program are in `state_local_by_program_and_age.csv`; totals are in `federal_state_local_per_person_by_age.csv`.

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under-26 ratio | Ratio, federal only |
|---|---|---|---|---|---|
| 1977 | $1,131 | $875 | $4,385 | 3.9 | 12.7 |
| 1980 | $1,483 | $1,119 | $5,982 | 4.0 | 12.6 |
| 1990 | $3,120 | $1,615 | $12,133 | 3.9 | 15.0 |
| 2000 | $5,375 | $2,614 | $19,380 | 3.6 | 12.2 |
| 2010 | $8,661 | $5,683 | $30,756 | 3.5 | 8.4 |
| 2019 | $10,680 | $6,384 | $36,118 | 3.4 | 9.4 |
| 2021 | $12,121 | $9,467 | $38,174 | 3.1 | 7.2 |
| 2024 | $14,719 | $8,554 | $44,743 | 3.0 | 7.7 |

| Program, 2024 | Billions | Under 26 | 26 to 64 | 65 and older |
|---|---|---|---|---|
| K-12 | $849.1 | $7,763 | $0 | $0 |
| College | $126.5 | $861 | $190 | $6 |
| Medicaid | $338.5 | $867 | $1,016 | $1,166 |
| CHIP | $8.7 | $76 | $3 | $0 |
| Pensions | $412.9 | $9 | $603 | $4,946 |
| Cash welfare | $20.6 | $133 | $36 | $0 |

| Program | Amount | Ages |
|---|---|---|
| K-12 | Census school spending less federal grants | All under 26, as Wharton does for federal K-12 |
| College | SHEEO support without the research, agriculture, hospital and medical line | Students by age, NCES Digest Table 303.40 (2013 and 2022 editions). A part-time student counts as one third. Age 25 is one fifth of ages 25-29. Students 65 and older are held at 0.3% |
| Medicaid | State and local share, CMS National Health Expenditures | Same yearly ages as federal Medicaid |
| CHIP | Same CMS file | 95% / 5% / 0%, Wharton's split |
| Pensions | Benefits and withdrawals, Census | CPS, same method as federal retirement |
| Cash welfare | State money in AFDC (HHS ASPE, *AFDC: The Baseline*, Table 4.3) and TANF (CRS R44188, Table B-1; HHS ACF financial data) | Same yearly ages as federal TANF |

**Why CMS for Medicaid.** Census puts Medicaid payments to public hospitals under hospitals, not public welfare. Subtracting federal Medicaid grants from Census public welfare would take out too much. CMS reports the state share directly. Its federal share is within about 10% of OMB's Medicaid grants in every year ($9,896 million against $9,876 million in 1977). The gaps come from calendar against fiscal years and are largest when federal matching rates changed, as in 2011.

**What is not assigned.** Police, prisons, roads, parks, public health, public hospitals, other welfare and general government benefit all ages and stay out of the age groups, as in Wharton. The six programs cover 41% to 46% of state and local spending from own funds in the years checked (1977, 1990, 2000, 2010, 2019), so these are not total spending per person. State child welfare and state supplements to SSI do have a clear age group but no yearly source yet. State unemployment benefits are already in the federal budget.

Limits:

- **1977-1979 college support is an estimate**: Census college spending less charges times 0.685, the average ratio of the two series in 1980-1984.
- **2015-2020 state cash welfare is a straight line** between 2014 ($15.3 billion) and 2021 ($15.2 billion).
- **Pension overlap.** Census counts local governments' payments into state-run pension systems as spending on schools and other functions, then counts the benefits when they are paid. Those payments were $4.2 billion in 1977 and $28.6 billion in 2008 for all functions together. Wharton's federal table has the same overlap for agencies' payments and leaves the offset (undistributed offsetting receipts, -$150.2 billion in FY2025) in all ages.
- **Medicaid expansion.** Washington pays 90% for expansion adults, so the true state share leans less to ages 26-64 than shown and the federal share leans more. The two errors cancel in the combined figure.
- **Preschool overlap.** State TANF money includes preschool ($3.4 billion in FY2024), some of which may also be in K-12 spending.
- Medicaid and CHIP are calendar years. The rest are fiscal years.

## Known problems

- **Housing assistance in 1985.** OMB shows $25.3 billion, against $11.3 billion in 1984 and $12.4 billion in 1986. This looks like a one-time accounting entry, but the cause has not been confirmed. Unresolved.
- **SSA data were read in a browser.** The tables in `data/raw/ssa/` come from SSA's web pages, because ssa.gov refuses scripted downloads from the environment used to build this repo. Each row carries its page address.
- **State and local level break at 2022.** The July 2026 revision raised 2022 K-12 from $832.7 to $859.0 billion, close to the school finance survey ($856.1 billion). Earlier years have no such revision.
- **Census cautions** that public-use item-code totals (2022-2024) are inputs to its published tables and are not reviewed as a time series.
- **Fiscal years differ.** The federal year ends in September. Most state and school years end in June.
- **1977-1979 population** includes armed forces overseas.
- **FY2025 state and local data** had not been released as of December 29, 2026.

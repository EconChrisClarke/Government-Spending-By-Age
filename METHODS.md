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

### Retirement accounts: undecided

FY2025 draft, `data/processed/method2_fy2025_draft.csv`:

| Retirement tax breaks ($384.3 billion) go to | Under 26 | 26-64 | 65+ | 65+ to under 26 |
|---|---|---|---|---|
| Current account holders | $6,615 | $9,967 | $45,847 | 6.9 |
| Working age only | $6,520 | $10,849 | $43,708 | 6.7 |
| Seniors only | $6,520 | $8,566 | $49,655 | 7.6 |

Account-holder shares come from the Federal Reserve Distributional Financial Accounts, by age of household head, applying Wharton's rule for bands that cross 26 or 65. IRAs use the defined contribution shares because the Fed does not separate them.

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

C and D use Wharton's own FY2025 age shares.

## Sources

| Data | Source | Years |
|---|---|---|
| Federal outlays by subfunction | OMB Historical Table 3.2, FY2027 Budget | 1977-2025 |
| Federal payments by program, split into direct and grants | OMB Table 11.3 | 1977-2025 |
| Federal grants by program | OMB Table 12.3 | 1977-2025 |
| State and local spending | Census Govt_Finances database | 1977-2008 |
| | Census Table 1, State and Local Government Finances | 2009-2021 |
| | Census public-use files, July 2026 revision | 2022-2024 |
| State and local pension payments, 2023 on | Census Annual Survey of Public Pensions | 2023-2025 |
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

Proposed: use SHEEO for higher education. It has no data for 1977-1979.

## Known problems

- **Student loans.** Higher education outlays were $518.1 billion in 2022, -$152.6 billion in 2023, $161.0 billion in 2024 and -$35.0 billion in 2025. Unresolved.
- **SSA data.** ssa.gov refuses scripted downloads from the environment used to build this repo. Social Security and SSI age shares by year still need a replicable source.
- **State and local level break at 2022.** The July 2026 revision raised 2022 K-12 from $832.7 to $859.0 billion, close to the school finance survey ($856.1 billion). Earlier years have no such revision.
- **Census cautions** that public-use item-code totals (2022-2024) are inputs to its published tables and are not reviewed as a time series.
- **Fiscal years differ.** The federal year ends in September. Most state and school years end in June.
- **1977-1979 population** includes armed forces overseas.
- **FY2025 state and local data** had not been released as of December 29, 2026.

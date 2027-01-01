# Government Spending By Age

How much does government spend per person on the young, working-age adults and retirees, counting federal, state and local budgets and tax expenditures, every year since 1977?

This project extends the Penn Wharton Budget Model brief [How Federal Spending is Distributed by Age](https://budgetmodel.wharton.upenn.edu/p/2026-04-01-how-federal-spending-is-distributed-by-age-group-in-fy2025/) (April 1, 2026) and keeps its method and age groups: under 26, 26 to 64, and 65 and older.

**Status: all three measures are built. Checks and charts are still to come.**

| Part | Status |
|---|---|
| Replicate Wharton Table 1 | Done, matches exactly |
| Rerun Wharton's age shares on actual FY2025 outlays | Done |
| Population by age group, 1977-2025 | Done |
| Federal outlays and grants by program, 1977-2025 | Done |
| State and local spending by function, 1977-2024 | Done |
| Age shares for each federal program, 1977-2025 | Done |
| Federal spending per person by age, 1977-2025, without student loans | Done |
| Federal, state and local spending per person by age, 1977-2024 | Done |
| Federal spending plus tax expenditures per person by age, 1977-2025 | Done |

## Rules

1. Every number stays in its own year. Nothing is rescaled from one year to another.
2. A dollar is counted once. Federal grants stay in the federal total and are subtracted from state and local spending.
3. Amounts are in nominal dollars.

[METHODS.md](METHODS.md) covers sources, definitions and known problems. [DECISIONS.md](DECISIONS.md) logs each judgment call and who made it.

## Run it

```
pip install -r requirements.txt
sh scripts/download_wharton.sh
python3 scripts/01_population.py
python3 scripts/02_state_local.py
python3 scripts/03_federal.py
python3 scripts/08_ssa_age_shares.py
python3 scripts/09_health_age_shares.py
python3 scripts/10_snap_tanf_age_shares.py
python3 scripts/11_veterans_income_age_shares.py
python3 scripts/12_federal_retirement_va_health_age_shares.py
python3 scripts/13_housing_age_shares.py
python3 scripts/14_aca_college_veterans_education_wic_age_shares.py
python3 scripts/00_replicate_wharton.py
python3 scripts/04_state_local_k12.py
python3 scripts/05_higher_ed.py
python3 scripts/06_tax_expenditures_fy2025.py
python3 scripts/07_federal_per_person_by_age.py
python3 scripts/15_state_local_per_person_by_age.py
python3 scripts/16_tax_expenditures_by_age.py
```

# Government Spending By Age

How much does government spend per person on people under 26, people 26 to 64, and people 65 and older, every year since 1977? By Christopher Clarke.

This extends the Penn Wharton Budget Model's [How Federal Spending is Distributed by Age](https://budgetmodel.wharton.upenn.edu/p/2026-04-01-how-federal-spending-is-distributed-by-age-group-in-fy2025/) (April 1, 2026), using its method and age groups.

**Live pages** (GitHub Pages, `https://econchrisclarke.github.io/Government-Spending-By-Age/`):

| # | Chart | Live page | Files |
|---|---|---|---|
| 1 | Federal spending per senior is 8 times that per young person, down from 16 in 1987 | [senior-vs-young-spending-ratio.html](https://econchrisclarke.github.io/Government-Spending-By-Age/senior-vs-young-spending-ratio.html) | [config](charts/senior-vs-young-spending-ratio.json) |
| 2 | Government spends $53,000 a year per senior and $17,000 per person under 26 | [government-spending-per-senior-and-young-person.html](https://econchrisclarke.github.io/Government-Spending-By-Age/government-spending-per-senior-and-young-person.html) | [config](charts/government-spending-per-senior-and-young-person.json) |
| 3 | Schools drove nearly half the growth in spending on young people since 1977 | [spending-on-young-people-by-program.html](https://econchrisclarke.github.io/Government-Spending-By-Age/spending-on-young-people-by-program.html) | [config](charts/spending-on-young-people-by-program.json) |
| 4 | Social Security and Medicare drove over half the growth in spending on seniors | [spending-on-seniors-by-program.html](https://econchrisclarke.github.io/Government-Spending-By-Age/spending-on-seniors-by-program.html) | [config](charts/spending-on-seniors-by-program.json) |
| 5 | Middle-aged wealth is about where it was in 1989. Seniors' has more than doubled | [median-wealth-middle-age-vs-seniors.html](https://econchrisclarke.github.io/Government-Spending-By-Age/median-wealth-middle-age-vs-seniors.html) | [config](charts/median-wealth-middle-age-vs-seniors.json) |
| 6 | Seniors' incomes are up 66% to 95% since 1989. Middle-aged incomes are up 6% to 12% | [median-income-middle-age-vs-seniors.html](https://econchrisclarke.github.io/Government-Spending-By-Age/median-income-middle-age-vs-seniors.html) | [config](charts/median-income-middle-age-vs-seniors.json) |

## Results

Dollars per person, not adjusted for inflation except in the last table. Every year is in [`results/per_person.csv`](results/per_person.csv). Every program's amount and age shares are in [`results/by_program.csv`](results/by_program.csv).

**Federal spending**

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $317 | $766 | $4,021 | 12.7 |
| 1990 | $736 | $1,289 | $11,041 | 15.0 |
| 2000 | $1,405 | $1,974 | $17,103 | 12.2 |
| 2010 | $3,198 | $4,638 | $27,034 | 8.4 |
| 2024 | $5,012 | $6,705 | $38,625 | 7.7 |
| 2025 | $4,963 | $7,337 | $41,560 | 8.4 |

**Federal spending plus tax breaks**

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $367 | $850 | $4,685 | 12.8 |
| 1990 | $952 | $1,513 | $13,721 | 14.4 |
| 2000 | $2,089 | $2,358 | $20,632 | 9.9 |
| 2010 | $4,553 | $5,236 | $30,629 | 6.7 |
| 2024 | $7,450 | $7,948 | $46,542 | 6.2 |
| 2025 | $7,439 | $8,633 | $49,267 | 6.6 |

**Federal, state and local spending** (through 2024)

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $1,131 | $876 | $4,385 | 3.9 |
| 1990 | $3,119 | $1,616 | $12,133 | 3.9 |
| 2000 | $5,372 | $2,616 | $19,380 | 3.6 |
| 2010 | $8,662 | $5,682 | $30,755 | 3.5 |
| 2024 | $14,723 | $8,551 | $44,743 | 3.0 |

**All three together, in 2024 dollars** (through 2024, adjusted with the PCE price index)

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $4,843 | $3,933 | $20,690 | 4.3 |
| 1990 | $6,899 | $3,809 | $30,645 | 4.4 |
| 2000 | $10,146 | $5,027 | $38,376 | 3.8 |
| 2010 | $13,685 | $8,580 | $46,929 | 3.4 |
| 2024 | $17,161 | $9,794 | $52,660 | 3.1 |

Only programs with a clear age group are counted. Defense, roads, police and similar spending benefit all ages and are left out, as in Wharton.

## Run it

```
pip install openpyxl
python3 build.py
```

It takes a few seconds, rebuilds both results files, and stops with an error if Wharton's published table can't be reproduced.

| File | What it holds |
|---|---|
| [`build.py`](build.py) | The whole calculation |
| [`METHODS.md`](METHODS.md) | Each choice, its source and its limits |
| [`data/spending.csv`](data/spending.csv) | Dollars for each program and year, with its source and age rule |
| [`data/tax_expenditures.csv`](data/tax_expenditures.csv) | Dollars for each tax break and year, with its report, page and age rule |
| [`data/ages.csv`](data/ages.csv) | Ages of the people who get the money, from published tables |
| [`data/survey.csv`](data/survey.csv) | The same, from public survey records. `survey.py` rebuilds it |
| [`data/population.csv`](data/population.csv) | People by age, July 1 |
| [`data/pce.csv`](data/pce.csv) | PCE price index, yearly average |
| [`originals/`](originals) | The official OMB, Census, CMS and SHEEO files, as downloaded |
| [`extract.py`](extract.py) | Reads `originals/` and rebuilds every number in `data/` that comes from them |
| [`charts/make.py`](charts/make.py) | Writes the numbers and settings for each chart from `results/`, including which programs go in each group |

To rebuild the data tables from the official files first:

```
pip install openpyxl xlrd pypdf
python3 extract.py
python3 build.py
```

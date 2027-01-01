# Government Spending By Age

How much does government spend per person on people under 26, people 26 to 64, and people 65 and older, every year since 1977? By Christopher Clarke.

This extends the Penn Wharton Budget Model's [How Federal Spending is Distributed by Age](https://budgetmodel.wharton.upenn.edu/p/2026-04-01-how-federal-spending-is-distributed-by-age-group-in-fy2025/) (April 1, 2026), using its method and age groups.

## Results

Dollars per person, not adjusted for inflation. Every year is in [`results/per_person.csv`](results/per_person.csv). Every program's amount and age shares are in [`results/by_program.csv`](results/by_program.csv).

**Federal spending**

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $317 | $766 | $4,021 | 12.7 |
| 1990 | $736 | $1,288 | $11,041 | 15.0 |
| 2000 | $1,405 | $1,973 | $17,103 | 12.2 |
| 2010 | $3,198 | $4,638 | $27,034 | 8.4 |
| 2024 | $5,011 | $6,706 | $38,625 | 7.7 |
| 2025 | $4,961 | $7,338 | $41,560 | 8.4 |

**Federal spending plus tax breaks**

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $368 | $850 | $4,685 | 12.8 |
| 1990 | $952 | $1,513 | $13,721 | 14.4 |
| 2000 | $2,090 | $2,358 | $20,632 | 9.9 |
| 2010 | $4,554 | $5,236 | $30,629 | 6.7 |
| 2024 | $7,449 | $7,949 | $46,542 | 6.2 |
| 2025 | $7,438 | $8,634 | $49,267 | 6.6 |

**Federal, state and local spending** (through 2024)

| Year | Under 26 | 26 to 64 | 65 and older | 65+ to under 26 |
|---|---|---|---|---|
| 1977 | $1,131 | $876 | $4,385 | 3.9 |
| 1990 | $3,119 | $1,616 | $12,133 | 3.9 |
| 2000 | $5,373 | $2,616 | $19,380 | 3.6 |
| 2010 | $8,662 | $5,682 | $30,755 | 3.5 |
| 2024 | $14,722 | $8,552 | $44,743 | 3.0 |

Only programs with a clear age group are counted. Defense, roads, police and similar spending benefit all ages and are left out, as in Wharton.

## Run it

```
pip install -r requirements.txt
python3 build.py
```

It takes about 10 seconds, rebuilds both results files, and stops with an error if Wharton's published table or its age shares no longer match.

| File | What it does |
|---|---|
| `build.py` | Everything: reads `data/`, computes age shares, writes `results/` |
| `survey.py` | Optional. Rebuilds `data/cps.csv` and `data/snap_records.csv` from public survey records |
| `data/` | Official downloads, and tables copied from published reports with the source on each row |
| [`METHODS.md`](METHODS.md) | Each choice, its source and its limits |

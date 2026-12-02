# Petroleum Production Data Analyzer

A Python tool (standard library only) for storing, validating and analysing daily oil production records from multiple wells.

**Status:** Completed learning project (v1.1). Educational only; not for operational decisions.

## Features

- Register multiple wells, with duplicate prevention (case-insensitive).
- Validate production values: numbers only, no negatives, NaN or infinity. Zero and decimals are accepted.
- Retrieve a well's records and count them.
- Total, average, maximum and minimum production for each well.
- Overall total and overall average across all wells.
- Highest and lowest producing well.
- Individual well summaries.
- Save and load records as JSON, with safe saving and damaged-file protection.
- Export records to CSV.

## How the data is stored

Each well name maps to a list of daily production values in barrels. The first value is "Day 1". There are no calendar dates yet, and a missing day cannot be told apart from a zero.

## Quick start

```python
from production_analyzer import (
    register_well, load_production_data,
    generate_production_summary, find_highest_producing_well,
)

wells = load_production_data("production_data.json")
register_well(wells, "Warri-6", [420, 430, 440])   # True
register_well(wells, "taura-1", [100])             # False: duplicate name

print(generate_production_summary("Taura-1", wells["Taura-1"]))
print(find_highest_producing_well(wells))
```

Output:

```
Production Summary: Taura-1
Total Production: 4000 barrels
Average Production: 800.00 barrels/day
Maximum Production: 900 (Day 3)
Minimum Production: 700 (Day 5)
Taura-1
```

## Definitions

- **Well average:** total production divided by the number of records.
- **Overall average:** the mean of every record from every well. It is not the field's daily rate.
- **Highest/lowest producing well:** by average daily production. Use `by="total"` or `by="peak"` for cumulative production or best single day.

## Safe storage

- Data is checked before saving and written through a temporary file, so a crash cannot leave a half-written file.
- A missing file loads as an empty database.
- A damaged or invalid file is never silently replaced: a copy is saved as `<file>.corrupt`, the original is left untouched, and `CorruptedDataError` is raised.

## Sample dataset (`production_data.json`)

| Well | Records | Total (bbl) |
|---|---|---|
| Taura-1 | 5 | 4,000 |
| Kano-2 | 5 | 3,500 |
| Kaduna-3 | 3 | 1,650 |
| Abuja-4 | 3 | 1,100 |
| Lagos-5 | 3 | 1,426.5 |

Total: 5 wells, 19 records, 11,676.5 barrels. Mean per record: 614.55.

## Run the tests

```bash
python -m unittest discover -v
```

44 tests, all passing (run on Google Colab, 2 December 2026).

## Known limitations

- No dates: records are positions in a list.
- Zero production and missing data are not distinguished.
- The project is a set of functions with no menu or command-line interface yet.
- Statistics on an empty list return 0.
- Well names starting with `=`, `+`, `-` or `@` are not sanitised, and spreadsheets may treat them as formulas when opening the CSV.
- Educational software: not validated for operational use.

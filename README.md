
# Petroleum Production Data Analyzer

## Project Overview

The Petroleum Production Data Analyzer is a Python-based application designed to manage, validate, store, and analyze daily oil production records from multiple wells.

It provides automated production calculations, well performance summaries, database persistence, and CSV data export.

## Features

- Register multiple oil wells.
- Validate production measurements.
- Prevent duplicate well registration.
- Retrieve well production records.
- Calculate total and average production.
- Identify maximum and minimum production.
- Compare production across wells.
- Generate individual well reports.
- Generate overall production statistics.
- Save and load production records using JSON.
- Export production records to CSV.
- Handle missing and corrupted JSON files.
- Support zero and decimal production values.

## Technologies

- Python 3
- JSON
- CSV
- unittest

## Sample Dataset

| Well | Daily Production (barrels) |
|---|---|
| Taura-1 | 800, 850, 900, 750, 700 |
| Kano-2 | 600, 650, 700, 750, 800 |

## Automated Testing

Total Tests: 33

Passed: 33

Failed: 0

Errors: 0

Run the tests using:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v

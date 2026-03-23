# Automation Project: Market Report + Excel Comps Updater

A lightweight Python project that:
- generates a daily stock price CSV report
- updates a formatted Excel comps sheet using Yahoo Finance data

## Quick Start (2 commands)

1. Install dependencies:
```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

2. Run one of the scripts:
```bash
python3 stocks.py
```
or
```bash
python3 update_comps_excel.py
```

That is enough for default usage (no required arguments).

## What Each Script Does

### `stocks.py`
Creates a CSV file named `market_report_<YYYY-MM-DD>.csv` with latest close prices for default tickers:
- `AAPL, MSFT, TSLA, NVDA, SPY`

Optional override:
```bash
python3 stocks.py --tickers AAPL,GOOGL,AMZN --output my_report.csv
```

### `update_comps_excel.py`
Updates the `Auto_Comps` sheet inside `model.xlsx` while keeping workbook formatting.

Default tickers:
- `PEP, KO, MNST, KDP`

Optional override:
```bash
python3 update_comps_excel.py --file model.xlsx --sheet Auto_Comps --tickers PEP,KO
```

## Requirements

- Python 3.10+
- Internet connection (for Yahoo Finance data)

## Notes

- If a ticker has missing data, the script continues and writes an empty value for that row.
- `update_comps_excel.py` expects a worksheet named `Auto_Comps` with headers in row 1 that match the script mapping.

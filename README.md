# Market Automation Toolkit

This project has two simple tools:
1. Create a daily stock price CSV report.
2. Update an Excel comps sheet with fresh market data.

## Which command should I run?

Run this if you want a CSV report:
```bash
python3 stocks.py
```

Run this if you want to update the Excel file:
```bash
python3 update_comps_excel.py
```

## First-time setup (do this once)

Open Terminal in this project folder, then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

After this, you are ready to run either script.

## Daily usage (after setup)

Each time you open a new terminal, activate the environment first:
```bash
source .venv/bin/activate
```

Then run one of:
```bash
python3 stocks.py
python3 update_comps_excel.py
```

## What each script does

### `stocks.py` (CSV report)

- Pulls latest prices from Yahoo Finance.
- Uses default tickers: `AAPL, MSFT, TSLA, NVDA, SPY`.
- Creates a file named like: `market_report_YYYY-MM-DD.csv`.

Optional custom run:
```bash
python3 stocks.py --tickers AAPL,GOOGL,AMZN --output my_report.csv
```

### `update_comps_excel.py` (Excel updater)

- Opens `model.xlsx`.
- Updates the `Auto_Comps` sheet with fresh market/valuation data.
- Keeps your existing workbook formatting.
- Uses default tickers: `PEP, KO, MNST, KDP`.

Optional custom run:
```bash
python3 update_comps_excel.py --file model.xlsx --sheet Auto_Comps --tickers PEP,KO
```

## Requirements

- Python 3.10 or newer
- Internet connection (needed for Yahoo Finance)

## Common issues and fixes

`python3: command not found`
- Install Python 3, then retry.

`ModuleNotFoundError: ...`
- You likely skipped setup. Run:
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

`Sheet 'Auto_Comps' not found`
- Open `model.xlsx` and confirm the sheet is named exactly `Auto_Comps`.

No data for a ticker
- The script will continue and leave that value blank.
- Check ticker spelling and internet connection.

## Output files

- CSV output is saved in this same project folder.
- Excel updates are saved back into `model.xlsx`.

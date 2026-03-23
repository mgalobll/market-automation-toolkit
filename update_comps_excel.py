from __future__ import annotations

import argparse
from datetime import datetime

import pandas as pd
import yfinance as yf
from openpyxl import load_workbook

# =========================
# SETTINGS
# =========================
FILE = "model.xlsx"          # your formatted workbook
SHEET = "Auto_Comps"         # the formatted sheet inside Excel

TICKERS = ["PEP", "KO", "MNST", "KDP"]  # default tickers

# These MUST match your Excel header names (Row 1 on Auto_Comps)
HEADER_TO_DF = {
    "Ticker": "Ticker",
    "Price": "Price",
    "Shares Out": "Shares_Out",
    "Market Cap": "MarketCap",
    "Total Debt": "TotalDebt",
    "Cash": "Cash",
    "EV": "EV",
    "Revenue (TTM)": "Revenue_TTM",
    "EBITDA (TTM)": "EBITDA_TTM",
    "Net Income (TTM)": "NetIncome_TTM",
    "EV / Revenue": "EV_Revenue",
    "EV / EBITDA": "EV_EBITDA",
    "P/E": "PE",
    "Last Updated": "AsOf",
}

# =========================
# HELPERS
# =========================
def safe_num(x):
    try:
        if x is None:
            return None
        if pd.isna(x):
            return None
        return float(x)
    except Exception:
        return None

def get_company_metrics(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = {}
    try:
        info = t.info or {}
    except Exception:
        info = {}

    # Price (prefer currentPrice; fall back to regularMarketPrice)
    price = safe_num(info.get("currentPrice")) or safe_num(info.get("regularMarketPrice"))

    shares_out = safe_num(info.get("sharesOutstanding"))
    market_cap = safe_num(info.get("marketCap"))

    # Some tickers won’t have these consistently—handle missing safely
    total_debt = safe_num(info.get("totalDebt"))
    cash = safe_num(info.get("totalCash"))

    revenue_ttm = safe_num(info.get("totalRevenue"))
    ebitda_ttm = safe_num(info.get("ebitda"))

    # Try common keys for net income
    net_income = safe_num(info.get("netIncomeToCommon")) or safe_num(info.get("netIncome"))

    # If market cap missing but shares + price exist, compute it
    if market_cap is None and price is not None and shares_out is not None:
        market_cap = price * shares_out

    # EV calc if components exist
    ev = None
    if market_cap is not None:
        ev = market_cap + (total_debt or 0) - (cash or 0)

    # Multiples
    ev_rev = None
    ev_ebitda = None
    pe = None

    if ev is not None and revenue_ttm not in (None, 0):
        ev_rev = ev / revenue_ttm

    if ev is not None and ebitda_ttm not in (None, 0):
        ev_ebitda = ev / ebitda_ttm

    # P/E: use trailingPE if available, else compute from market cap / net income
    pe_info = safe_num(info.get("trailingPE"))
    if pe_info is not None:
        pe = pe_info
    elif market_cap is not None and net_income not in (None, 0):
        pe = market_cap / net_income

    return {
        "Ticker": ticker,
        "Price": price,
        "Shares_Out": shares_out,
        "MarketCap": market_cap,
        "TotalDebt": total_debt,
        "Cash": cash,
        "EV": ev,
        "Revenue_TTM": revenue_ttm,
        "EBITDA_TTM": ebitda_ttm,
        "NetIncome_TTM": net_income,
        "EV_Revenue": ev_rev,
        "EV_EBITDA": ev_ebitda,
        "PE": pe,
        "AsOf": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

# =========================
# MAIN
# =========================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Update an existing formatted Excel comps sheet from Yahoo Finance."
    )
    parser.add_argument(
        "--file",
        default=FILE,
        help="Path to workbook file (default: model.xlsx).",
    )
    parser.add_argument(
        "--sheet",
        default=SHEET,
        help="Worksheet name to update (default: Auto_Comps).",
    )
    parser.add_argument(
        "--tickers",
        default=",".join(TICKERS),
        help="Comma-separated tickers (default: PEP,KO,MNST,KDP).",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    file_path = args.file
    sheet_name = args.sheet
    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    if not tickers:
        raise ValueError("No valid tickers provided.")

    # Build dataframe
    rows = [get_company_metrics(tkr) for tkr in tickers]
    df = pd.DataFrame(rows)

    # Load workbook + sheet (keeps your formatting)
    wb = load_workbook(file_path)
    if sheet_name not in wb.sheetnames:
        raise ValueError(
            f"Sheet '{sheet_name}' not found in {file_path}. Create it in Excel first."
        )

    ws = wb[sheet_name]

    # Read Excel headers (Row 1)
    excel_headers = [cell.value for cell in ws[1]]

    # Clear old data rows but keep header + formatting
    if ws.max_row >= 2:
        ws.delete_rows(2, ws.max_row - 1)

    # Write df into existing header columns (only where mapping exists)
    for i in range(len(df)):
        excel_row = 2 + i
        for j, header in enumerate(excel_headers, start=1):
            if header in HEADER_TO_DF:
                df_col = HEADER_TO_DF[header]
                ws.cell(row=excel_row, column=j).value = df.loc[i, df_col]

    wb.save(file_path)
    print("Updated formatted Excel:", file_path)
    print(df[["Ticker", "Price", "PE", "AsOf"]])

if __name__ == "__main__":
    main()

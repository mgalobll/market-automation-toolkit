from __future__ import annotations

import argparse
from datetime import datetime

import pandas as pd
import yfinance as yf

DEFAULT_TICKERS = ["AAPL", "MSFT", "TSLA", "NVDA", "SPY"]


def fetch_latest_close(symbol: str) -> float | None:
    try:
        hist = yf.Ticker(symbol).history(period="5d")
        if hist.empty or "Close" not in hist.columns:
            return None
        close = hist["Close"].dropna()
        if close.empty:
            return None
        return float(close.iloc[-1])
    except Exception:
        return None


def build_report(tickers: list[str]) -> pd.DataFrame:
    rows = []
    for symbol in tickers:
        price = fetch_latest_close(symbol)
        rows.append([symbol, round(price, 2) if price is not None else None])
    return pd.DataFrame(rows, columns=["Stock", "Price"])


def parse_args() -> argparse.Namespace:
    today = datetime.today().strftime("%Y-%m-%d")
    parser = argparse.ArgumentParser(description="Generate a CSV stock price report.")
    parser.add_argument(
        "--tickers",
        default=",".join(DEFAULT_TICKERS),
        help="Comma-separated tickers (default: AAPL,MSFT,TSLA,NVDA,SPY).",
    )
    parser.add_argument(
        "--output",
        default=f"market_report_{today}.csv",
        help="Output CSV filename (default: market_report_<today>.csv).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    if not tickers:
        raise ValueError("No valid tickers provided.")

    df = build_report(tickers)
    df.to_csv(args.output, index=False)

    print(df)
    missing = df["Price"].isna().sum()
    if missing:
        print(f"\nWarning: {missing} ticker(s) returned no price data.")
    print(f"\nReport saved as: {args.output}")


if __name__ == "__main__":
    main()

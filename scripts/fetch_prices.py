"""Download daily closing prices (split-adjusted) for every ticker in companies.py.

Writes data/prices/<TICKER>.csv with columns: date,close
Requires: pip install yfinance

Usage:
    python scripts/fetch_prices.py            # all tickers in companies.py
    python scripts/fetch_prices.py AMD TSM    # specific tickers
"""
import sys
from pathlib import Path

import yfinance as yf

from companies import COMPANIES

START = "2018-01-01"
OUT = Path(__file__).resolve().parent.parent / "data" / "prices"
OUT.mkdir(parents=True, exist_ok=True)

tickers = sys.argv[1:] or list(COMPANIES)
for t in tickers:
    # auto_adjust=False -> 'Close' is split-adjusted but not dividend-adjusted,
    # matching the bundled NVDA.csv.
    df = yf.download(t, start=START, auto_adjust=False, progress=False)
    if df.empty:
        print(f"{t}: no data returned")
        continue
    close = df["Close"].squeeze().dropna().round(3)
    close.index = close.index.strftime("%Y-%m-%d")
    close.rename("close").rename_axis("date").to_csv(OUT / f"{t}.csv")
    print(f"{t}: {len(close)} rows -> {OUT / (t + '.csv')}")

"""Companies tracked by the dashboard. Add a ticker here, then run:

    python scripts/fetch_prices.py
    python scripts/build_dashboard_data.py
"""

COMPANIES = {
    "NVDA": {"name": "Nvidia", "exchange": "NASDAQ"},
    # Candidates for the next round:
    # "AMD":  {"name": "AMD", "exchange": "NASDAQ"},
    # "TSM":  {"name": "TSMC (ADR)", "exchange": "NYSE"},
    # "AVGO": {"name": "Broadcom", "exchange": "NASDAQ"},
    # "ASML": {"name": "ASML", "exchange": "NASDAQ"},
    # "INTC": {"name": "Intel", "exchange": "NASDAQ"},
    # "MU":   {"name": "Micron", "exchange": "NASDAQ"},
    # "SMH":  {"name": "VanEck Semiconductor ETF (benchmark)", "exchange": "NASDAQ"},
}

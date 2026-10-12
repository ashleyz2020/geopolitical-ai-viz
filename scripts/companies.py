"""Companies tracked by the dashboard. Add a ticker here, then run:

    python scripts/fetch_prices.py
    python scripts/build_dashboard_data.py

Order matters: it sets each company's color slot in the dashboard.
"""

COMPANIES = {
    "NVDA": {"name": "Nvidia", "exchange": "NASDAQ"},
    "TSM": {"name": "TSMC (ADR)", "exchange": "NYSE"},
    "GOOGL": {"name": "Alphabet (Google)", "exchange": "NASDAQ"},
    "AMD": {"name": "AMD", "exchange": "NASDAQ"},
    # Candidates for the next round:
    # "AVGO": {"name": "Broadcom", "exchange": "NASDAQ"},
    # "ASML": {"name": "ASML", "exchange": "NASDAQ"},
    # "INTC": {"name": "Intel", "exchange": "NASDAQ"},
    # "MU":   {"name": "Micron", "exchange": "NASDAQ"},
    # "SMH":  {"name": "VanEck Semiconductor ETF (benchmark)", "exchange": "NASDAQ"},
}

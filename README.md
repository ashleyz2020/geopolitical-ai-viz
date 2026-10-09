# Chip Policy Shock Map

An interactive 3D dashboard of how AI-chip stocks move around US–China policy events (export controls, tariffs, diplomacy, Chinese countermeasures) and Nvidia product launches, 2018–present. CS 1710 project.

The 3D view plots **time × stock price × event**. The price path runs along the front lane, and each event sits in its own category lane (or, in *By 5-day reaction* mode, at the height of the stock's reaction). A stem ties every event back to the price on that day.

Nvidia (NVDA) is the first company included. More tickers can be added (see below).

## View it

- **Locally:** open `index.html` in a browser. It works offline because Plotly and the data are bundled.
- **GitHub Pages:** go to *Settings → Pages*, choose *Deploy from branch*, and select `main` / `(root)`.

## Features

- Company selector, built so more tickers can be added
- Date-range presets (Trade war 2018–20, Export-control era, 2025–present, Last 12 months) plus custom from/to dates
- Category toggles; linear or log price scale; event axis set to category lanes or 5-day reaction
- Event detail panel, a strip chart of 5-day reactions by category with the median marked, and a sortable event table
- Light and dark themes

## Repository layout

```
index.html                         dashboard (single page)
vendor/plotly.min.js               Plotly 2.35.2 (bundled for offline use)
data/us_china_ai_chip_events.xlsx  event timeline: Date | Event Name | Category | Description | Source
data/events.csv                    same events, machine-readable (ISO dates)
data/prices/NVDA.csv               daily split-adjusted closes, 2018-01-02 onward
data/dashboard_data.js             generated bundle loaded by index.html
scripts/events_data.py             source of truth for the events
scripts/build_events_excel.py      events_data.py -> xlsx + csv
scripts/companies.py               tickers to track
scripts/fetch_prices.py            download prices with yfinance
scripts/build_dashboard_data.py    prices + events -> data/dashboard_data.js
```

## Updating data / adding companies

```bash
pip install -r requirements.txt
cd scripts
# 1. Optional: edit events_data.py, then
python build_events_excel.py
# 2. Optional: uncomment tickers (AMD, TSM, AVGO, ASML, ...) in companies.py, then
python fetch_prices.py
# 3. Rebuild the dashboard bundle
python build_dashboard_data.py
```

## Method notes

- **Event date:** the day the event happened or was first reported by major outlets. The reaction is measured from the first trading day on or after that date.
- **1-day reaction:** close on the event trading day divided by the prior close, minus 1.
- **5-day reaction:** close 4 trading days after the event day divided by the prior close, minus 1. This window also captures announcements made after the market closed (such as earnings or 8-K filings).
- Reactions are raw returns, not market-adjusted. A planned next step is to add a benchmark (SMH/SOXX or QQQ) and compute abnormal returns, which would support a simple predictive model.
- This is an educational project, not investment advice.

## Sources

Events are curated from Reuters, Bloomberg, The New York Times, the Financial Times and CNBC, plus official releases from BIS (Commerce), USTR, the White House, MOFCOM, SAMR, CAC and Nvidia. The per-event source is listed in the spreadsheet. Prices come from Yahoo Finance.

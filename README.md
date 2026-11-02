# Trends in AI

`index.html` is the front page: a 3D chip where each part opens one part of the project (see `CHIP_PAGE_NOTES.md`). `hub.html` is the all-sections page: a 4×2 grid of panels, one per aspect of the AI industry, each linking to its visualization. Panels reveal one by one on load. To change a panel's title, blurb, image or link, edit the `TILES` list near the bottom of `hub.html` (`status: "live"` or `"soon"`; unfinished topics point to `coming-soon.html?topic=...`).

| # | Panel | Links to |
|---|---|---|
| 01 | Compute: GPUs & TPUs | coming soon |
| 02 | Financial Markets | `chip-policy.html` |
| 03 | US–China Tech Rivalry | `chip-policy.html` |
| 04 | Industry vs. Academia | `prototype-who-builds/` |
| 05 | Humanoids & Robotics | coming soon |
| 06 | Energy & Data Centers | coming soon |
| 07 | Policy & Regulation | coming soon |
| 08 | Work & Talent | coming soon |

Panel photos are placeholders loaded from Unsplash (free to use under the Unsplash License; photographers credited in the page footer). A blue duotone filter keeps them visually consistent. They need an internet connection.

---

# Chip Policy Shock Map (`chip-policy.html`)

An interactive 3D dashboard of how AI-chip stocks — **Nvidia (NVDA), TSMC (TSM), Alphabet/Google (GOOGL) and AMD** — move around US–China policy events (export controls, tariffs, diplomacy, Chinese countermeasures) and company milestones, 2018–present. CS 1710 project.

The **3D explorer** lets you choose any three dimensions and rotate the view to look for relationships:

- *Each point is a trading day*: Date, Company, Growth of $100, Share price, Daily return, 20-day volatility, Drawdown, Trading days since last event. Default view: Date × Company × Growth of $100, with event markers on each path.
- *Each point is an event reaction*: Event date, Event category, Company, 1-/5-/20-day reaction, Pre-event volatility, Growth of $100 at event. Default view: Date × Category × 5-day reaction.

Color = company, marker shape = event category. A side panel reports Pearson r for each axis pair, per company, for exactly what is on screen.

## View it

- **Locally:** open `chip-policy.html` in a browser (or start from `index.html`). It works offline because Plotly and the data are bundled.
- **GitHub Pages:** go to *Settings → Pages*, choose *Deploy from branch*, and select `main` / `(root)`.

## Features

- Company toggles (each company has its own color) and event-category toggles (each has its own marker shape)
- **Date brushing**: drag the range-slider handles (or drag across the overview chart); presets and from/to dates stay in sync, and every chart follows the brushed range
- "Only events tagged to each company" switch (each event lists the companies it most directly affects)
- Correlation heatmaps: daily-return correlation and 5-day event-reaction correlation between companies
- Strip chart of 5-day reactions by event category per company (median marked), event detail panel, sortable event table
- Light and dark themes

## Repository layout

```
index.html                         front page (3D chip)
hub.html                           all-sections hub (Trends in AI)
coming-soon.html                   placeholder for panels without a visualization yet
chip-policy.html                   chip-policy dashboard (single page)
vendor/plotly.min.js               Plotly 2.35.2 (bundled for offline use)
data/us_china_ai_chip_events.xlsx  event timeline: Date | Event Name | Category | Description | Source | Related Companies
data/events.csv                    same events, machine-readable (ISO dates)
data/prices/<TICKER>.csv           daily split-adjusted closes, 2018-01-02 onward (NVDA, TSM, GOOGL, AMD)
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
# 2. Optional: add/uncomment tickers (AVGO, ASML, ...) in companies.py, then
python fetch_prices.py
# 3. Rebuild the dashboard bundle
python build_dashboard_data.py
```

## Method notes

- **Event date:** the day the event happened or was first reported by major outlets. The reaction is measured from the first trading day on or after that date.
- **1-day reaction:** close on the event trading day divided by the prior close, minus 1.
- **5-day reaction:** close 4 trading days after the event day divided by the prior close, minus 1. This window also captures announcements made after the market closed (such as earnings or 8-K filings).
- **20-day reaction / volatility:** same idea over 20 trading days; volatility is the annualized standard deviation of the prior 20 daily returns.
- TSMC is the NYSE-listed ADR (USD), so all four series share one trading calendar.
- Reactions are raw returns, not market-adjusted. A planned next step is to add a benchmark (SMH/SOXX or QQQ) and compute abnormal returns, which would support a simple predictive model.
- This is an educational project, not investment advice.

## Sources

Events are curated from Reuters, Bloomberg, The New York Times, the Financial Times and CNBC, plus official releases from BIS (Commerce), USTR, the White House, MOFCOM, SAMR, CAC, Nvidia, TSMC, Google and AMD. The per-event source is listed in the spreadsheet. Prices come from Yahoo Finance.

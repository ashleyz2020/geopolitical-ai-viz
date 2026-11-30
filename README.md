# Trends in AI

`index.html` is the front page and the hub: a 3D chip where each part opens one part of the project (see `CHIP_PAGE_NOTES.md`). The parts are, in story order: Who builds AI (story frame 1), The field is narrowing (frame 2), The compute race (frame 3), US vs China (section 3) and Chip policy (`chip-policy.html`). The "Start the story" button opens `story/index.html`.

**US–China data map (`map.html`).** The second button on the front page opens a world map where the United States and China glow on hover. Clicking one (or opening `map.html#us` / `map.html#cn`) shows its key numbers and an index of every page and section on the site with data about that country: story frames 4–6, `country-share/`, the chip-policy dashboard and the who-builds lab explorer. Counts are computed in the browser from `data/dashboard_data.js` and `prototype-who-builds/data/who_builds.js`. The index text and links are in `buildCountry()` in `map.html`; the anchors it links to are `story/index.html#frameLabs`, `#frame5`, `#frame7`, `chip-policy.html#events`, `#reactions`, `#explorer`, `#correlation`, `#brush` and `prototype-who-builds/index.html#timelinePanel`, `#labs`, `#concentration`. Clicking a country zooms the map to it (the "← World view" button, Esc, or clicking the ocean zooms back out). Other countries in the data are not highlighted but light up on hover and can be clicked too (`map.html#united-kingdom`, `#taiwan`, ...); their model and lab counts come from `data/country_index.js`, built by `python scripts/build_country_index.py` (rerun it after updating the Epoch CSV). There, a model counts for every country one of its developers is based in. Map shapes are bundled (`data/world_110m.js`, `vendor/topojson-client.min.js`), so it works offline.

**"Where AI comes from" layer.** The yellow button on the map turns on a layer of labs placed in their cities (circles sized by notable models, merged when close; yellow stars = the story's milestone models from `MILESTONES` in `story/js/hero_dots.js`). While it's on, scrolling/pinching zooms the map so people can explore. Epoch only records each lab's *country*, so locations live in **`data/lab_locations.csv`**, one row per lab with `city, region, lat, lon, source`. A lab appears on the map only when lat, lon **and** source are filled in. The script pre-fills only labs whose own Epoch name spells out their city (e.g. "UC Berkeley", "Shanghai AI Lab"); the big labs (Google and its units, OpenAI, Anthropic, Microsoft, Nvidia, DeepMind, Meta, Stanford, CMU, MIT, UW, Alibaba, DeepSeek, Baidu, Zhipu AI, ByteDance, Tsinghua) were filled in by hand: `source` holds one URL (shown as a link in the lab panel) and `note` names the source and how precise the point is. The remaining smaller labs are blank until someone adds a sourced location. After editing the sheet, run `python scripts/build_lab_map.py` to rebuild `data/lab_map.js` (it also adds rows for any new milestone or top-30 lab, and never overwrites what you typed). `map.html#where` opens with the layer on. A "then vs. now" switch (top right of the map while the layer is on) redraws the circles for 2012–16, 2024–26 or all years; `map.html#where-then` and `#where-now` open straight into those views.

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

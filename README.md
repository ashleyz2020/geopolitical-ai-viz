# Trends in AI: Who Builds AI Models?

A web-based data story for CS 1710 (Fall 2026) by Praneel Khiantani, Amy Munoz and Ashley Zheng. It follows notable
AI models from 2012 to 2026: the shift from universities to companies, the narrowing to a few labs, rising training
costs, and the US–China race and chip policy.

**Website:** https://ashleyz2020.github.io/geopolitical-ai-viz/ (GitHub Pages, served from `main`)

## How to run

No build step is needed to view the site. Every library and data file is bundled in the repo, so it works offline.

- **Easiest:** open `index.html` in a browser (Chrome, Firefox, Safari or Edge).
- **Or serve it locally:** from the repo root run `python3 -m http.server 8000` and open http://localhost:8000.

| Page | What it is |
|---|---|
| `index.html` | Front page: 3D chip; each part opens one part of the story |
| `story/index.html` | The scrolling data story (Frames 1–6 and "What this means for you") |
| `map.html` | US–China data map with the "Where AI comes from" lab layer and then-vs-now switch |
| `archive/chip-policy/index.html` | Chip Policy Shock Map (archived, not linked from the front page): stock moves around US–China policy events |
| `prototype-who-builds/index.html` | Lab explorer dashboard (sector timeline, lab bubbles, concentration curve) |
| `country-share/index.html` | Country share of notable models, with data table |

## Libraries

All bundled locally (no CDN needed):

| Library | Version | Used for | File |
|---|---|---|---|
| D3 | 7.9.0 | Story charts, lab explorer, map | `prototype-who-builds/d3.v7.min.js` |
| three.js | 0.170.0 | 3D chip on the front page | `vendor/three/three.chip.min.js` (custom bundle) |
| Plotly.js | 2.35.2 | Chip Policy Shock Map | `vendor/plotly.min.js` |
| Scrollama | 3.2.0 | Scroll-driven steps in the story | `story/vendor/scrollama.min.js` |
| topojson-client | 3.1.0 | Map shapes | `vendor/topojson-client.min.js` |

Fonts (Fraunces, Source Sans 3) load from Google Fonts; without internet the pages fall back to system fonts.

## Data

See **[DATA.md](DATA.md)** for every data file and its fields. Main sources: Epoch AI's Notable AI Models dataset,
the team's US–China chip policy event list, daily stock prices (yfinance), and a team-made sheet of sourced lab locations.

## Rebuilding the data (optional)

The generated `.js` data files are already in the repo. To rebuild them (Python 3.10+, `pip install -r requirements.txt`):

```bash
python scripts/build_who_builds_data.py   # Epoch CSV -> prototype-who-builds/data/who_builds.js
python scripts/build_country_share.py     # -> country-share/data/country_share.js
python scripts/build_frontier.py          # -> story/data/frontier.js (Frame 3)
python scripts/build_country_index.py     # -> data/country_index.js (map)
python scripts/build_lab_map.py           # data/lab_locations.csv -> data/lab_map.js (map lab layer)
python scripts/build_events_excel.py      # scripts/events_data.py -> data/events.csv + .xlsx
python scripts/fetch_prices.py            # download prices (needs internet)
python scripts/build_dashboard_data.py    # prices + events -> data/dashboard_data.js
python scripts/build_policy_strip.py      # -> story/data/policy_events.js
python scripts/check_story_numbers.py     # recompute every number on the story page; fails if one is off
```

The 3D chip model and three.js bundle are rebuilt with Node from `scripts/chip/` (`npm install && npm run build`); this
is only needed if the model changes.

---

## Page notes

`index.html` is the front page and the hub: a 3D chip where each part opens one part of the project (see `CHIP_PAGE_NOTES.md`). The parts are, in story order: Who builds AI (story frame 1), The field is narrowing (frame 2), The compute race (frame 3), US vs China (section 3) and Put it together (section 4, the chip's outer edge). The Chip policy part was archived in Nov 2026. The "Start the story" button opens `story/index.html`.

**US–China data map (`map.html`).** The second button on the front page opens a world map where the United States and China glow on hover. Clicking one (or opening `map.html#us` / `map.html#cn`) shows its key numbers and an index of every page and section on the site with data about that country: story frames 4–6, `country-share/`, the chip-policy dashboard and the who-builds lab explorer. Counts are computed in the browser from `data/dashboard_data.js` and `prototype-who-builds/data/who_builds.js`. The index text and links are in `buildCountry()` in `map.html`; the anchors it links to are `story/index.html#frameLabs`, `#frame5`, `#frame7`, `chip-policy.html#events`, `#reactions`, `#explorer`, `#correlation`, `#brush` and `prototype-who-builds/index.html#timelinePanel`, `#labs`, `#concentration`. Clicking a country zooms the map to it (the "← World view" button, Esc, or clicking the ocean zooms back out). Other countries in the data are not highlighted but light up on hover and can be clicked too (`map.html#united-kingdom`, `#taiwan`, ...); their model and lab counts come from `data/country_index.js`, built by `python scripts/build_country_index.py` (rerun it after updating the Epoch CSV). There, a model counts for every country one of its developers is based in. Map shapes are bundled (`data/world_110m.js`, `vendor/topojson-client.min.js`), so it works offline.

**"Where AI comes from" layer.** The yellow button on the map turns on a layer of labs placed in their cities (circles sized by notable models, merged when close; yellow stars = the story's milestone models from `MILESTONES` in `story/js/hero_dots.js`). While it's on, scrolling/pinching zooms the map so people can explore. Epoch only records each lab's *country*, so locations live in **`data/lab_locations.csv`**, one row per lab with `city, region, lat, lon, source`. A lab appears on the map only when lat, lon **and** source are filled in. The script pre-fills only labs whose own Epoch name spells out their city (e.g. "UC Berkeley", "Shanghai AI Lab"); the big labs (Google and its units, OpenAI, Anthropic, Microsoft, Nvidia, DeepMind, Meta, Stanford, CMU, MIT, UW, Alibaba, DeepSeek, Baidu, Zhipu AI, ByteDance, Tsinghua) were filled in by hand: `source` holds one URL (shown as a link in the lab panel) and `note` names the source and how precise the point is. The remaining smaller labs are blank until someone adds a sourced location. After editing the sheet, run `python scripts/build_lab_map.py` to rebuild `data/lab_map.js` (it also adds rows for any new milestone or top-30 lab, and never overwrites what you typed). `map.html#where` opens with the layer on. A "then vs. now" switch (top right of the map while the layer is on) redraws the circles for 2012–16, 2024–26 or all years; `map.html#where-then` and `#where-now` open straight into those views. The story embeds the map under Frame 4 with `map.html?embed=1&period=now&id=frameMap`: embed mode hides the page header, keeps the lab layer on, does not capture page scrolling, shows a lab's details below the map, opens links in the main window, and reports its height to the story page.

---

# Chip Policy Shock Map (archived: `archive/chip-policy/index.html`)

An interactive 3D dashboard of how AI-chip stocks — **Nvidia (NVDA), TSMC (TSM), Alphabet/Google (GOOGL) and AMD** — move around US–China policy events (export controls, tariffs, diplomacy, Chinese countermeasures) and company milestones, 2018–present. CS 1710 project.

The **3D explorer** lets you choose any three dimensions and rotate the view to look for relationships:

- *Each point is a trading day*: Date, Company, Growth of $100, Share price, Daily return, 20-day volatility, Drawdown, Trading days since last event. Default view: Date × Company × Growth of $100, with event markers on each path.
- *Each point is an event reaction*: Event date, Event category, Company, 1-/5-/20-day reaction, Pre-event volatility, Growth of $100 at event. Default view: Date × Category × 5-day reaction.

Color = company, marker shape = event category. A side panel reports Pearson r for each axis pair, per company, for exactly what is on screen.

## View it

- **Locally:** open `archive/chip-policy/index.html` in a browser (or start from `index.html`). It works offline because Plotly and the data are bundled.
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
archive/chip-policy/index.html     chip-policy dashboard (archived)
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

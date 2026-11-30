# Data files and fields

Every data file in the project, where it comes from, and what each field means. Files marked **generated** are
built by a script in `scripts/` and should not be edited by hand; rebuild them instead (see the README).

## Source data

### `prototype-who-builds/data/notable_ai_models.csv` — Epoch AI, Notable AI Models
Downloaded Oct 3, 2026 from https://epoch.ai/data/notable-ai-models. One row per model (931 models from 2012 to
Sep 30, 2026; earlier models are in the file but not used). 47 columns; the ones the project uses:

| Field | Type | Meaning |
|---|---|---|
| `Model` | text | Model name |
| `Organization` | text, comma-separated | Every developer organization |
| `Organization categorization` | text, comma-separated | Each organization's type (Academia, Industry, ...), used for the sector |
| `Country (of organization)` | text, comma-separated | Each organization's country |
| `Publication date` | date (YYYY-MM-DD) | Release / publication date |
| `Domain` | text | Language, Vision, Multimodal, Biology, ... |
| `Parameters` | number | Parameter count (total parameters for mixture-of-experts models) |
| `Training compute (FLOP)` | number | Training compute; recorded for 468 of the 931 models |
| `Training compute cost (2023 USD)` | number | Training cost in 2023 dollars; recorded for 180 models |
| `Training dataset size (total)` | number | Training data size in data points (tokens for most language models) |
| `Model accessibility` | category | Open weights (unrestricted / restricted use / non-commercial), API access, Hosted access, Unreleased, ... |
| `Notability criteria` | category | Why Epoch lists the model (SOTA improvement, highly cited, training cost, ...) |

### `data/events.csv` and `data/us_china_ai_chip_events.xlsx` — team event list
71 US–China AI-chip policy and company events, 2018 onward, compiled by the team from Reuters, Bloomberg, the NYT,
FT, CNBC and official releases. Source of truth: `scripts/events_data.py` (the CSV and XLSX are **generated** from it).

| Field | Type | Meaning |
|---|---|---|
| `date` | date | Event date |
| `event` | text | Short event name |
| `category` | category | US Export Control, US Tariffs & Industrial Policy, China Action, Diplomacy, Corporate & Market, Product Launch, AI Industry |
| `description` | text | One-sentence description |
| `source` | text | Where the event is documented |
| `companies` | tickers, space-separated | Companies the event most directly affects (NVDA, TSM, GOOGL, AMD) |

### `data/prices/<TICKER>.csv` — daily stock prices
NVDA, TSM, GOOGL, AMD from 2018-01-02, downloaded with yfinance (`scripts/fetch_prices.py`).

| Field | Type | Meaning |
|---|---|---|
| `date` | date | Trading day |
| `close` | number (USD) | Split-adjusted closing price |

### `data/lab_locations.csv` — lab locations (team-made)
One row per lab. Epoch only records each lab's country, so cities come from this sheet. A lab is placed on the map
only when `lat`, `lon` and `source` are all filled in.

| Field | Type | Meaning |
|---|---|---|
| `lab` | text | Lab name as in Epoch's data (filled by the script) |
| `country` | text | Lab's country (filled by the script) |
| `models` | integer | Notable models this row places (filled by the script) |
| `milestones` | text | Story milestone models from this lab (filled by the script) |
| `city`, `region` | text | Location |
| `lat`, `lon` | number | Map point (approximate; see `note`) |
| `source` | URL | Where the location was confirmed (shown as a link on the map) |
| `note` | text | Source name and how precise the point is |

### `data/world_110m.js` — world map shapes
world-atlas 2.0.2, countries-110m (Natural Earth, public domain), wrapped as JavaScript (`window.WORLD_TOPO`, TopoJSON).

### `chip/chip_amd_model.js` — 3D chip model
The front page's 3D model ("AMD Ryzen 7 8745HS Processor 3D Tech Render", royalty-free), as base64 glTF
(`window.CHIP_GLB_B64`). **Generated** by `scripts/chip/build_amd_model.mjs`.

## Generated data (loaded by the pages)

| File | Built by | Global | Contents |
|---|---|---|---|
| `prototype-who-builds/data/who_builds.js` | `build_who_builds_data.py` | `WHO_BUILDS` | `models[]`: `name`, `date`, `year`, `sector` (Academia only / Industry only / Academia + Industry / Other), `orgs[]` (merged lab names, e.g. Google Brain → Google), `country` (US / China / US + China / Other); `labCountry`: each lab's home country (the one on most of its models) |
| `country-share/data/country_share.js` | `build_country_share.py` | `COUNTRY_SHARE` | `years[]`: per-year model counts by country group (`US`, `China`, `US + China`, `Other`, `total`, `partial` for 2026); `windows[]`: counts in the two-year windows around the Oct 7, 2022 export controls; `events[]`: export-control events with Nvidia's 5-day move |
| `story/data/frontier.js` | `build_frontier.py` | `FRONTIER` | `models[]`: `model`, `org`, `date`, `cost` (2023 USD or null), `flop` (or null): every model with a recorded cost or compute (Frame 3) |
| `story/data/policy_events.js` | `build_policy_strip.py` | `POLICY_EVENTS` | `events[]`: the event list (fields as in `events.csv`) plus `reaction`, Nvidia's 5-day stock move after the event |
| `data/dashboard_data.js` | `build_dashboard_data.py` | `DASHBOARD_DATA` | `companies{TICKER}`: `name`, `exchange`, `dates[]`, `close[]` (split-adjusted closes); `events[]`: the event list (fields as in `events.csv`) |
| `data/country_index.js` | `build_country_index.py` | `COUNTRY_INDEX` | `countries{ISO numeric id}`: `name`, `n` (models), `recent` (2024–26), `first`, `last`, `labs[]` [name, models], `labCount`, `years[]` (models per year) |
| `data/lab_map.js` | `build_lab_map.py` | `LAB_MAP` | `places[]`: placed labs with `lab`, `country`, `city`, `region`, `lat`, `lon`, `source`, `models[]` [name, year], `ms[]` (milestones); `milestones[]`; `coverage` (placed / total models per country) |

## Counting rules (apply to every chart)

- **Models:** Epoch's notable list, 2012 to Sep 30, 2026 (931 models). 2026 is a partial year.
- **Sector:** from Epoch's organization type. A university and a company together is its own sector.
- **Labs:** a model built by several labs counts once for each lab ("lab credits"). One company's units count as one
  lab (Google Brain and DeepMind are Google in lab counts, Facebook AI Research is Meta). On the map, DeepMind keeps its own London row.
- **Countries:** each model counts once: US, China, US + China together, or rest of world. Hong Kong counts as China.
- `scripts/check_story_numbers.py` recomputes every number stated on the story page from the CSVs.

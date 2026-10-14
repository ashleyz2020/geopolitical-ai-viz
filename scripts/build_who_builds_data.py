"""Build prototype-who-builds/data/who_builds.js from Epoch's Notable AI Models CSV.

Counting rules (stated in the prototype too):
- sector: Academia only / Academia + Industry / Industry only / Other (gov, collective, blank)
- a model with several orgs counts once per org in the lab views
- Google, Google Brain, Google Research, DeepMind, Google DeepMind are merged into "Google";
  Facebook AI Research / Meta AI / Facebook into "Meta"
- 2026 runs only through the CSV's last publication date, so it's a partial year
"""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent / "prototype-who-builds"
rows = list(csv.DictReader(open(ROOT / "data" / "notable_ai_models.csv", encoding="utf-8")))
GOOGLE = {"Google", "Google Brain", "Google Research", "DeepMind", "Google DeepMind"}
META = {"Facebook AI Research", "Meta AI", "Facebook"}
def org_name(o):
    return "Google" if o in GOOGLE else "Meta" if o in META else o
def sector(r):
    s = {x.strip() for x in r["Organization categorization"].split(",") if x.strip()}
    if s == {"Academia"}: return "Academia only"
    if s == {"Industry"}: return "Industry only"
    if {"Academia", "Industry"} <= s: return "Academia + Industry"
    return "Other"
def country_group(c):
    c = c.strip()
    if c in ("United States of America", "United States"): return "US"
    if c == "China": return "China"
    if c in ("United Kingdom of Great Britain and Northern Ireland", "United Kingdom"): return "UK"
    return "Other"
models = []
for r in rows:
    d = r["Publication date"]
    if not d[:4].isdigit(): continue
    y = int(d[:4])
    if y < 2012: continue
    orgs = sorted({org_name(x.strip()) for x in r["Organization"].split(",") if x.strip()})
    countries = [x.strip() for x in r["Country (of organization)"].split(",") if x.strip()]
    models.append({"name": r["Model"], "date": d, "year": y, "sector": sector(r),
                   "orgs": orgs, "country": country_group(countries[0]) if countries else "Other"})
last = max(m["date"] for m in models)
out = {"models": models, "lastDate": last, "source": "Epoch AI, Notable AI Models (epoch.ai/data/notable_ai_models), downloaded 2026-10-03"}
(ROOT / "data" / "who_builds.js").write_text("window.WHO_BUILDS = " + json.dumps(out) + ";\n")
print(len(models), "models 2012+; last date", last)

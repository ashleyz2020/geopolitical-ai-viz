"""Build prototype-who-builds/data/who_builds.js from Epoch's Notable AI Models CSV.

Run from anywhere:  python scripts/build_who_builds_data.py

Counting rules (stated on the pages too):
- sector: Academia only / Academia + Industry / Industry only / Other (gov, collective, blank)
- a model with several orgs counts once per org in the lab views
- one company's research units count as one lab (see MERGE below), for example
  Google Brain, DeepMind and Google DeepMind are all "Google", and Microsoft Research
  Asia is "Microsoft"
- country of a MODEL (one group per model, so each model is counted once):
    "US + China"  if its developers include a US org and a Chinese org
    "US"          if they include a US org and no Chinese org
    "China"       if they include a Chinese org and no US org
    "Other"       if neither (also used for the 2 models with no country listed)
  Hong Kong counts as China (US export rules have treated it as China since 2020).
- country of a LAB (used to color the lab bubbles): every model lists one country per
  organization, in the same order, so we pair each org with its country, then give the
  lab the country group it has on most of its models (ties go to its most recent model).
  This replaces the old rule (first country of the lab's first model), which made
  Microsoft Research look Chinese in 2012-2016 because of a joint paper with Tsinghua.
- 2026 runs only through the CSV's last publication date, so it's a partial year
"""
import collections
import csv
import json
import pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = REPO / "prototype-who-builds" / "data" / "notable_ai_models.csv"
OUT_PATH = REPO / "prototype-who-builds" / "data" / "who_builds.js"
SOURCE = "Epoch AI, Notable AI Models (epoch.ai/data/notable_ai_models), downloaded 2026-10-03"
FIRST_YEAR = 2012

MERGE = {
    "Google": "Google", "Google Brain": "Google", "Google Research": "Google", "Google AI": "Google",
    "Google Cloud": "Google", "DeepMind": "Google", "Google DeepMind": "Google",
    "Facebook": "Meta", "Facebook AI": "Meta", "Facebook AI Research": "Meta", "Meta AI": "Meta",
    "Microsoft Research": "Microsoft", "Microsoft Research Asia": "Microsoft",
    "Alibaba DAMO Academy": "Alibaba",
    "Huawei Noah's Ark Lab": "Huawei",
    "Salesforce Research": "Salesforce",
}
US = {"United States of America", "United States"}
CHINA = {"China", "Hong Kong"}
# Labs the pairing rule can't settle, because every model they're on lists a different
# number of orgs and countries. Set by hand from where each organization is based.
LAB_COUNTRY_OVERRIDE = {
    "OpenEvidence": "US", "Disney Research": "US", "Washington University in St Louis": "US",
    "Oregon State University": "US",
    "Chongqing University of Posts and Telecommunications": "China", "JD Explore Academy": "China",
    "Wuhan University": "China",
    "University of Sydney": "Other", "University of Lorraine": "Other", "Simon Fraser University": "Other",
}


def split(field):
    return [x.strip() for x in field.split(",") if x.strip()]


def org_name(o):
    return MERGE.get(o, o)


def sector(r):
    s = set(split(r["Organization categorization"]))
    if s == {"Academia"}:
        return "Academia only"
    if s == {"Industry"}:
        return "Industry only"
    if {"Academia", "Industry"} <= s:
        return "Academia + Industry"
    return "Other"


def country_of(c):
    return "US" if c in US else "China" if c in CHINA else "Other"


def model_group(countries):
    s = {country_of(c) for c in countries}
    if {"US", "China"} <= s:
        return "US + China"
    if "US" in s:
        return "US"
    if "China" in s:
        return "China"
    return "Other"


def load_models():
    """Every model from FIRST_YEAR on, newest first (CSV order)."""
    models = []
    with open(CSV_PATH, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["Publication date"]
            if not d[:4].isdigit() or int(d[:4]) < FIRST_YEAR:
                continue
            raw_orgs, countries = split(r["Organization"]), split(r["Country (of organization)"])
            # org -> country pairs, only when the two lists line up (or there is one country)
            if len(raw_orgs) == len(countries):
                pairs = list(zip(raw_orgs, countries))
            elif len(set(countries)) == 1:
                pairs = [(o, countries[0]) for o in raw_orgs]
            else:
                pairs = []
            models.append({
                "name": r["Model"], "date": d, "year": int(d[:4]), "sector": sector(r),
                "orgs": sorted({org_name(o) for o in raw_orgs}),
                "country": model_group(countries),
                "_pairs": [(org_name(o), country_of(c)) for o, c in pairs],
            })
    return models


def lab_countries(models):
    votes = collections.defaultdict(collections.Counter)
    latest = {}
    for m in sorted(models, key=lambda m: m["date"]):
        for lab, c in m["_pairs"]:
            votes[lab][c] += 1
            latest[lab] = c
    out = {}
    for m in models:
        for lab in m["orgs"]:
            if lab in out:
                continue
            v = votes.get(lab)
            if not v:
                out[lab] = "Other"
                continue
            top = max(v.values())
            tied = [c for c, n in v.items() if n == top]
            out[lab] = tied[0] if len(tied) == 1 else latest[lab]
    out.update(LAB_COUNTRY_OVERRIDE)
    return out


def main():
    models = load_models()
    labs = lab_countries(models)
    last = max(m["date"] for m in models)
    public = [{k: v for k, v in m.items() if not k.startswith("_")} for m in models]
    out = {"models": public, "labCountry": labs, "lastDate": last, "source": SOURCE}
    OUT_PATH.write_text("window.WHO_BUILDS = " + json.dumps(out) + ";\n")
    print(len(models), "models", FIRST_YEAR, "on;", len(labs), "labs; last date", last)


if __name__ == "__main__":
    main()

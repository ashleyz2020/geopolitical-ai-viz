"""Build data/country_index.js: notable-AI-model counts for every country in Epoch's dataset,
keyed by the ISO 3166 numeric id that data/world_110m.js uses. map.html reads it so that
countries other than the US and China can be hovered and clicked.

Run from anywhere:  python scripts/build_country_index.py

Counting rules (shown on the map too):
- same models as who_builds.js: every notable model from FIRST_YEAR on
- a model counts for a country if at least one of its developers is based there, so a
  joint UK-US model counts for both (unlike the story's one-group-per-model rule)
- Hong Kong counts as China, as in the rest of the project
- a lab belongs to the country it is listed under on most of its models, using the same
  org/country pairing and lab merges (Google + DeepMind, ...) as build_who_builds_data.py
"""
import collections
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_who_builds_data import CSV_PATH, FIRST_YEAR, SOURCE, org_name, split  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
OUT_PATH = REPO / "data" / "country_index.js"

# Epoch country name -> (ISO numeric id in world-atlas, display name)
ISO = {
    "United States of America": ("840", "United States"), "United States": ("840", "United States"),
    "China": ("156", "China"), "Hong Kong": ("156", "China"),
    "United Kingdom": ("826", "United Kingdom"), "France": ("250", "France"), "Canada": ("124", "Canada"),
    "South Korea": ("410", "South Korea"), "Korea (Republic of)": ("410", "South Korea"),
    "Germany": ("276", "Germany"), "Singapore": ("702", "Singapore"), "Israel": ("376", "Israel"),
    "Australia": ("036", "Australia"), "Japan": ("392", "Japan"), "Switzerland": ("756", "Switzerland"),
    "Netherlands": ("528", "Netherlands"), "Saudi Arabia": ("682", "Saudi Arabia"), "Finland": ("246", "Finland"),
    "United Arab Emirates": ("784", "United Arab Emirates"), "Czechia": ("203", "Czechia"),
    "Sweden": ("752", "Sweden"), "India": ("356", "India"), "Taiwan": ("158", "Taiwan"),
    "Belgium": ("056", "Belgium"), "Denmark": ("208", "Denmark"), "Poland": ("616", "Poland"),
    "Spain": ("724", "Spain"), "Austria": ("040", "Austria"), "Norway": ("578", "Norway"),
    "Russia": ("643", "Russia"), "Malaysia": ("458", "Malaysia"), "Argentina": ("032", "Argentina"),
    "Iran (Islamic Republic of)": ("364", "Iran"), "Ireland": ("372", "Ireland"), "Italy": ("380", "Italy"),
}
SKIP = {"Multinational"}
# Countries too small to appear in the 110m map get a clickable dot at [lon, lat].
DOTS = {"702": [103.82, 1.35]}


def main():
    rows = []
    unknown = collections.Counter()
    with open(CSV_PATH, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["Publication date"]
            if not d[:4].isdigit() or int(d[:4]) < FIRST_YEAR:
                continue
            orgs, countries = split(r["Organization"]), split(r["Country (of organization)"])
            for c in countries:
                if c not in ISO and c not in SKIP:
                    unknown[c] += 1
            if len(orgs) == len(countries):
                pairs = list(zip(orgs, countries))
            elif len(set(countries)) == 1:
                pairs = [(o, countries[0]) for o in orgs]
            else:
                pairs = []
            rows.append({"year": int(d[:4]), "date": d,
                         "ids": {ISO[c][0] for c in countries if c in ISO},
                         "pairs": [(org_name(o), ISO[c][0]) for o, c in pairs if c in ISO]})
    if unknown:
        sys.exit(f"Add these countries to ISO: {dict(unknown)}")

    # each lab -> the country it is listed under most often
    votes = collections.defaultdict(collections.Counter)
    for m in rows:
        for lab, cid in m["pairs"]:
            votes[lab][cid] += 1
    lab_home = {lab: min(v.items(), key=lambda kv: (-kv[1], kv[0]))[0] for lab, v in votes.items()}  # ties: lowest id, so rebuilds match

    last_year = max(m["year"] for m in rows)
    years = list(range(FIRST_YEAR, last_year + 1))
    names = {cid: name for cid, name in ISO.values()}
    out = {}
    for cid, name in sorted(names.items()):
        ms = [m for m in rows if cid in m["ids"]]
        if not ms:
            continue
        per_year = collections.Counter(m["year"] for m in ms)
        labs = collections.Counter(lab for m in ms for lab in {l for l, c in m["pairs"] if c == cid and lab_home.get(l) == cid})
        out[cid] = {
            "name": name, "n": len(ms), "recent": sum(m["year"] >= 2024 for m in ms),
            "first": min(m["year"] for m in ms), "last": max(m["year"] for m in ms),
            "labs": sorted(labs.items(), key=lambda kv: (-kv[1], kv[0]))[:5],  # ties by name, so rebuilds match
            "labCount": len(labs),
            "years": [per_year.get(y, 0) for y in years],
        }
        if cid in DOTS:
            out[cid]["dot"] = DOTS[cid]
    data = {"source": SOURCE, "firstYear": FIRST_YEAR, "total": len(rows),
            "totalRecent": sum(m["year"] >= 2024 for m in rows), "countries": out}
    OUT_PATH.write_text("// Auto-generated by scripts/build_country_index.py - do not edit by hand.\n"
                        "window.COUNTRY_INDEX = " + json.dumps(data) + ";\n")
    print(len(out), "countries;", len(rows), "models; written to", OUT_PATH.relative_to(REPO))


if __name__ == "__main__":
    main()

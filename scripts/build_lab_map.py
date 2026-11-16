"""Build data/lab_map.js (the "Where AI comes from" layer on map.html) from data/lab_locations.csv.

Run from anywhere:  python scripts/build_lab_map.py

Epoch's dataset only says which COUNTRY each lab is in, so lab locations are kept by hand in
data/lab_locations.csv, one row per lab, each with its own source:

    lab, country, models, milestones, city, region, lat, lon, source, note

- Running this script adds any missing rows for the labs that matter most (every lab behind a
  milestone model, the 30 busiest US labs and the 30 busiest Chinese labs) and refreshes the
  `models` / `milestones` columns. It never changes city, region, lat, lon, source or note.
- A lab is put on the map only if its row has lat, lon AND source filled in.
- Rows the script fills in itself are only the ones where the lab's own name in the Epoch data
  names its city (for example "Shanghai AI Lab" or "UC Berkeley"); their source says so. The
  lat/lon given for those are the city's centre, rounded to 2 decimals.
- Milestone models are read from MILESTONES in story/js/hero_dots.js, so the map always uses the
  same picks as the story.
- Lab names: a model's organizations are matched to rows by their exact Epoch name first, then by
  the merged lab name used in the rest of the project (Google Brain -> Google, ...). That way
  DeepMind (listed in the UK by Epoch) can have its own row instead of inheriting Google's.
"""
import collections
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_who_builds_data import CSV_PATH, FIRST_YEAR, LAB_COUNTRY_OVERRIDE, org_name, split  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
SHEET = REPO / "data" / "lab_locations.csv"
OUT_PATH = REPO / "data" / "lab_map.js"
HERO = REPO / "story" / "js" / "hero_dots.js"
COLS = ["lab", "country", "models", "milestones", "city", "region", "lat", "lon", "source", "note"]
TOP_N = 30
NAME_SOURCE = "Lab name in Epoch AI's Notable AI Models data"

# Cities named in a lab's own Epoch name -> (city, region, lat, lon). Only names that spell out a
# city count; state or province names (University of Washington, Zhejiang University) do not.
NAMED_CITIES = [
    (r"UC\) Berkeley|Lawrence Berkeley", ("Berkeley", "California", 37.87, -122.27)),
    (r"California San Diego", ("San Diego", "California", 32.72, -117.16)),
    (r"Los Angeles", ("Los Angeles", "California", 34.05, -118.24)),
    (r"UC Irvine", ("Irvine", "California", 33.68, -117.83)),
    (r"New York University", ("New York", "New York", 40.71, -74.01)),
    (r"at Chicago|University of Chicago", ("Chicago", "Illinois", 41.88, -87.63)),
    (r"Urbana-Champaign", ("Urbana-Champaign", "Illinois", 40.11, -88.21)),
    (r"Wisconsin Madison", ("Madison", "Wisconsin", 43.07, -89.40)),
    (r"Texas at Austin|UT Austin", ("Austin", "Texas", 30.27, -97.74)),
    (r"Texas at Houston", ("Houston", "Texas", 29.76, -95.37)),
    (r"University of Pittsburgh", ("Pittsburgh", "Pennsylvania", 40.44, -79.99)),
    (r"in St Louis", ("St. Louis", "Missouri", 38.63, -90.20)),
    (r"University at Buffalo", ("Buffalo", "New York", 42.89, -78.88)),
    (r"Oak Ridge", ("Oak Ridge", "Tennessee", 36.01, -84.27)),
    (r"Massachusetts Lowell", ("Lowell", "Massachusetts", 42.63, -71.32)),
    (r"Shanghai", ("Shanghai", "Shanghai", 31.23, 121.47)),
    (r"Beijing|Peking University", ("Beijing", "Beijing", 39.90, 116.40)),
    (r"Hong Kong|HKUST", ("Hong Kong", "Hong Kong", 22.32, 114.17)),
    (r"Shenzhen", ("Shenzhen", "Guangdong", 22.54, 114.06)),
    (r"Nanjing", ("Nanjing", "Jiangsu", 32.06, 118.80)),
    (r"Wuhan", ("Wuhan", "Hubei", 30.59, 114.31)),
    (r"Chongqing", ("Chongqing", "Chongqing", 29.56, 106.55)),
    (r"Tianjin", ("Tianjin", "Tianjin", 39.34, 117.36)),
    (r"Harbin", ("Harbin", "Heilongjiang", 45.80, 126.53)),
    (r"Xi’an|Xi'an", ("Xi'an", "Shaanxi", 34.34, 108.94)),
    (r"Dezhou", ("Dezhou", "Shandong", 37.44, 116.36)),
    (r"University of Toronto", ("Toronto", "Ontario", 43.65, -79.38)),
    (r"University of Montreal", ("Montreal", "Quebec", 45.50, -73.57)),
    (r"University of Munich", ("Munich", "Bavaria", 48.14, 11.58)),
    (r"Heidelberg University", ("Heidelberg", "Baden-Württemberg", 49.40, 8.67)),
]
COUNTRY_GROUP = {"United States of America": "US", "United States": "US", "China": "China", "Hong Kong": "China"}


def milestones():
    """[(model name, short label, why)] from the story's MILESTONES list."""
    src = HERO.read_text(encoding="utf-8")
    block = src[src.index("const MILESTONES = ["):src.index("];", src.index("const MILESTONES = ["))]
    rows = re.findall(r'name: "((?:[^"\\]|\\.)*)", label: "((?:[^"\\]|\\.)*)", why: "((?:[^"\\]|\\.)*)"', block)
    dec = lambda s: json.loads('"' + s + '"')
    return [tuple(dec(x) for x in r) for r in rows]


def load_models():
    out = []
    with open(CSV_PATH, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["Publication date"]
            if not d[:4].isdigit() or int(d[:4]) < FIRST_YEAR:
                continue
            orgs, countries = split(r["Organization"]), split(r["Country (of organization)"])
            if len(orgs) == len(countries):
                cmap = dict(zip(orgs, countries))
            elif len(set(countries)) == 1:
                cmap = {o: countries[0] for o in orgs}
            else:
                cmap = {}
            out.append({"name": r["Model"], "date": d, "year": int(d[:4]), "orgs": orgs, "country_of": cmap})
    return out


def main():
    models = load_models()
    ms = milestones()
    ms_by = {m[0]: m for m in ms}
    missing = [m[0] for m in ms if m[0] not in {x["name"] for x in models}]
    if missing:
        sys.exit(f"Milestone names not found in the Epoch data: {missing}")

    # lab credits by merged name, with the lab's most common country
    credits, lab_cc = collections.Counter(), collections.defaultdict(collections.Counter)
    for m in models:
        for o in m["orgs"]:
            credits[org_name(o)] += 1
            if o in m["country_of"]:
                lab_cc[org_name(o)][m["country_of"][o]] += 1
                lab_cc[o][m["country_of"][o]] += 1
    # labs Epoch's org/country lists can't pair use the same hand-set countries as who_builds.js
    override = {"US": "United States of America", "China": "China"}
    country = lambda lab: (lab_cc[lab].most_common(1)[0][0] if lab_cc[lab]
                           else override.get(LAB_COUNTRY_OVERRIDE.get(lab), ""))

    # which rows the sheet needs
    want = []
    for m in models:
        if m["name"] in ms_by:
            want += m["orgs"]                       # exact Epoch names for milestone labs
    for grp in ("US", "China"):
        top = [l for l, _ in credits.most_common() if COUNTRY_GROUP.get(country(l)) == grp][:TOP_N]
        want += top
    for l in credits:                               # any other lab whose name spells out its city
        if any(re.search(p, l) for p, _ in NAMED_CITIES):
            want.append(l)
    want = list(dict.fromkeys(want))

    # read the sheet (keeping everything people typed), add missing rows, refresh counts
    rows = {}
    if SHEET.exists():
        with open(SHEET, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rows[r["lab"]] = {c: r.get(c, "") for c in COLS}
    for lab in want:
        if lab not in rows:
            rows[lab] = {c: "" for c in COLS}
            rows[lab]["lab"] = lab
            for pat, (city, region, lat, lon) in NAMED_CITIES:
                if re.search(pat, lab):
                    rows[lab].update(city=city, region=region, lat=lat, lon=lon, source=NAME_SOURCE,
                                     note="lat/lon = city centre")
                    break

    def placed(lab):
        r = rows.get(lab)
        return r if r and r["lat"] and r["lon"] and r["source"].strip() else None

    def row_for(org):  # exact Epoch name first, then the merged lab name
        return org if org in rows else org_name(org) if org_name(org) in rows else None

    ms_labs = collections.defaultdict(list)
    for m in models:
        if m["name"] in ms_by:
            for o in m["orgs"]:
                if row_for(o):
                    ms_labs[row_for(o)].append(ms_by[m["name"]][1])
    for lab, r in rows.items():
        r["country"] = country(lab) or r["country"]
        r["models"] = sum(any(row_for(o) == lab for o in m["orgs"]) for m in models)  # models this row would place
        r["milestones"] = "; ".join(ms_labs.get(lab, []))

    order = sorted(rows.values(), key=lambda r: (not r["milestones"], -int(r["models"] or 0), r["lab"]))
    with open(SHEET, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(order)

    # places for the map: one per placed row, with every model credited to it
    places = {}
    for m in models:
        for o in m["orgs"]:
            lab = row_for(o)
            r = placed(lab) if lab else None
            if not r:
                continue
            p = places.setdefault(lab, {
                "lab": lab, "country": COUNTRY_GROUP.get(r["country"], "Other"), "countryName": r["country"],
                "city": r["city"], "region": r["region"], "lat": float(r["lat"]), "lon": float(r["lon"]),
                "source": r["source"].strip(), "fromName": r["source"].strip() == NAME_SOURCE, "models": [], "ms": []})
            if m["name"] not in {x[0] for x in p["models"]}:
                p["models"].append([m["name"], m["year"]])
                if m["name"] in ms_by:
                    p["ms"].append(m["name"])

    # coverage: how many models / milestones have at least one placed lab
    def is_placed(m):
        return any(row_for(o) and placed(row_for(o)) for o in m["orgs"])

    def group(m):
        g = {COUNTRY_GROUP.get(c, "Other") for c in m["country_of"].values()}
        return "US" if g == {"US"} else "China" if g == {"China"} else "mixed"

    cov = {}
    for g in ("US", "China"):
        gm = [m for m in models if group(m) == g]
        cov[g] = [sum(map(is_placed, gm)), len(gm)]
    ms_out = []
    for name, label, why in ms:
        m = next(x for x in models if x["name"] == name)
        labs = [row_for(o) or o for o in m["orgs"]]
        ms_out.append({"name": name, "label": label, "why": why, "year": m["year"], "labs": list(dict.fromkeys(labs)),
                       "placed": [l for l in dict.fromkeys(labs) if placed(l)]})

    data = {"places": sorted(places.values(), key=lambda p: -len(p["models"])), "milestones": ms_out,
            "coverage": cov, "nameSource": NAME_SOURCE}
    OUT_PATH.write_text("// Auto-generated by scripts/build_lab_map.py from data/lab_locations.csv - do not edit by hand.\n"
                        "window.LAB_MAP = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    need = sum(1 for r in rows.values() if not placed(r["lab"]))
    print(f"{len(rows)} rows in {SHEET.relative_to(REPO)} ({need} still need a sourced location); "
          f"{len(places)} labs on the map; milestones placed: {sum(bool(m['placed']) for m in ms_out)} of {len(ms_out)}; "
          f"models placed: US {cov['US'][0]}/{cov['US'][1]}, China {cov['China'][0]}/{cov['China'][1]}")


if __name__ == "__main__":
    main()

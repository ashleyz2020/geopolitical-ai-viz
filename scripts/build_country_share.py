"""Build country-share/data/country_share.js: share of notable AI models by country, per year.

Run from anywhere:  python scripts/build_country_share.py

Uses the same CSV and the same per-model country rule as build_who_builds_data.py:
each model is counted once, in exactly one group
    "US + China"  developers include a US org and a Chinese org (Hong Kong counts as China)
    "US"          a US org and no Chinese org
    "China"       a Chinese org and no US org
    "Other"       neither
so the four shares of a year always add up to 100%.

It also pulls the US export-control events from Ashley's event list (data/events.csv),
so the chart can mark them on the same time axis as the chip policy view, with Nvidia's
5-day reaction to each one computed the same way as Prototype A (close 4 trading days
after the event day divided by the close before it, minus 1).
"""
import bisect
import csv
import datetime
import json
import pathlib

from build_who_builds_data import REPO, SOURCE, load_models

OUT_PATH = REPO / "country-share" / "data" / "country_share.js"
EVENTS_CSV = REPO / "data" / "events.csv"
NVDA_CSV = REPO / "data" / "prices" / "NVDA.csv"
GROUPS = ["US", "US + China", "China", "Other"]
CONTROLS = "2022-10-07"  # BIS advanced-computing and semiconductor rule


def shift_years(iso, years):
    d = datetime.date.fromisoformat(iso)
    return d.replace(year=d.year + years).isoformat()


def nvda_5day():
    with open(NVDA_CSV, encoding="utf-8") as f:
        prices = [(r["date"], float(r["close"])) for r in csv.DictReader(f)]
    dates = [d for d, _ in prices]

    def reaction(day):
        i = bisect.bisect_left(dates, day)  # first trading day on or after the event
        if i == 0 or i + 4 >= len(prices):
            return None
        return round(prices[i + 4][1] / prices[i - 1][1] - 1, 4)
    return reaction


def counts(models):
    row = {g: 0 for g in GROUPS}
    for m in models:
        row[m["country"]] += 1
    row["total"] = len(models)
    return row


def main():
    models = load_models()
    last = max(m["date"] for m in models)
    years = []
    for y in range(min(m["year"] for m in models), int(last[:4]) + 1):
        row = counts([m for m in models if m["year"] == y])
        row["year"] = y
        row["partial"] = y == int(last[:4])
        years.append(row)

    # two-year windows around the October 7, 2022 controls (the last one stops at the data's end)
    before = shift_years(CONTROLS, -2)
    after1 = shift_years(CONTROLS, 2)
    spans = [("2 years before", before, CONTROLS), ("2 years after", CONTROLS, after1),
             ("the 2 years after that", after1, None)]
    windows = []
    for label, lo, hi in spans:
        ms = [m for m in models if m["date"] >= lo and (hi is None or m["date"] < hi)]
        w = counts(ms)
        w.update(label=label, start=lo, end=hi or last)
        windows.append(w)

    reaction = nvda_5day()
    events = []
    with open(EVENTS_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["category"] == "US Export Control" and r["date"] >= "2012-01-01":
                events.append({"date": r["date"], "event": r["event"], "description": r["description"],
                               "nvda5": reaction(r["date"])})

    out = {"years": years, "windows": windows, "events": events, "controls": CONTROLS,
           "groups": GROUPS, "lastDate": last, "source": SOURCE,
           "eventSource": "Team event list (data/events.csv), category US Export Control"}
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("window.COUNTRY_SHARE = " + json.dumps(out, indent=1) + ";\n")
    for w in windows:
        print(f"{w['label']:>24}: China {w['China']}/{w['total']} = {w['China'] / w['total']:.0%}")
    print(len(years), "years,", len(events), "export-control events ->", OUT_PATH.relative_to(REPO))


if __name__ == "__main__":
    main()

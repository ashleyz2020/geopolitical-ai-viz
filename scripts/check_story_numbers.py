"""Recompute every number the story page states, straight from the CSVs, and fail if one is off.

Run from anywhere:  python scripts/check_story_numbers.py
If the data is refreshed, run this and update story/index.html wherever a line says FAIL.
"""
import bisect
import collections
import csv
import statistics
import sys

from build_who_builds_data import CSV_PATH, REPO, lab_countries, load_models

M = load_models()
fails = 0


def check(claim, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(("ok  " if ok else "FAIL"), claim, "->", got, "" if ok else f"(page says {want})")


def years(a, b):
    return [m for m in M if a <= m["year"] <= b]


def share(part, whole):
    return f"{round(100 * part / whole)}% ({part} of {whole})"


def n(ms, **kw):
    return sum(all(m[k] == v for k, v in kw.items()) for m in ms)


def labs(ms):
    return collections.Counter(o for m in ms for o in m["orgs"]).most_common()


check("models in the data, 2012 on", len(M), 931)
check("last publication date", max(m["date"] for m in M), "2026-09-30")

# Hero
check("Hero: models in 2012 and 2023", (len(years(2012, 2012)), len(years(2023, 2023))), (13, 119))
check("Hero: companies alone in 2014", n(years(2014, 2014), sector="Industry only"), 5)
check("Hero: 2026 Chinese and US models", (n(years(2026, 2026), country="China"), n(years(2026, 2026), country="US")), (29, 49))

# Frame 1
y14, y26 = years(2014, 2014), years(2026, 2026)
check("Frame 1: academia-only models in 2014", f"{n(y14, sector='Academia only')} of {len(y14)}", "21 of 33")
check("Frame 1: academia-only models in 2026", f"{n(y26, sector='Academia only')} of {len(y26)}", "0 of 84")
SECTORS = ["Academia only", "Academia + Industry", "Industry only", "Other"]
check("Frame 1 chart: 2014 bar (universities alone, university + company, companies alone, other)",
      [n(y14, sector=s) for s in SECTORS], [21, 6, 5, 1])
check("Frame 1 chart: 2026 bar (universities alone, university + company, companies alone, other)",
      [n(y26, sector=s) for s in SECTORS], [0, 1, 82, 1])

# Frame 2
a, b = years(2012, 2016), years(2024, 2026)
check("Frame 2: academia only 2012-2016", share(n(a, sector="Academia only"), len(a)), "46% (66 of 143)")
check("Frame 2: academia only 2024-2026", share(n(b, sector="Academia only"), len(b)), "2% (5 of 289)")
check("Frame 2: industry only 2012-2016", share(n(a, sector="Industry only"), len(a)), "34% (49 of 143)")
check("Frame 2: industry only 2024-2026", share(n(b, sector="Industry only"), len(b)), "90% (261 of 289)")

# Frame 3 (Amy's numbers, checked against the same CSV)
with open(CSV_PATH, encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if r["Publication date"][:4].isdigit() and int(r["Publication date"][:4]) >= 2012]
cost = {}
for r in rows:
    try:
        v = float(r["Training compute cost (2023 USD)"])
    except ValueError:
        continue
    y = int(r["Publication date"][:4])
    if v > cost.get(y, (0, ""))[0]:
        cost[y] = (v, r["Model"])
check("Frame 3: most expensive run 2020", (round(cost[2020][0] / 1e6), cost[2020][1]), (2, "GPT-3 175B (davinci)"))
check("Frame 3: most expensive run 2025", (round(cost[2025][0] / 1e6), cost[2025][1]), (388, "Grok 4"))
with_cost = sum(1 for r in rows if r["Training compute cost (2023 USD)"].strip())
check("Frame 3: about 1 in 5 models has a cost", round(len(rows) / with_cost), 5)

# Frame 4
check("Frame 4: labs in 2023", len(labs(years(2023, 2023))), 119)
y25 = years(2025, 2025)
top5 = [o for o, _ in labs(y25)[:5]]
check("Frame 4: labs in 2025", len(labs(y25)), 43)
check("Frame 4: top 5 labs in 2025", top5, ["OpenAI", "Google", "Alibaba", "Anthropic", "xAI"])
check("Frame 4: 2025 models with a top-5 lab", f"{sum(any(o in top5 for o in m['orgs']) for m in y25)} of {len(y25)}", "59 of 107")

# Frame 5
check("Frame 5: US 2012-2016", share(n(a, country="US"), len(a)), "59% (85 of 143)")
check("Frame 5: China 2012-2016", share(n(a, country="China"), len(a)), "8% (11 of 143)")
check("Frame 5: US 2024-2026", share(n(b, country="US"), len(b)), "57% (166 of 289)")
check("Frame 5: China 2024-2026", share(n(b, country="China"), len(b)), "32% (92 of 289)")
check("Frame 5: US or China or both, 2012-2016", round(100 * (len(a) - n(a, country="Other")) / len(a)), 71)
check("Frame 5: US or China or both, 2024-2026", share(len(b) - n(b, country="Other"), len(b)), "91% (262 of 289)")
check("Frame 5: China under 15% every year before 2021",
      all(n(years(y, y), country="China") / len(years(y, y)) < 0.15 for y in range(2012, 2021)), True)
check("Frame 5: China 2026", share(n(y26, country="China"), len(y26)), "35% (29 of 84)")
for lo, hi, want in [("2020-10-07", "2022-10-07", "13% (21 of 159)"), ("2022-10-07", "2024-10-07", "22% (47 of 211)"),
                     ("2024-10-07", "9999", "32% (71 of 222)")]:
    w = [m for m in M if lo <= m["date"] < hi]
    check(f"Frame 5: China {lo} to {hi}", share(n(w, country="China"), len(w)), want)

# Frame 6 (Ashley's numbers): Nvidia 5-day reaction to US export-control events
with open(REPO / "data" / "prices" / "NVDA.csv", encoding="utf-8") as f:
    px = [(r["date"], float(r["close"])) for r in csv.DictReader(f)]
dates = [d for d, _ in px]
with open(REPO / "data" / "events.csv", encoding="utf-8") as f:
    ev = [r["date"] for r in csv.DictReader(f) if r["category"] == "US Export Control"]
re5 = []
for d in ev:
    i = bisect.bisect_left(dates, d)
    re5.append(px[i + 4][1] / px[i - 1][1] - 1)
check("Frame 6: export-control events", len(re5), 22)
check("Frame 6: range and median of 5-day moves",
      (round(100 * min(re5)), round(100 * max(re5)), round(100 * statistics.median(re5))), (-11, 10, -2))

# Frame 7
c = labs(b)
check("Frame 7: three most active labs 2024-2026", c[:3], [("OpenAI", 50), ("Google", 32), ("Alibaba", 27)])
check("Frame 7 chart: labs and lab credits 2024-2026", (len(c), sum(k for _, k in c)), (89, 345))
home = lab_countries(M)
by_home = {g: (sum(home[o] == g for o, _ in c), sum(k for o, k in c if home[o] == g)) for g in ("US", "China", "Other")}
check("Frame 7 chart: (labs, lab credits) by home country", by_home,
      {"US": (41, 201), "China": (27, 108), "Other": (21, 36)})

print("all numbers match" if not fails else f"{fails} number(s) to fix")
sys.exit(1 if fails else 0)

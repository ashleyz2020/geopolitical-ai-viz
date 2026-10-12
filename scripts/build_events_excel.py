"""Build data/us_china_ai_chip_events.xlsx and data/events.csv from events_data.py."""
import csv
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from events_data import EVENTS

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

rows = sorted(EVENTS, key=lambda e: e[0])

# CSV (machine-readable, ISO dates)
with open(DATA / "events.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "event", "category", "description", "source", "companies"])
    w.writerows(rows)

# Excel (human-readable, M/D/YYYY dates)
wb = Workbook()
ws = wb.active
ws.title = "Events"
headers = ["Date", "Event Name", "Category", "Description", "Source", "Related Companies"]
ws.append(headers)
hdr_font = Font(name="Arial", bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", fgColor="1F3A5F")
for c in ws[1]:
    c.font, c.fill = hdr_font, hdr_fill
    c.alignment = Alignment(vertical="center")

body = Font(name="Arial", size=10)
NAMES = {"NVDA": "Nvidia", "TSM": "TSMC", "GOOGL": "Google", "AMD": "AMD"}
for d, name, cat, desc, src, rel in rows:
    ws.append([datetime.strptime(d, "%Y-%m-%d"), name, cat, desc, src, ", ".join(NAMES.get(t, t) for t in rel.split())])
for r in ws.iter_rows(min_row=2):
    for c in r:
        c.font = body
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r[0].number_format = "m/d/yyyy"

for i, wdt in enumerate([12, 38, 22, 70, 40, 26], 1):
    ws.column_dimensions[get_column_letter(i)].width = wdt
ws.freeze_panes = "A2"
ws.auto_filter.ref = ws.dimensions

note = wb.create_sheet("About")
note["A1"] = "US-China AI/Chip Policy & AI-Chip Stock Event Timeline"
note["A1"].font = Font(name="Arial", bold=True, size=12)
lines = [
    f"{len(rows)} events, {rows[0][0]} to {rows[-1][0]}.",
    "Dates = day the event occurred or was first publicly reported (US Eastern).",
    "Sources: Reuters, Bloomberg, NYT, FT, CNBC, and official BIS / USTR / MOFCOM / SAMR / company releases (see Source column).",
    "Descriptions are 20-30 word summaries written for this project, not quotations.",
    "Related Companies = the tickers an event most directly affects (macro events list all four).",
    "Edit scripts/events_data.py and re-run scripts/build_events_excel.py to regenerate.",
]
for i, t in enumerate(lines, 3):
    note.cell(row=i, column=1, value=t).font = Font(name="Arial", size=10)
note.column_dimensions["A"].width = 110

wb.save(DATA / "us_china_ai_chip_events.xlsx")
print(f"Wrote {len(rows)} events")

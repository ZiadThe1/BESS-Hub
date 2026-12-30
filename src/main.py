import json, datetime as dt
from pathlib import Path
from docx import Document
from openpyxl import Workbook
from collect import collect
from extract import extract
from dedupe import merge

ROOT = Path(__file__).resolve().parent.parent / "docs"
COLS = ["date_added", "type", "region", "country", "developer", "offtaker", "project_name", "mw", "mwh",
        "duration_hrs", "grid_zone", "revenue_model", "status", "capex", "auction_name", "award_price", "battery_supplier", "chemistry", "integrator", "pcs_supplier", "modeling_constraints", "source_url"]

def load(name):
    path = ROOT / "data" / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

def save(name, value):
    (ROOT / "data" / name).write_text(json.dumps(value, indent=1, ensure_ascii=False), encoding="utf-8")

def excel(rows):
    wb = Workbook(); ws = wb.active; ws.title = "Projects"
    ws.append(COLS)
    for r in rows:
        ws.append([r.get(c) for c in COLS])
        for cell in ws[ws.max_row]:
            if cell.data_type == "f":
                cell.data_type = "s"
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        ws.column_dimensions[cell.column_letter].width = 18
    wb.save(ROOT / "files" / "BESS_Tracker.xlsx")

def word(new, today):
    doc = Document()
    doc.add_heading(f"BESS update, {today}", 0)
    for p in new:
        doc.add_heading(p["project_name"] or p["headline"], 2)
        doc.add_paragraph("\n".join(f"{c.replace('_', ' ')}: {p[c]}" for c in COLS[1:] if p.get(c) is not None))
    doc.save(ROOT / "files" / "BESS_Brief_latest.docx")

def main():
    today = dt.date.today().isoformat()
    seen = set(load("seen.json"))
    items = [i for i in collect() if i["title"] not in seen]
    if not items:
        return print("No new articles.")
    for n, item in enumerate(items):
        item["id"] = n
    found, done = extract(items)
    for p in found:
        p["date_added"] = today
    rows = merge(load("projects.json"))
    old = len(rows)
    rows = merge(rows + found)
    new = rows[old:]
    save("projects.json", rows)
    save("seen.json", sorted(seen | {i["title"] for i in done}))
    excel(rows)
    if new:
        word(new, today)
    print(f"{len(items)} new articles, {len(new)} new projects, {len(rows)} total")

if __name__ == "__main__":
    main()

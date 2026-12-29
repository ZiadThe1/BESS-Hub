import json, re, datetime as dt
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from collect import collect
from extract import extract

ROOT = Path(__file__).resolve().parent.parent / "docs"
COLS = ["date_added", "region", "country", "developer", "project_name", "mw", "mwh",
        "duration_hrs", "grid_zone", "revenue_model", "status",
        "modeling_constraints", "source_url"]

def key(p):
    name = p.get("project_name") or f"{p.get('country')}{p.get('mw')}{p.get('mwh')}"
    if not (p.get("project_name") or p.get("developer")):
        name = p["headline"]
    return re.sub(r"\W+", "", f"{name}{p.get('developer') or ''}".lower())

def excel(rows):
    wb = Workbook(); ws = wb.active; ws.title = "Projects"
    ws.append(COLS)
    for r in rows:
        ws.append([r.get(c) for c in COLS])
        for cell in ws[ws.max_row]:
            if cell.data_type == "f":
                cell.data_type = "s"  # block formula injection
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="0B2545")
        ws.column_dimensions[cell.column_letter].width = 18
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    wb.save(ROOT / "files" / "BESS_Tracker.xlsx")

def word(new, today):
    doc = Document()
    doc.styles["Normal"].font.size = Pt(10)
    doc.add_heading(f"Global BESS Brief, {today}", 0)
    doc.add_paragraph(f"{len(new)} new projects. AI-extracted from news summaries; "
                      "verify against the source before use.")
    for region in sorted({p["region"] for p in new}):
        h = doc.add_heading(region, 1)
        h.runs[0].font.color.rgb = RGBColor(0x0B, 0x25, 0x45)
        for p in (x for x in new if x["region"] == region):
            doc.add_heading(p["project_name"] or p["headline"], 2)
            table = doc.add_table(rows=0, cols=2, style="Light Grid Accent 1")
            for c in COLS[2:-1]:
                if p.get(c) is not None:
                    a, b = table.add_row().cells
                    a.text, b.text = c.replace("_", " "), str(p[c])
            doc.add_paragraph("Source: " + p["source_url"])
    doc.save(ROOT / "files" / "BESS_Brief_latest.docx")

def main():
    today = dt.date.today().isoformat()
    path = ROOT / "data" / "projects.json"
    rows = json.loads(path.read_text())
    seen = {key(p) for p in rows}
    items = collect()
    if not items:
        raise SystemExit("No news collected from any feed.")
    new = []
    for p in extract(items):
        if key(p) not in seen:
            seen.add(key(p)); p["date_added"] = today; new.append(p)
    rows += new
    path.write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    excel(rows); word(new, today)
    print(f"{len(items)} articles, {len(new)} new projects, {len(rows)} total")

if __name__ == "__main__":
    main()

"""Clean and merge project records. Run directly for a one-time cleanup."""
import json, re, shutil
from pathlib import Path

REGIONS = {
 "Europe": "united kingdom,uk,germany,italy,spain,france,poland,romania,greece,bulgaria,netherlands,belgium,sweden,finland,norway,denmark,switzerland,austria,portugal,ireland,hungary,lithuania,latvia,estonia,czech republic",
 "North America": "united states,canada",
 "Latin America": "mexico,brazil,chile,argentina,colombia,peru,dominican republic,uruguay",
 "MENA": "saudi arabia,egypt,united arab emirates,uae,oman,jordan,morocco,israel,turkey,qatar,iraq,tunisia",
 "Sub-Saharan Africa": "south africa,kenya,nigeria,namibia,zambia,botswana,senegal",
 "South Asia": "india,pakistan,bangladesh,sri lanka,uzbekistan,kazakhstan",
 "East and Southeast Asia": "china,japan,south korea,taiwan,philippines,vietnam,indonesia,singapore,malaysia,thailand",
 "Oceania": "australia,new zealand",
}
REGION_OF = {c: r for r, names in REGIONS.items() for c in names.split(",")}

# One-time corrections for known bad entries, matched on headline text
FIXES = {
 "412.5 MWh German": {"country": "Germany", "project_name": "Thunder BESS"},
 "Thunder BESS": {"country": "Germany"},
 "Jurong Island": {"country": "Singapore"},
 "Ibaraki": {"country": "Japan"},
 "Merino Solar": {"country": "Australia", "project_name": "Merino"},
 "Buciumi": {"country": "Romania"},
 "Blind Creek": {"mw": None, "duration_hrs": None},
 "Edison and Zelestra": {"revenue_model": "Tolling"},
 "Floats": {"type": "Tender"},
}
SITES = {"Bayasol", "Santanasol", "Mirasol", "Peravia Solar I"}
GENERIC = {"energy", "power", "renewables", "renewable", "solar", "group", "the"}
FILLER = {"bess", "battery", "storage", "project", "solar", "hybrid", "farm"}

def words(text):
    return set(re.findall(r"\w+", (text or "").lower()))

ALIASES = {"usa": "United States", "us": "United States", "u.s.": "United States", "uk": "United Kingdom",
           "great britain": "United Kingdom", "england": "United Kingdom", "scotland": "United Kingdom",
           "uae": "United Arab Emirates", "ksa": "Saudi Arabia"}
SUFFIX = r"[,\s]+(ltd|limited|gmbh|inc|llc|plc|s\.?p\.?a\.?|s\.?a\.?|ag|group|holdings?)\.?$"
STATUS = [("m&a|acqui|sold", "M&A"), ("operat|commission", "Operational"), ("construct", "Construction"),
          ("financ", "Financed"), ("rtb|ready", "RTB"), ("permit|approv", "Permitted"), ("announc|plan", "Announced")]
REVENUE = [("macse", "MACSE"), ("toll", "Tolling"), ("capacity", "Capacity Market"), ("ppa", "PPA"),
           ("ancillary", "Ancillary services"), ("arbitrage", "Arbitrage"), ("merchant", "Merchant"), ("grant", "Grant")]

def canon(value, table):
    return next((label for pattern, label in table if re.search(pattern, value or "", re.I)), None)

def tidy(row):
    for key, value in row.items():
        if isinstance(value, str):
            row[key] = " ".join(value.split()) or None
            if (row[key] or "").lower() in {"unknown", "n/a", "null", "not reported", "none"}:
                row[key] = None
    country = row.get("country")
    if country:
        row["country"] = ALIASES.get(country.lower(), country)
    if row.get("developer"):
        row["developer"] = re.sub(SUFFIX, "", row["developer"], flags=re.I)
    row["status"] = canon(row.get("status"), STATUS)
    if row.get("revenue_model"):
        row["revenue_model"] = canon(row["revenue_model"], REVENUE) or row["revenue_model"]
    mw, mwh = row.get("mw"), row.get("mwh")
    if mw and mwh:
        hours = mwh / mw
        row["duration_hrs"] = round(hours, 1) if 0.25 <= hours <= 12 else None
    return row

def fix(row):
    row = tidy(dict(row))
    for text, change in FIXES.items():
        if text in row.get("headline", ""):
            row.update(change)
    row["type"] = row.get("type") or "Project"
    row["region"] = REGION_OF.get((row.get("country") or "").lower(), "Unassigned")
    return row

def name(p):
    return words(p.get("project_name")) - FILLER - words(p.get("developer"))

def same(a, b):
    countries = a.get("country"), b.get("country")
    if a["type"] != b["type"] or (all(countries) and countries[0] != countries[1]):
        return False
    if name(a) and name(a) == name(b):
        return True
    pairs = [(a[k], b[k]) for k in ("mw", "mwh") if a.get(k) and b.get(k)]
    if any(abs(x - y) > 0.02 * max(x, y) for x, y in pairs):
        return False
    shared = bool((words(a.get("developer")) - GENERIC) & (words(b.get("developer")) - GENERIC))
    if pairs:
        return all(countries) or shared
    unsized = any(not (p.get("mw") or p.get("mwh")) for p in (a, b))
    both_named = name(a) and name(b)
    return all(countries) and shared and unsized and not both_named

def merge(rows):
    out = []
    for row in map(fix, rows):
        # the four Dominican Republic sites are parts of the 552.4 MWh total
        if row.get("project_name") in SITES and "552.4" in row.get("headline", ""):
            continue
        match = next((p for p in out if same(p, row)), None)
        if match:
            match.update({k: v for k, v in row.items() if match.get(k) is None})
        else:
            out.append(row)
    spelling = {}
    for p in out:  # one spelling per developer
        if p.get("developer"):
            p["developer"] = spelling.setdefault(p["developer"].lower(), p["developer"])
    return out

if __name__ == "__main__":
    from main import excel
    path = Path(__file__).resolve().parent.parent / "docs/data/projects.json"
    shutil.copy(path, path.parent.parent.parent / "projects_backup.json")
    old = json.loads(path.read_text(encoding="utf-8"))
    rows = merge(old)
    path.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    excel(rows)
    print(f"{len(old)} entries before, {len(rows)} after")

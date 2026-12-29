import json, re
from pathlib import Path

GENERIC = {"energy", "power", "renewables", "renewable", "solar", "group", "the"}

def words(p):
    return set(re.findall(r"\w+", (p.get("developer") or "").lower())) - GENERIC

def same(a, b):
    countries = a.get("country"), b.get("country")
    if all(countries) and countries[0] != countries[1]:
        return False
    pairs = [(a[k], b[k]) for k in ("mw", "mwh") if a.get(k) and b.get(k)]
    if any(abs(x - y) > 0.02 * max(x, y) for x, y in pairs):
        return False
    shared_dev = bool(words(a) & words(b))
    if pairs:
        return all(countries) or shared_dev
    unsized = any(not (p.get("mw") or p.get("mwh")) for p in (a, b))
    return all(countries) and shared_dev and unsized

def merge(rows):
    out = []
    for row in rows:
        match = next((p for p in out if same(p, row)), None)
        if match:
            match.update({k: v for k, v in row.items() if match.get(k) is None})
        else:
            out.append(dict(row))
    return out

if __name__ == "__main__":
    from main import excel
    path = Path(__file__).resolve().parent.parent / "docs/data/projects.json"
    rows = merge(json.loads(path.read_text(encoding="utf-8")))
    path.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    excel(rows)
    print(len(rows), "projects after merging")

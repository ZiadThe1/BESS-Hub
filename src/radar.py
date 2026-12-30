"""Regulation and grid-code headlines. No AI, so no API quota used."""
import json
from pathlib import Path
from urllib.parse import quote_plus
import feedparser

TOPICS = {
    "Grid codes": '"grid-forming" OR "grid code" battery storage',
    "Capacity auctions": '"capacity auction" OR "capacity market" battery storage',
    "Ancillary and inertia": '"inertia market" OR "ancillary services" battery storage',
    "Tenders": 'tender "battery energy storage"',
    "Spreads and curtailment": 'curtailment OR "price spread" battery storage',
    "Cost reports": '"battery storage" (cost OR price) (BNEF OR NREL OR Ember OR IEA) survey',
    "Grid connection queues": '"interconnection queue" OR "grid connection queue" battery storage GW',
}

out, seen = [], set()
for topic, query in TOPICS.items():
    url = f"https://news.google.com/rss/search?q={quote_plus(query + ' when:14d')}&hl=en-US&gl=US&ceid=US:en"
    for e in feedparser.parse(url).entries[:15]:
        if e.title not in seen:
            seen.add(e.title)
            out.append({"topic": topic, "title": e.title, "url": e.link, "date": e.get("published", "")[:16]})

path = Path(__file__).resolve().parent.parent / "docs/data/news.json"
if out:
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(out), "radar headlines")

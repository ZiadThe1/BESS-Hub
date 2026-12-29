"""Deeper search: reads full articles, in several languages. Fills gaps in existing deals."""
import sys, datetime as dt
from urllib.parse import quote_plus, urlparse, parse_qs
import feedparser, trafilatura
from collect import TRADE_FEEDS
from extract import extract
from main import load, save, excel
from dedupe import merge

QUERIES = [
    "battery energy storage MWh project awarded", "BESS auction winners MWh",
    "battery storage tolling agreement MW", "battery supplier agreement GWh storage",
    "ERCOT battery storage project MWh", "Saudi Egypt battery storage MWh",
    "accumulo batterie MWh Italia", "Batteriespeicher MWh Projekt",
    "almacenamiento baterías MWh Chile", "armazenamento baterias leilão MWh",
]

def direct(link):
    return parse_qs(urlparse(link).query).get("url", [link])[0]

def candidates():
    urls = TRADE_FEEDS + [f"https://www.bing.com/news/search?q={quote_plus(q)}&format=rss" for q in QUERIES]
    for url in urls:
        entries = feedparser.parse(url).entries
        if not entries:
            print(f"WARNING: no entries from {url}")
        for e in entries[:15]:
            yield e.title, direct(e.link)

def main(max_batches=3, size=20):
    read = set(load("seen_deep.json"))
    batch_list, batch = [], []
    for title, url in candidates():
        if url in read or not url.startswith("http"):
            continue
        read_page = trafilatura.fetch_url(url)
        text = trafilatura.extract(read_page) if read_page else None
        if not text:
            continue
        read_key = url
        batch.append({"id": len(batch), "region": "Global", "title": title, "url": read_key, "summary": text[:3500]})
        if len(batch) == size:
            batch_list.append(batch)
            batch = []
        if len(batch_list) == max_batches:
            break
    if batch and len(batch_list) < max_batches:
        batch_list.append(batch)
    for items in batch_list:
        try:
            found, done = extract(items, size=size)
        except SystemExit as stop:
            print(stop)
            break
        for p in found:
            p["date_added"] = dt.date.today().isoformat()
        rows = merge(load("projects.json") + found)
        read |= {i["url"] for i in done}
        save("projects.json", rows)
        save("seen_deep.json", sorted(read))
        excel(rows)
        print(f"Read {len(done)} full articles, {len(rows)} projects in total")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)

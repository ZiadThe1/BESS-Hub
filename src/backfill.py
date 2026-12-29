"""Load the last 3 years, newest first. Safe to re-run: it continues where it stopped."""
import re, sys, time, datetime as dt
import feedparser
from collect import REGIONS, QUERIES, google_news
from extract import extract
from main import load, save, excel
from dedupe import merge

def history(months=36):
    end, items, titles = dt.date.today(), [], set()
    for _ in range(months):
        start = end - dt.timedelta(days=30)
        for q in QUERIES[:2]:
            for region, places in REGIONS.items():
                url = google_news(q.format(places)).replace("when%3A7d", quote(f"after:{start} before:{end}"))
                for e in feedparser.parse(url).entries[:40]:
                    # only headlines that state a size or an award are worth quota
                    if e.title in titles or not re.search(r"\d\s?[GM]Wh?\b|auction|tender|award|toll", e.title, re.I):
                        continue
                    titles.add(e.title)
                    day = time.strftime("%Y-%m-%d", e.published_parsed) if e.get("published_parsed") else None
                    items.append({"title": e.title, "url": e.link, "region": region, "date": day,
                                  "summary": re.sub(r"<[^>]+>", " ", e.get("summary", ""))[:500]})
        end = start
    return items

from urllib.parse import quote_plus as quote

def main(max_batches=8, size=60):
    seen = set(load("seen.json"))
    backlog = load("backlog.json")
    if not backlog:  # built once, then worked through over many runs
        backlog = history()
        save("backlog.json", backlog)
    todo = [i for i in backlog if i["title"] not in seen]
    print(f"{len(todo)} articles left to read")
    for n in range(min(max_batches, -(-len(todo) // size))):
        batch = todo[n * size:(n + 1) * size]
        for i, item in enumerate(batch):
            item["id"] = i
        try:
            found, done = extract(batch, size=size)
        except SystemExit as stop:
            print(stop, "Run again tomorrow.")
            break
        dates = {i["url"]: i["date"] for i in batch}
        for p in found:
            p["announced"] = dates.get(p["source_url"])
            p["date_added"] = p["announced"] or dt.date.today().isoformat()
        rows = merge(load("projects.json") + found)
        seen |= {i["title"] for i in done}
        save("projects.json", rows)
        save("seen.json", sorted(seen))
        excel(rows)
        print(f"Batch {n + 1}: {len(rows)} projects in total")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)

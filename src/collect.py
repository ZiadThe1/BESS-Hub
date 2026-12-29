"""Collect the last 7 days of BESS headlines from RSS."""
import re, time, calendar
from urllib.parse import quote_plus
import feedparser

REGIONS = {
    "EU/UK": "Europe OR UK OR Germany OR Italy OR Spain OR Poland",
    "South America": "Brazil OR Chile OR Argentina OR Colombia OR Peru",
    "US": '"United States" OR Texas OR California OR Arizona',
    "Australia": "Australia",
    "MENA": '"Saudi Arabia" OR Egypt OR UAE OR Oman OR Jordan OR Morocco',
    "India/APAC": "India OR Japan OR Philippines OR Korea OR Vietnam",
}
TRADE_FEEDS = ["https://www.energy-storage.news/feed/"]

def google_news(places):
    q = f'("battery storage" OR BESS) ({places}) when:7d'
    return f"https://news.google.com/rss/search?q={quote_plus(q)}&hl=en-US&gl=US&ceid=US:en"

def collect(per_feed=30):
    feeds = [(r, google_news(p)) for r, p in REGIONS.items()]
    feeds += [("Global", u) for u in TRADE_FEEDS]
    cutoff, seen, items = time.time() - 7 * 86400, set(), []
    for region, url in feeds:
        parsed = feedparser.parse(url)
        if not parsed.entries:
            print(f"WARNING: no entries from {url}")
        for e in parsed.entries[:per_feed]:
            stamp = e.get("published_parsed")
            if stamp and calendar.timegm(stamp) < cutoff:
                continue
            key = re.sub(r"\W+", "", e.title.lower())[:80]
            if key in seen:
                continue
            seen.add(key)
            summary = re.sub(r"<[^>]+>", " ", e.get("summary", ""))[:600]
            items.append({"id": len(items), "region": region, "title": e.title,
                          "summary": summary, "url": e.link})
    return items

"""Collect the last 7 days of BESS news from RSS, worldwide."""
import re, time, calendar
from urllib.parse import quote_plus
import feedparser

REGIONS = {
    "Europe": "UK OR Germany OR Italy OR Spain OR Poland OR Romania OR Greece OR Nordics OR Netherlands",
    "North America": '"United States" OR Texas OR California OR Canada OR Mexico',
    "Latin America": 'Brazil OR Chile OR Argentina OR Colombia OR Peru OR "Dominican Republic"',
    "MENA": '"Saudi Arabia" OR Egypt OR UAE OR Oman OR Jordan OR Morocco OR Israel OR Turkey',
    "Sub-Saharan Africa": '"South Africa" OR Kenya OR Nigeria OR Namibia OR Zambia',
    "South Asia": "India OR Pakistan OR Bangladesh OR Uzbekistan OR Kazakhstan",
    "East and Southeast Asia": 'China OR Japan OR Korea OR Taiwan OR Philippines OR Vietnam OR Indonesia',
    "Oceania": 'Australia OR "New Zealand"',
}
QUERIES = [
    '("battery storage" OR BESS) ({})',
    '("battery storage" OR BESS) (auction OR tender) (winners OR awarded OR bids) ({})',
    '("battery storage" OR BESS) (supply OR supplier) (CATL OR BYD OR Sungrow OR Tesla OR Fluence OR Huawei) ({})',
]
TRADE_FEEDS = ["https://www.energy-storage.news/feed/", "https://www.ess-news.com/feed/"]

def google_news(query):
    return f"https://news.google.com/rss/search?q={quote_plus(query + ' when:7d')}&hl=en-US&gl=US&ceid=US:en"

def collect(per_feed=20):
    feeds = [("Global", u) for u in TRADE_FEEDS]
    feeds += [(r, google_news(q.format(p))) for q in QUERIES for r, p in REGIONS.items()]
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
            body = e.content[0].value if e.get("content") else e.get("summary", "")
            summary = re.sub(r"<[^>]+>", " ", body)[:2000]
            items.append({"id": len(items), "region": region, "title": e.title,
                          "summary": summary, "url": e.link})
    return items

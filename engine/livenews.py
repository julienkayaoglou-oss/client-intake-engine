"""
LIVE NEWS, refreshed every hour by the app (cache).

Two kinds:
  1. Official feeds (RSS): the AMF (French market authority) and the ECB. Only these addresses are read.
  2. Company news for the shares the client owns, from Yahoo Finance, kept ONLY when the publisher is in
     TRUSTED_PUBLISHERS (big news agencies and financial newspapers). Everything else is dropped.

Like engine/market.py: when the internet or a site does not answer, the functions return [] and the app
simply shows the checked list from engine/news.py. MARKET_FAKE=1 gives fake items for offline tests.
"""
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FAKE = os.getenv("MARKET_FAKE") == "1"

OFFICIAL_FEEDS = [
    ("AMF · Épargnants", "https://www.amf-france.org/fr/flux-rss/display/22"),
    ("AMF · Mises en garde", "https://www.amf-france.org/fr/flux-rss/display/28"),
    ("BCE · Communiqués", "https://www.ecb.europa.eu/rss/press.html"),
]

TRUSTED_PUBLISHERS = {"Reuters", "Bloomberg", "Associated Press", "AP", "AFP", "Agence France-Presse",
                      "Financial Times", "The Wall Street Journal", "Wall Street Journal", "CNBC", "Barrons.com",
                      "MarketWatch", "Les Echos", "Le Monde", "Le Figaro", "The Economist", "Nikkei Asia",
                      "Business Wire", "GlobeNewswire", "PR Newswire"}


def _date(text):
    if not text:
        return ""
    try:
        return parsedate_to_datetime(text).astimezone(timezone.utc).strftime("%Y-%m-%d")
    except Exception:
        return text[:10]


def read_feed(name, url, limit=5):
    """Items of one RSS feed: [{title, link, date, source}]. [] if the feed cannot be read."""
    if FAKE:
        return [{"title": f"[FICTIF] Publication de test {i + 1}", "link": url, "date": "2026-12-0" + str(9 - i),
                 "source": name} for i in range(2)]
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (client-intake-engine)"})
        with urllib.request.urlopen(req, timeout=8) as r:
            root = ET.fromstring(r.read())
    except Exception:
        return []
    out = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        if title and link.startswith("https://"):
            out.append({"title": title, "link": link, "date": _date(it.findtext("pubDate")), "source": name})
        if len(out) >= limit:
            break
    return out


def official_news(limit=5):
    items = []
    for name, url in OFFICIAL_FEEDS:
        items += read_feed(name, url, limit)
    return sorted(items, key=lambda x: x["date"], reverse=True)


def company_news(symbol, limit=3):
    """Recent news on one share, only from trusted publishers: [{title, link, date, source}]."""
    if FAKE:
        return [{"title": f"[FICTIF] Actualité de test sur {symbol}", "link": "https://finance.yahoo.com",
                 "date": "2026-12-09", "source": "Reuters"}]
    try:
        import yfinance as yf
        raw = yf.Ticker(symbol).news or []
    except Exception:
        return []
    out = []
    for n in raw:
        c = n.get("content", n)  # new and old yfinance formats
        pub = (c.get("provider") or {}).get("displayName") or c.get("publisher") or ""
        link = ((c.get("canonicalUrl") or {}).get("url") or (c.get("clickThroughUrl") or {}).get("url")
                or c.get("link") or "")
        title = c.get("title") or ""
        date = c.get("pubDate") or ""
        if not date and c.get("providerPublishTime"):
            date = datetime.fromtimestamp(c["providerPublishTime"], timezone.utc).isoformat()
        if pub in TRUSTED_PUBLISHERS and title and link.startswith("https://"):
            out.append({"title": title, "link": link, "date": date[:10], "source": pub})
        if len(out) >= limit:
            break
    return out

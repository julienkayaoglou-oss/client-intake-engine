"""
LIVE MARKET DATA: share prices, dividends, splits, search, price history.

Source: Yahoo Finance, through the free `yfinance` library. No key, no cost.
Yahoo data is for information only: it can be late (often 15 minutes) and is not an official price.

Every function returns None (or an empty list) when the data cannot be read: no internet, the
site is down, the ticker is unknown. The app then keeps the values of the bank statement.
Nothing here can crash the app.

For tests without internet, set MARKET_FAKE=1: prices then come from a fixed fake generator and the
app says so on screen. Never use it on the public site.
"""
import math
import os
from datetime import datetime, timedelta, timezone

# ISIN -> Yahoo ticker, for the shares we know. Other shares are found with search().
YAHOO = {
    "FR0000120271": "TTE.PA", "FR0000120073": "AI.PA", "FR0000121014": "MC.PA", "FR0000121485": "KER.PA",
    "FR0000120578": "SAN.PA", "FR0000131104": "BNP.PA", "FR0000121972": "SU.PA", "FR0000073272": "SAF.PA",
    "NL0010273215": "ASML.AS", "DE0007164600": "SAP.DE", "CH0038863350": "NESN.SW",
    "US0378331005": "AAPL", "US5949181045": "MSFT", "US67066G1040": "NVDA", "US0231351067": "AMZN",
    "US46625H1005": "JPM", "US4781601046": "JNJ",
}

FAKE = os.getenv("MARKET_FAKE") == "1"
FX_PAIRS = {"USD": "EURUSD=X", "CHF": "EURCHF=X", "GBP": "EURGBP=X", "NGN": "EURNGN=X", "JPY": "EURJPY=X"}


def _yf():
    import yfinance as yf  # imported late: the app still starts if the library is missing
    return yf


# ---------------------------------------------------------------------------
# Fake data for offline tests only
# ---------------------------------------------------------------------------
def _fake_seed(sym):
    return sum(ord(ch) for ch in sym)


FAKE_NOW = {"NVDA": 180, "AAPL": 280, "MC.PA": 620, "TTE.PA": 58, "AI.PA": 175, "^FCHI": 8100, "^GSPC": 6800,
            "IWDA.AS": 110}


def _fake_history(sym, days=365):
    seed = _fake_seed(sym)
    base = FAKE_NOW.get(sym, 40 + seed % 300)
    today = datetime.now(timezone.utc).date()
    out = []
    for i in range(days, -1, -1):
        d = today - timedelta(days=i)
        if d.weekday() >= 5:
            continue
        out.append((d.isoformat(), round(base * (1 + 0.15 * math.sin((seed + i) / 40) - 0.0003 * i), 2)))
    return out


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------
def quote(sym: str):
    """{'price', 'currency'} in the share's own currency, or None."""
    if FAKE:
        return {"price": _fake_history(sym, 5)[-1][1], "currency": "USD" if "." not in sym else "EUR"}
    try:
        fi = _yf().Ticker(sym).fast_info
        price, cur = fi["last_price"], fi["currency"]
        if price is None or (isinstance(price, float) and math.isnan(price)):
            return None
        if cur == "GBp":  # London quotes in pence
            price, cur = price / 100, "GBP"
        return {"price": float(price), "currency": cur}
    except Exception:
        return None


def eur_rate(currency: str):
    """How many euros for 1 unit of this currency. 1.0 for EUR, None if unknown."""
    if currency == "EUR":
        return 1.0
    pair = FX_PAIRS.get(currency)
    if not pair:
        return None
    if FAKE:
        return {"USD": 0.86, "CHF": 1.07, "GBP": 1.16}.get(currency, 0.01)
    q = quote(pair)
    return 1 / q["price"] if q and q["price"] else None


def history(sym: str, period: str = "1y"):
    """List of (date 'YYYY-MM-DD', close price) or []."""
    if FAKE:
        return _fake_history(sym)
    try:
        df = _yf().Ticker(sym).history(period=period, auto_adjust=False, timeout=10)
        return [(i.strftime("%Y-%m-%d"), float(v)) for i, v in df["Close"].dropna().items()]
    except Exception:
        return []


def dividends_12m(sym: str):
    """Dividends paid per share in the last 12 months, in the share's currency. None if unknown."""
    if FAKE:
        return round((_fake_seed(sym) % 7) * 0.5, 2)
    try:
        s = _yf().Ticker(sym).dividends
        if s is None or s.empty:
            return 0.0
        since = datetime.now(s.index.tz) - timedelta(days=365)
        return float(s[s.index >= since].sum())
    except Exception:
        return None


def splits_5y(sym: str):
    """List of (date, ratio) for share splits in the last 5 years, e.g. [('2020-08-31', 4.0)]."""
    if FAKE:
        return [("2020-08-31", 4.0)] if sym == "AAPL" else []
    try:
        s = _yf().Ticker(sym).splits
        if s is None or s.empty:
            return []
        since = datetime.now(s.index.tz) - timedelta(days=5 * 365)
        return [(i.strftime("%Y-%m-%d"), float(v)) for i, v in s[s.index >= since].items()]
    except Exception:
        return []


def search(text: str):
    """Find shares and funds by name or ticker. List of {symbol, name, exchange, type, sector}."""
    text = (text or "").strip()
    if len(text) < 2:
        return []
    if FAKE:
        demo = [("AAPL", "Apple Inc.", "NASDAQ", "Technology"), ("NVDA", "NVIDIA Corporation", "NASDAQ", "Technology"),
                ("MC.PA", "LVMH Moët Hennessy", "Paris", "Consumer Cyclical"), ("TTE.PA", "TotalEnergies SE", "Paris", "Energy"),
                ("COST", "Costco Wholesale", "NASDAQ", "Consumer Defensive"), ("ASML.AS", "ASML Holding", "Amsterdam", "Technology")]
        t = text.lower()
        return [{"symbol": s, "name": n, "exchange": e, "type": "EQUITY", "sector": sec}
                for s, n, e, sec in demo if t in n.lower() or t in s.lower()]
    try:
        quotes = _yf().Search(text, max_results=8, news_count=0).quotes
    except Exception:
        return []
    out = []
    for q in quotes:
        if q.get("quoteType") not in ("EQUITY", "ETF", "MUTUALFUND"):
            continue
        out.append({"symbol": q.get("symbol"), "name": q.get("longname") or q.get("shortname") or q.get("symbol"),
                    "exchange": q.get("exchDisp") or q.get("exchange") or "", "type": q.get("quoteType"),
                    "sector": q.get("sectorDisp") or q.get("sector") or ""})
    return out


# Yahoo sector names -> our sector keys (engine/portfolio.py)
YAHOO_SECTORS = {"Technology": "tech", "Energy": "energy", "Basic Materials": "materials", "Industrials": "industrials",
                 "Consumer Cyclical": "consumer", "Consumer Defensive": "staples", "Healthcare": "health",
                 "Financial Services": "financials", "Communication Services": "telecom", "Utilities": "utilities",
                 "Real Estate": "real_estate"}


def market_of(symbol: str):
    """Our market key from the Yahoo ticker ending: .PA = France, .AS/.DE/... = Europe, none = USA."""
    if "." not in symbol:
        return "US"
    end = symbol.rsplit(".", 1)[1]
    if end == "PA":
        return "FR"
    if end in ("AS", "DE", "MI", "MC", "BR", "SW", "L", "LS", "VI", "ST", "CO", "HE", "IR", "OL", "F"):
        return "EU"
    return "OTHER"


# ---------------------------------------------------------------------------
# Long history: what was a share worth on a given day, splits and dividends since then.
# Yahoo prices ("Close", auto_adjust=False) and dividends are already adjusted for later splits:
#   price paid for 1 share at the time = adjusted price x all later splits.
# ---------------------------------------------------------------------------
FAKE_SPLITS = {"NVDA": [("2000-06-27", 2.0), ("2001-09-12", 2.0), ("2006-04-07", 2.0), ("2007-09-11", 1.5),
                        ("2021-07-20", 4.0), ("2024-06-10", 10.0)],
               "AAPL": [("2005-02-28", 2.0), ("2014-06-09", 7.0), ("2020-08-31", 4.0)]}


def _fake_monthly(sym, start: str):
    """Fake month-end prices from `start` to today, growing like a stock (offline tests only)."""
    seed = _fake_seed(sym)
    growth = {"NVDA": 0.45, "AAPL": 0.22, "^FCHI": 0.035, "^GSPC": 0.09, "IWDA.AS": 0.08}.get(sym, 0.03 + (seed % 9) / 100)
    now = _fake_history(sym, 5)[-1][1]
    d0 = datetime.fromisoformat(start).date().replace(day=1)
    today = datetime.now(timezone.utc).date()
    out = []
    y, m = d0.year, d0.month
    while (y, m) <= (today.year, today.month):
        years_ago = (today.year - y) + (today.month - m) / 12
        p = now / math.exp(growth * years_ago) * (1 + 0.08 * math.sin((seed + y * 12 + m) / 5) * min(years_ago, 1))
        out.append((f"{y:04d}-{m:02d}-01", round(p, 4)))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def monthly(sym: str, start: str):
    """Month by month adjusted price since `start` (YYYY-MM-DD): list of (date, price)."""
    if FAKE:
        return _fake_monthly(sym, start)
    try:
        df = _yf().Ticker(sym).history(start=start, interval="1mo", auto_adjust=False, timeout=15)
        return [(i.strftime("%Y-%m-%d"), float(v)) for i, v in df["Close"].dropna().items()]
    except Exception:
        return []


def price_on(sym: str, day: str):
    """Adjusted close on that day (or the next trading day) and currency, or None."""
    if FAKE:
        hist = _fake_monthly(sym, day)
        return {"price": hist[0][1], "currency": "USD" if "." not in sym and not sym.startswith("^F") else "EUR",
                "date": day} if hist else None
    try:
        d = datetime.fromisoformat(day)
        t = _yf().Ticker(sym)
        df = t.history(start=d.strftime("%Y-%m-%d"), end=(d + timedelta(days=10)).strftime("%Y-%m-%d"),
                       auto_adjust=False, timeout=15)
        s = df["Close"].dropna()
        if s.empty:
            return None
        cur = None
        try:
            cur = t.fast_info["currency"]
        except Exception:
            pass
        price = float(s.iloc[0])
        if cur == "GBp":
            price, cur = price / 100, "GBP"
        return {"price": price, "currency": cur or "USD", "date": s.index[0].strftime("%Y-%m-%d")}
    except Exception:
        return None


def splits_since(sym: str, day: str):
    """All splits after that day: list of (date, ratio)."""
    if FAKE:
        return [(d, r) for d, r in FAKE_SPLITS.get(sym, []) if d > day]
    try:
        s = _yf().Ticker(sym).splits
        if s is None or s.empty:
            return []
        return [(i.strftime("%Y-%m-%d"), float(v)) for i, v in s.items() if i.strftime("%Y-%m-%d") > day]
    except Exception:
        return []


def dividends_since(sym: str, day: str):
    """Dividends per share of today (adjusted for splits) paid after that day: list of (date, amount)."""
    if FAKE:
        per_year = {"NVDA": 0.04, "AAPL": 0.9, "MC.PA": 11.0, "TTE.PA": 3.0}.get(sym, (_fake_seed(sym) % 7) * 0.4)
        y0 = int(day[:4]) + 1
        return [(f"{y}-05-15", round(per_year * (0.6 + 0.4 * (y - y0) / max(2026 - y0, 1)), 3))
                for y in range(y0, datetime.now(timezone.utc).year + 1)] if per_year else []
    try:
        s = _yf().Ticker(sym).dividends
        if s is None or s.empty:
            return []
        return [(i.strftime("%Y-%m-%d"), float(v)) for i, v in s.items() if i.strftime("%Y-%m-%d") > day]
    except Exception:
        return []


def fx_on(currency: str, day: str):
    """Euros for 1 unit of the currency on that day (EUR = 1). Yahoo FX starts around 2003."""
    if currency in (None, "EUR"):
        return 1.0
    pair = FX_PAIRS.get(currency)
    if not pair:
        return None
    if FAKE:
        return {"USD": 0.78, "CHF": 0.80, "GBP": 1.15}.get(currency, 0.01)
    p = price_on(pair, day)
    return 1 / p["price"] if p and p["price"] else None


def fx_monthly(currency: str, start: str):
    if currency in (None, "EUR"):
        return []
    pair = FX_PAIRS.get(currency)
    if not pair:
        return []
    if FAKE:
        return [(d, 1 / 0.82) for d, _ in _fake_monthly("EURUSD=X", start)]
    return monthly(pair, start)

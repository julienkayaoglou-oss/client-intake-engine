"""Live market data, cached: prices 15 min, dividends and splits 6 hours, history, search and news 1 hour."""
import streamlit as st

from engine import livenews, market as mkt


@st.cache_data(ttl=900, show_spinner=False)
def cached_quote(sym):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return mkt.quote(sym), datetime.now(ZoneInfo("Europe/Paris")).strftime("%H:%M")


@st.cache_data(ttl=900, show_spinner=False)
def cached_rate(cur):
    return mkt.eur_rate(cur)


@st.cache_data(ttl=21600, show_spinner=False)
def cached_div_splits(sym):
    return mkt.dividends_12m(sym), mkt.splits_5y(sym)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_history(sym):
    return mkt.history(sym)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_search(text):
    return mkt.search(text)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_official_news():
    return livenews.official_news()


@st.cache_data(ttl=3600, show_spinner=False)
def cached_company_news(sym):
    return livenews.company_news(sym)


def live_market(c):
    """Live price, dividends and splits (in euros) for every share of the client we can find on Yahoo."""
    out = {"prices": {}, "div": {}, "splits": {}, "time": None}
    for a in c.statement.accounts:
        for p in a.positions:
            sym = mkt.YAHOO.get(p.isin)
            if p.asset_class != "equity" or not sym:
                continue
            q, t_ = cached_quote(sym)
            rate = cached_rate(q["currency"]) if q else None
            if q and rate:
                out["prices"][p.isin] = q["price"] * rate
                out["time"] = t_
            div, spl = cached_div_splits(sym)
            if div is not None and rate:
                out["div"][p.isin] = div * rate
            out["splits"][p.isin] = spl
    return out

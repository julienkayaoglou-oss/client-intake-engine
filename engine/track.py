"""
TRACK RECORD: what are the client's past investment decisions worth today?

For each share bought in the past (date + number of shares), the app finds:
  - the price paid that day (or the price typed by the advisor)
  - every split since then: 15 Nvidia shares of 2011 are many more shares today
  - every dividend since then (gross, before tax)
  - the value today, the gain in euros and in %, the average return per year
  - the same money put in an index on the same day (comparison)
  - the tax if the client sold today (flat tax, or PEA rules)

Prices come from Yahoo Finance (engine/market.py). Amounts are converted to euros at the rate of the
purchase day and at today's rate. Nothing here says buy or sell.
"""
from datetime import date

from . import market as mkt
from .sources import N

BENCHMARKS = {"cac40": ("^FCHI", "CAC 40"), "sp500": ("^GSPC", "S&P 500"), "world": ("IWDA.AS", "MSCI World (ETF)")}


def years_between(d0: str, d1: date) -> float:
    return max((d1 - date.fromisoformat(d0)).days / 365.25, 1 / 365.25)


def annual(total_return: float, years: float) -> float:
    """Average return per year (CAGR): (end / start) ^ (1 / years) - 1."""
    if total_return <= -1:
        return -1.0
    return (1 + total_return) ** (1 / years) - 1


def tax_if_sold(gain: float, wrapper: str, years: float) -> dict:
    """Ordinary account: flat tax 31.4% on the gain. PEA after 5 years: only social charges."""
    if gain <= 0:
        return {"rate": 0.0, "tax": 0.0}
    if wrapper == "pea" and years >= N("pea_years_for_tax_benefit"):
        rate = N("social_charges_capital")
    else:
        rate = N("pfu_rate")
    return {"rate": rate, "tax": gain * rate}


def line(p, today: date = None) -> dict:
    """One purchase: from the day it was bought to today."""
    today = today or date.today()
    out = {"symbol": p.symbol, "name": p.name or p.symbol, "date": p.date, "quantity": p.quantity, "wrapper": p.wrapper,
           "found": True, "notes": []}
    at = mkt.price_on(p.symbol, p.date)
    cur = p.currency or (at or {}).get("currency") or "EUR"
    splits = mkt.splits_since(p.symbol, p.date)
    factor = 1.0
    for _, r in splits:
        factor *= r
    shares_now = p.quantity * factor
    # Price paid for one share of that time, in the share's currency
    if p.price:
        paid = p.price
    elif at:
        paid = at["price"] * factor  # adjusted price x later splits = real price of that day
    else:
        out.update(found=False)
        return out
    now = mkt.quote(p.symbol)
    price_now = p.current_price or (now or {}).get("price")
    if price_now is None:
        out.update(found=False)
        return out
    fx0 = mkt.fx_on(cur, p.date) or 1.0
    fx1 = mkt.eur_rate(cur) or 1.0
    cost = p.quantity * paid * fx0 + (p.fees or 0)
    value = shares_now * price_now * fx1
    divs = mkt.dividends_since(p.symbol, p.date)
    div_cash = sum(shares_now * a * fx1 for _, a in divs)  # today's rate: a simplification
    years = years_between(p.date, today)
    gain = value - cost
    total_ret = (value + div_cash - cost) / cost if cost else 0
    out.update(currency=cur, splits=splits, factor=factor, shares_now=shares_now, paid=paid, price_now=price_now,
               fx0=fx0, fx1=fx1, cost=cost, value=value, dividends=div_cash, n_dividends=len(divs), gain=gain,
               gain_pct=gain / cost if cost else 0, total=value + div_cash - cost, total_pct=total_ret,
               years=years, cagr=annual(total_ret, years), tax=tax_if_sold(gain, p.wrapper, years))
    out["net_if_sold"] = value - out["tax"]["tax"]
    return out


def benchmark(key: str, rows: list, today: date = None) -> dict:
    """The same euros, put in the index on the same days."""
    today = today or date.today()
    sym, label = BENCHMARKS[key]
    units, cost = 0.0, 0.0
    for r in rows:
        if not r.get("found"):
            continue
        at = mkt.price_on(sym, r["date"])
        if not at:
            return {"label": label, "ok": False}
        fx0 = mkt.fx_on(at["currency"], r["date"]) or 1.0
        units += r["cost"] / (at["price"] * fx0)
        cost += r["cost"]
    now = mkt.quote(sym)
    if not now or not cost:
        return {"label": label, "ok": False}
    value = units * now["price"] * (mkt.eur_rate(now["currency"]) or 1.0)
    first = min(r["date"] for r in rows if r.get("found"))
    years = years_between(first, today)
    return {"label": label, "ok": True, "symbol": sym, "units": units, "cost": cost, "value": value,
            "gain": value - cost, "gain_pct": (value - cost) / cost, "cagr": annual((value - cost) / cost, years)}


def basket(purchases, bench: str = "world", today: date = None) -> dict:
    today = today or date.today()
    rows = [line(p, today) for p in purchases]
    ok = [r for r in rows if r.get("found")]
    tot = {k: sum(r[k] for r in ok) for k in ("cost", "value", "dividends", "gain", "total")}
    tot["tax"] = sum(r["tax"]["tax"] for r in ok)
    tot["net_if_sold"] = tot["value"] - tot["tax"]
    tot["gain_pct"] = tot["gain"] / tot["cost"] if tot["cost"] else 0
    tot["total_pct"] = tot["total"] / tot["cost"] if tot["cost"] else 0
    if ok:
        first = min(r["date"] for r in ok)
        tot["years"] = years_between(first, today)
        tot["first"] = first
    best = max(ok, key=lambda r: r["total_pct"], default=None)
    worst = min(ok, key=lambda r: r["total_pct"], default=None)
    return {"rows": rows, "total": tot, "best": best, "worst": worst,
            "bench": benchmark(bench, rows, today) if ok else None}


def curve(purchases, rows: list, bench: str = None) -> list:
    """Month by month: money put in so far, and what the shares were worth (in euros at each month's rate
    for dollar shares when available). For the chart."""
    points = {}
    for p, r in zip(purchases, rows):
        if not r.get("found"):
            continue
        hist = mkt.monthly(p.symbol, p.date)
        fxh = dict(mkt.fx_monthly(r["currency"], p.date)) if r["currency"] != "EUR" else {}
        for d, adj in hist:
            fx = (1 / fxh[d]) if d in fxh and fxh[d] else r["fx1"]
            v = r["shares_now"] * adj * fx
            pt = points.setdefault(d[:7], {"value": 0.0, "invested": 0.0})
            pt["value"] += v
    # invested: steps at each purchase date
    for month in points:
        points[month]["invested"] = sum(r["cost"] for r in rows if r.get("found") and r["date"][:7] <= month)
    if bench and points:
        sym = BENCHMARKS[bench][0]
        first = min(r["date"] for r in rows if r.get("found"))
        idx = dict((d[:7], v) for d, v in mkt.monthly(sym, first))
        units = []
        for r in rows:
            if r.get("found"):
                at = mkt.price_on(sym, r["date"])
                if at:
                    cur = at["currency"]
                    units.append((r["date"][:7], r["cost"] / (at["price"] * (mkt.fx_on(cur, r["date"]) or 1.0))))
        fx_now = mkt.eur_rate(cur) if units else 1.0
        for month, pt in points.items():
            if month in idx:
                pt["bench"] = sum(u for m0, u in units if m0 <= month) * idx[month] * (fx_now or 1.0)
    return [{"month": m, **v} for m, v in sorted(points.items())]

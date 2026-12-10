"""
THE PORTFOLIO TABLE: for each position, what it is, which industry, which market, which stock exchange.

Bank statements usually show only the name, the ISIN code and the value. So we add the rest here,
with fixed Python, no AI:
  1. If the statement already gives the sector, market or exchange, we keep it.
  2. Else we look the ISIN up in KNOWN (a small table of known securities).
  3. Else the first 2 letters of the ISIN give the country (FR... = France, US... = USA).
  4. Else we write "unknown" and the advisor completes it. We never guess.

Sectors follow the 11 GICS sectors (the standard used by MSCI and S&P), plus "diversified" for funds.
"""
from .schema import Position, Statement

SECTORS = {
    "energy": {"en": "Energy", "fr": "Énergie", "de": "Energie"},
    "materials": {"en": "Materials", "fr": "Matériaux", "de": "Grundstoffe"},
    "industrials": {"en": "Industry", "fr": "Industrie", "de": "Industrie"},
    "consumer": {"en": "Luxury and consumer goods", "fr": "Luxe et consommation", "de": "Luxus und Konsum"},
    "staples": {"en": "Food and daily goods", "fr": "Alimentation et produits courants", "de": "Basiskonsumgüter"},
    "health": {"en": "Health", "fr": "Santé", "de": "Gesundheit"},
    "financials": {"en": "Banks and insurance", "fr": "Banques et assurances", "de": "Banken und Versicherungen"},
    "tech": {"en": "Technology", "fr": "Technologie", "de": "Technologie"},
    "telecom": {"en": "Telecom and media", "fr": "Télécoms et médias", "de": "Telekom und Medien"},
    "utilities": {"en": "Utilities", "fr": "Services publics", "de": "Versorger"},
    "real_estate": {"en": "Real estate", "fr": "Immobilier", "de": "Immobilien"},
    "diversified": {"en": "Many sectors (fund)", "fr": "Plusieurs secteurs (fonds)", "de": "Viele Branchen (Fonds)"},
    "guaranteed": {"en": "Guaranteed (fonds euros)", "fr": "Garanti (fonds euros)", "de": "Garantiert (fonds euros)"},
    "bonds": {"en": "Bonds", "fr": "Obligations", "de": "Anleihen"},
    "unknown": {"en": "Unknown", "fr": "Inconnu", "de": "Unbekannt"},
}

MARKETS = {
    "FR": {"en": "France", "fr": "France", "de": "Frankreich"},
    "EU": {"en": "Europe (outside France)", "fr": "Europe (hors France)", "de": "Europa (ohne Frankreich)"},
    "US": {"en": "United States", "fr": "États-Unis", "de": "USA"},
    "WORLD": {"en": "Whole world", "fr": "Monde entier", "de": "Ganze Welt"},
    "EM": {"en": "Emerging countries", "fr": "Pays émergents", "de": "Schwellenländer"},
    "OTHER": {"en": "Other", "fr": "Autre", "de": "Sonstige"},
    "unknown": {"en": "Unknown", "fr": "Inconnu", "de": "Unbekannt"},
}

# Known securities: ISIN -> (sector, market, stock exchange). Public company information.
KNOWN = {
    "FR0000120271": ("energy", "FR", "Euronext Paris"),       # TotalEnergies
    "FR0000120073": ("materials", "FR", "Euronext Paris"),    # Air Liquide
    "FR0000121014": ("consumer", "FR", "Euronext Paris"),     # LVMH
    "FR0000121485": ("consumer", "FR", "Euronext Paris"),     # Kering
    "FR0000120578": ("health", "FR", "Euronext Paris"),       # Sanofi
    "FR0000131104": ("financials", "FR", "Euronext Paris"),   # BNP Paribas
    "FR0000121972": ("industrials", "FR", "Euronext Paris"),  # Schneider Electric
    "FR0000073272": ("industrials", "FR", "Euronext Paris"),  # Safran
    "NL0010273215": ("tech", "EU", "Euronext Amsterdam"),     # ASML
    "DE0007164600": ("tech", "EU", "Xetra (Frankfurt)"),      # SAP
    "CH0038863350": ("staples", "EU", "SIX Swiss Exchange"),  # Nestlé
    "US0378331005": ("tech", "US", "Nasdaq"),                 # Apple
    "US5949181045": ("tech", "US", "Nasdaq"),                 # Microsoft
    "US67066G1040": ("tech", "US", "Nasdaq"),                 # Nvidia
    "US0231351067": ("consumer", "US", "Nasdaq"),             # Amazon
    "US46625H1005": ("financials", "US", "NYSE"),             # JPMorgan
    "US4781601046": ("health", "US", "NYSE"),                 # Johnson & Johnson
}

ISIN_COUNTRY = {"FR": "FR", "US": "US", "DE": "EU", "NL": "EU", "IT": "EU", "ES": "EU", "BE": "EU", "CH": "EU",
                "GB": "EU", "SE": "EU", "DK": "EU", "FI": "EU", "PT": "EU", "AT": "EU", "IE": "EU"}


def describe(p: Position) -> dict:
    """Sector, market and exchange of one position, with where the answer came from."""
    sector, market, exchange = p.sector, p.market, p.exchange
    if p.isin and p.isin in KNOWN:
        k = KNOWN[p.isin]
        sector, market, exchange = sector or k[0], market or k[1], exchange or k[2]
    if p.asset_class == "fonds_euros":
        sector, market = sector or "guaranteed", market or "FR"
    elif p.asset_class == "bond":
        sector = sector or "bonds"
    elif p.asset_class == "fund":
        sector = sector or "diversified"
    # Funds are often registered in Luxembourg or Ireland: the ISIN does not tell where they invest.
    if not market and p.isin and p.asset_class == "equity":
        market = ISIN_COUNTRY.get(p.isin[:2], "OTHER")
    return {"sector": sector or "unknown", "market": market or "unknown", "exchange": exchange or "-"}


def positions_table(s: Statement) -> list[dict]:
    """One line per position, with its account and its weight in the whole statement."""
    rows = []
    for a in s.accounts:
        for p in a.positions:
            d = describe(p)
            gain = p.market_value - p.cost_basis if p.cost_basis else None
            rows.append({"account": a.account_name, "account_type": a.account_type, "name": p.name,
                         "isin": p.isin, "asset_class": p.asset_class, "value": p.market_value,
                         "quantity": p.quantity, "price": p.market_value / p.quantity if p.quantity else None,
                         "weight": p.market_value / s.grand_total if s.grand_total else 0,
                         "gain": gain, "gain_pct": gain / p.cost_basis if gain is not None else None, **d})
    return rows


# ---------------------------------------------------------------------------
# Live prices and yearly income
# ---------------------------------------------------------------------------
def apply_live(c, prices_eur: dict):
    """A copy of the client file where each share with a known number of shares and a live price
    gets value = number of shares x live price (in euros). Account totals and the grand total follow.
    prices_eur: {isin: price in euros}. Returns (new client, {isin: (statement value, live value)})."""
    new = c.model_copy(deep=True)
    changed = {}
    for a in new.statement.accounts:
        for p in a.positions:
            if p.isin in prices_eur and p.quantity:
                live = round(p.quantity * prices_eur[p.isin], 2)
                delta = live - p.market_value
                changed[p.isin] = (p.market_value, live)
                p.market_value = live
                a.total_value += delta
                new.statement.grand_total += delta
    return new, changed


def annual_income(c, dividends_eur: dict):
    """Estimated income for one year, in euros.
    dividends_eur: {isin: dividends per share paid in the last 12 months, in euros} (None = unknown).
    Livrets earn the Livret A rate, fonds euros the 2025 average (both in engine/sources.py).
    Funds and bonds are left out: many funds keep their income inside (capitalisation)."""
    from .sources import N
    lines = {"dividends": 0.0, "livrets": 0.0, "fonds_euros": 0.0}
    unknown = []
    for a in c.statement.accounts:
        if a.account_type == "livret":
            lines["livrets"] += a.total_value * N("livret_a_rate")
        for p in a.positions:
            if p.asset_class == "fonds_euros":
                lines["fonds_euros"] += p.market_value * N("fonds_euros_avg")
            elif p.asset_class == "equity":
                dps = dividends_eur.get(p.isin)
                if dps is None or not p.quantity:
                    unknown.append(p.name)
                else:
                    lines["dividends"] += dps * p.quantity
    lines = {k: round(v) for k, v in lines.items()}
    return {**lines, "total": sum(lines.values()), "unknown": unknown}

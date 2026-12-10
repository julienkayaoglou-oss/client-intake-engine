"""
FEES: what the investments cost each year, and over 10 years.

For each line we add:
  - the fund's own yearly fee (ETF, active fund). A single share has no yearly fee
    (only a broker fee when buying or selling, not counted here).
  - the contract fee when the line is inside an assurance-vie or a PER (average of the market).
Numbers from sources.py: averages of the market, to replace by the real fees of the client's contracts
(written in each fund's key information document, DIC).

Cost over 10 years = what the portfolio would have WITHOUT fees minus what it has WITH fees,
at the same yearly return before fees. Fees compound, like returns.
"""
from .schema import ClientFile
from .sources import N


def line_fee(asset_class: str, name: str, account_type: str) -> tuple[float, float]:
    """(fund fee, contract fee) per year, as a share of the amount."""
    fund = 0.0
    if asset_class == "fund":
        fund = N("fee_etf") if "etf" in name.lower() else N("fee_fund_active")
    contract = 0.0
    if account_type in ("assurance_vie", "per"):
        contract = N("fee_av_euro") if asset_class == "fonds_euros" else N("fee_av_uc")
    return fund, contract


def fees(c: ClientFile, gross_return: float = 0.05, years: int = 10) -> dict:
    rows = []
    for a in c.statement.accounts:
        for p in a.positions:
            fund, contract = line_fee(p.asset_class, p.name, a.account_type)
            if p.asset_class == "cash":
                continue
            rate = fund + contract
            rows.append({"name": p.name, "account": a.account_type, "value": p.market_value, "fund": fund,
                         "contract": contract, "rate": rate, "year": p.market_value * rate})
    invested = sum(r["value"] for r in rows)
    per_year = sum(r["year"] for r in rows)
    avg = per_year / invested if invested else 0.0
    without = invested * (1 + gross_return) ** years
    with_fees = invested * (1 + gross_return - avg) ** years
    return {"rows": sorted(rows, key=lambda r: -r["year"]), "invested": invested, "per_year": per_year,
            "avg": avg, "cost_10y": without - with_fees, "years": years, "gross_return": gross_return}

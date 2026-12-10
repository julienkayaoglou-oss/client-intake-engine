"""
SIMULATIONS: "what if the client did this?"

All in Python, with the sourced numbers of sources.py. Simplified on purpose (it is a first meeting
tool, not a tax return): no "décote", no cap on the family quotient. The app says so on screen.

  1. income_tax()        -> French income tax with the 2026 brackets
  2. per_simulation()    -> pay X € into a PER: how much tax is saved?
  3. flat_vs_scale()     -> investment income: flat tax (31.4%) or the normal tax scale?
  4. portfolio_what_if() -> invest some cash, sell part of the biggest stock: what changes?
"""
from copy import deepcopy

from .schema import Account, ClientFile, Position
from .sources import N


def income_tax(revenu_imposable: float, parts: float) -> float:
    """Tax = tax of one part x number of parts (the French 'quotient familial')."""
    per_part = max(revenu_imposable, 0) / parts
    brackets = N("tax_brackets_2026")
    tax = 0.0
    for i, (start, rate) in enumerate(brackets):
        end = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        if per_part > start:
            tax += (min(per_part, end) - start) * rate
    return round(tax * parts)


def per_eligible(c: ClientFile) -> list[str]:
    return [p.name for p in c.profile.people if p.age < N("per_max_deductible_age")]


def per_room(c: ClientFile) -> float:
    a = c.avis
    return (a.plafond_per_declarant1 or 0) + (a.plafond_per_declarant2 or 0)


def per_simulation(c: ClientFile, amount: float) -> dict:
    """Pay `amount` into a PER. The amount is removed from taxable income (up to the room left)."""
    a = c.avis
    deductible = min(amount, per_room(c)) if per_eligible(c) else 0
    before = income_tax(a.revenu_imposable or 0, a.nombre_parts)
    after = income_tax((a.revenu_imposable or 0) - deductible, a.nombre_parts)
    saving = before - after
    return {"deductible": deductible, "tax_before": before, "tax_after": after, "saving": saving,
            "real_cost": amount - saving}


def flat_vs_scale(c: ClientFile, dividends: float, interest: float, gains: float) -> dict:
    """Compare the flat tax with the normal tax scale for the same investment income."""
    a = c.avis
    base_income = a.revenu_imposable or 0
    total = dividends + interest + gains
    social = total * N("social_charges_capital")
    flat_ir = total * N("pfu_income_tax_part")
    # Tax scale: only 60% of dividends are taxed, interest and gains are taxed in full.
    taxed = dividends * (1 - N("dividend_allowance")) + interest + gains
    scale_ir = income_tax(base_income + taxed, a.nombre_parts) - income_tax(base_income, a.nombre_parts)
    # 6.8% of the income is deducted from next year's income: a small saving at the client's tax rate.
    csg_saving = income_tax(base_income, a.nombre_parts) - income_tax(
        base_income - total * N("csg_deductible"), a.nombre_parts)
    flat = flat_ir + social
    scale = scale_ir + social - csg_saving
    return {"total": total, "social": social, "flat_ir": flat_ir, "flat": flat, "scale_ir": scale_ir,
            "csg_saving": csg_saving, "scale": scale, "best": "flat" if flat <= scale else "scale",
            "difference": abs(flat - scale)}


def portfolio_what_if(c: ClientFile, invest_cash: float, target: str, sell_share: float) -> tuple[ClientFile, dict]:
    """
    invest_cash: euros taken from the current account and savings accounts, put into a fund
    target:      the type of account that receives the money (assurance_vie, pea, compte_titres)
    sell_share:  0 to 1, part of the biggest single stock that is sold (the money stays as cash in its account)
    Returns the new client and the tax cost of the sale.
    """
    new = deepcopy(c)
    s = new.statement
    # 1. take the cash, current account first, then savings accounts
    left = invest_cash
    for kind in ("compte_courant", "livret"):
        for acc in s.accounts:
            if acc.account_type == kind and left > 0:
                take = min(acc.total_value, left)
                acc.total_value -= take
                acc.cash_value = max(acc.cash_value - take, 0)
                left -= take
    moved = invest_cash - left
    if moved > 0:
        s.accounts.append(Account(account_name="Simulation", account_type=target, owner="-", total_value=moved,
                                  positions=[Position(name="New investment (fund)", asset_class="fund",
                                                      market_value=moved, cost_basis=moved, market="WORLD")]))
    # 2. sell part of the biggest single stock
    tax = 0.0
    sold = 0.0
    stocks = [(acc, p) for acc in s.accounts for p in acc.positions if p.asset_class == "equity"]
    if stocks and sell_share > 0:
        acc, p = max(stocks, key=lambda x: x[1].market_value)
        sold = p.market_value * sell_share
        gain = (p.market_value - (p.cost_basis or p.market_value)) * sell_share
        if acc.account_type == "compte_titres" and gain > 0:
            tax = gain * N("pfu_rate")
        if p.cost_basis:
            p.cost_basis *= (1 - sell_share)
        p.market_value -= sold
        acc.cash_value += sold - tax
        acc.total_value -= tax
    s.grand_total = sum(acc.total_value for acc in s.accounts)
    return new, {"moved": moved, "sold": sold, "tax": tax}


def buy_basket(c: ClientFile, basket: list, sell_share: float = 0.0) -> tuple[ClientFile, dict]:
    """
    Simulate buying shares or funds, paid with the client's cash (current account first, then savings accounts).
    basket: [{"name", "amount" (euros), "price_eur", "account" (pea, compte_titres, assurance_vie),
              "asset_class" (equity or fund), "sector", "market", "exchange"}]
    sell_share: 0 to 1, part of the biggest single stock sold first (its money stays as cash in its account).
    Nothing is bought without cash: if cash is missing, the purchase is cut and 'missing' says how much.
    """
    new, info = portfolio_what_if(c, 0, "compte_titres", sell_share)
    s = new.statement
    cash_pool = sum(a.total_value for a in s.accounts if a.account_type in ("compte_courant", "livret"))
    cash_pool += sum(a.cash_value for a in s.accounts if a.account_type not in ("compte_courant", "livret"))
    spent, missing = 0.0, 0.0
    for item in basket:
        amount = min(item["amount"], cash_pool - spent)
        missing += item["amount"] - amount
        if amount <= 0:
            continue
        # take the money: cash inside investment accounts first (e.g. after a sale), then current account, then livrets
        left = amount
        for kinds in (("compte_titres", "pea", "assurance_vie", "per", "other"), ("compte_courant",), ("livret",)):
            for acc in s.accounts:
                if acc.account_type not in kinds or left <= 0:
                    continue
                avail = acc.cash_value if kinds[0] == "compte_titres" else acc.total_value
                take = min(avail, left)
                if take <= 0:
                    continue
                acc.cash_value = max(acc.cash_value - take, 0)
                acc.total_value -= take
                left -= take
        dest = next((a for a in s.accounts if a.account_type == item["account"]), None)
        if dest is None:
            dest = Account(account_name="Simulation", account_type=item["account"], owner="-", total_value=0)
            s.accounts.append(dest)
        dest.positions.append(Position(name=item["name"], asset_class=item.get("asset_class", "equity"),
                                       market_value=amount, cost_basis=amount,
                                       quantity=round(amount / item["price_eur"], 4) if item.get("price_eur") else None,
                                       sector=item.get("sector") or None, market=item.get("market") or None,
                                       exchange=item.get("exchange") or None))
        dest.total_value += amount
        spent += amount
    s.grand_total = sum(acc.total_value for acc in s.accounts)
    return new, {**info, "spent": spent, "missing": missing}

"""
STEP 3: Check the math.

The AI can misread a number. But documents have built-in math: parts must add up
to totals. We redo that math in Python. If it does not match, we show a warning,
and a human checks the original document.

So we never trust the AI blindly. We verify it.
"""
from dataclasses import dataclass

from .schema import AvisImpot, ClientFile, Statement
from .sources import N


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= N("tolerance_eur")


def check_avis(a: AvisImpot) -> list[Check]:
    checks = []

    # 1. Taxable income = gross income - deductible charges
    if a.revenu_brut_global is not None and a.revenu_imposable is not None:
        expected = max(0.0, a.revenu_brut_global - (a.charges_deductibles or 0))
        checks.append(Check(
            "Revenu imposable = revenu brut global - charges déductibles",
            _close(expected, a.revenu_imposable),
            f"Expected €{expected:,.0f}, notice shows €{a.revenu_imposable:,.0f}",
        ))

    # 2. The RFR adds things back to taxable income, so it can never be smaller
    if a.revenu_fiscal_reference is not None and a.revenu_imposable is not None:
        checks.append(Check(
            "Revenu fiscal de référence >= revenu imposable",
            a.revenu_fiscal_reference + N("tolerance_eur") >= a.revenu_imposable,
            f"RFR €{a.revenu_fiscal_reference:,.0f}, revenu imposable €{a.revenu_imposable:,.0f}",
        ))

    # 3. A married / PACS couple always has at least 2 parts
    if a.situation_famille == "marie_pacse":
        checks.append(Check(
            "Couple has at least 2 parts",
            a.nombre_parts >= 2,
            f"Situation: couple, parts on notice: {a.nombre_parts}",
        ))
    return checks


def check_statement(s: Statement) -> list[Check]:
    checks = []

    # 4. In each account: positions + cash = account total
    for acc in s.accounts:
        if not acc.positions:
            continue
        parts = sum(p.market_value for p in acc.positions) + acc.cash_value
        checks.append(Check(
            f"{acc.account_name}: positions + cash = account total",
            _close(parts, acc.total_value),
            f"Sum €{parts:,.0f}, statement shows €{acc.total_value:,.0f}",
        ))

    # 5. All accounts add up to the grand total
    total = sum(acc.total_value for acc in s.accounts)
    checks.append(Check(
        "All accounts add up to the grand total",
        _close(total, s.grand_total),
        f"Sum of accounts €{total:,.0f}, statement shows €{s.grand_total:,.0f}",
    ))
    return checks


def run_checks(client: ClientFile) -> list[Check]:
    checks = []
    if client.avis:
        checks += check_avis(client.avis)
    if client.statement:
        checks += check_statement(client.statement)
    return checks

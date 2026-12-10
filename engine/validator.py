"""
STEP 3: Check the math.

The AI can misread a number. But documents have built-in math: parts must add up
to totals. We redo that math in Python. If it does not match, we show a warning,
and a human checks the original document.

So we never trust the AI blindly. We verify it.
"""
from dataclasses import dataclass

from .i18n import money, t
from .schema import AvisImpot, ClientFile, Statement
from .sources import N


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= N("tolerance_eur")


def check_avis(a: AvisImpot, lang="en") -> list[Check]:
    checks = []

    # 1. Taxable income = gross income - deductible charges
    if a.revenu_brut_global is not None and a.revenu_imposable is not None:
        expected = max(0.0, a.revenu_brut_global - (a.charges_deductibles or 0))
        checks.append(Check(t("chk.imposable", lang), _close(expected, a.revenu_imposable),
                            t("chk.expected", lang, a=money(expected, lang), b=money(a.revenu_imposable, lang))))

    # 2. The RFR adds things back to taxable income, so it can never be smaller
    if a.revenu_fiscal_reference is not None and a.revenu_imposable is not None:
        checks.append(Check(t("chk.rfr", lang),
                            a.revenu_fiscal_reference + N("tolerance_eur") >= a.revenu_imposable,
                            t("chk.compare", lang, la="RFR", a=money(a.revenu_fiscal_reference, lang),
                              lb="imposable", b=money(a.revenu_imposable, lang))))

    # 3. A married / PACS couple always has at least 2 parts
    if a.situation_famille == "marie_pacse":
        checks.append(Check(t("chk.parts", lang), a.nombre_parts >= 2, f"{a.nombre_parts:g}"))
    return checks


def check_statement(s: Statement, lang="en") -> list[Check]:
    checks = []

    # 4. In each account: positions + cash = account total
    for acc in s.accounts:
        if not acc.positions:
            continue
        parts = sum(p.market_value for p in acc.positions) + acc.cash_value
        checks.append(Check(t("chk.account", lang, account=acc.account_name), _close(parts, acc.total_value),
                            t("chk.expected", lang, a=money(parts, lang), b=money(acc.total_value, lang))))

    # 5. All accounts add up to the grand total
    total = sum(acc.total_value for acc in s.accounts)
    checks.append(Check(t("chk.total", lang), _close(total, s.grand_total),
                        t("chk.expected", lang, a=money(total, lang), b=money(s.grand_total, lang))))
    return checks


def run_checks(client: ClientFile, lang: str = "en") -> list[Check]:
    checks = []
    if client.avis:
        checks += check_avis(client.avis, lang)
    if client.statement:
        checks += check_statement(client.statement, lang)
    return checks

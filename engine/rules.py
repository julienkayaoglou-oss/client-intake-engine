"""
STEP 4: The rules engine (plain Python, NO AI).

Each rule is a small function. It looks at the client and returns:
  - a Flag  -> "advisor, talk about this", with the numbers and the sources behind it
  - None    -> nothing to say

Why plain code and not AI?
  - Same client -> always the same flags. The AI can vary from one run to the next.
  - Every rule can be tested automatically (tests/test_rules.py).
  - A compliance officer can read the rule and its source and see exactly why a flag appeared.

Every number comes from sources.py with N("..."), so each flag can show its justification.
"""
from dataclasses import dataclass, field
from typing import Optional

from .countries import COUNTRIES
from .schema import ClientFile
from .sources import N


@dataclass
class Flag:
    rule_id: str
    title: str
    priority: str                 # "high", "medium" or "low"
    reason: str                   # the client's numbers that made the rule fire
    talking_point: str            # what the advisor could say
    sources: list[str] = field(default_factory=list)  # keys in sources.py, or URLs


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def marginal_rate(revenu_imposable: float, parts: float) -> float:
    """Marginal tax rate (TMI): the rate on the last euro earned.
    French tax is computed per 'part', so we divide income by the number of parts.
    Simplification: we ignore the cap on the family quotient (plafonnement)."""
    per_part = revenu_imposable / parts
    rate = 0.0
    for start, r in N("tax_brackets_2026"):
        if per_part > start:
            rate = r
    return rate


def total_cash(client: ClientFile) -> float:
    s = client.statement
    cash = 0.0
    for acc in s.accounts:
        if acc.account_type in ("compte_courant", "livret"):
            cash += acc.total_value
        else:
            cash += acc.cash_value + sum(p.market_value for p in acc.positions if p.asset_class == "cash")
    return cash


def has_account(client: ClientFile, account_type: str) -> bool:
    return bool(client.statement) and any(a.account_type == account_type for a in client.statement.accounts)


# ---------------------------------------------------------------------------
# Flag 1: PER (retirement plan)
# ---------------------------------------------------------------------------
def rule_per(c: ClientFile) -> Optional[Flag]:
    a = c.avis
    if not a or a.revenu_imposable is None:
        return None
    tmi = marginal_rate(a.revenu_imposable, a.nombre_parts)
    room = (a.plafond_per_declarant1 or 0) + (a.plafond_per_declarant2 or 0)
    if tmi < N("per_min_marginal_rate") or room <= 0:
        return None
    eligible = [p.name for p in c.profile.people if p.age < N("per_max_deductible_age")]
    if not eligible:
        return None
    saving = room * tmi
    text = (f"Each €100 paid into a PER lowers income tax by about €{tmi * 100:.0f}. "
            f"Unused room can be used for {N('per_carry_forward_years')} years. "
            f"Only people under {N('per_max_deductible_age')} can deduct: {', '.join(eligible)}.")
    if a.revenus_source_etrangere:
        text += (" Careful: part of the income is foreign (tax credit method), "
                 "so the real saving is lower. Check with a tax specialist.")
    return Flag(
        "per", "Retirement plan (PER) to lower income tax", "high",
        f"Marginal rate {tmi:.0%} and €{room:,.0f} of unused PER room on the tax notice "
        f"(max tax saving about €{saving:,.0f}).",
        text,
        ["tax_brackets_2026", "per_min_marginal_rate", "per_carry_forward_years", "per_max_deductible_age"],
    )


# ---------------------------------------------------------------------------
# Flag 2: Investment income taxed at the flat tax -> better wrappers
# ---------------------------------------------------------------------------
def rule_wrappers(c: ClientFile) -> Optional[Flag]:
    a = c.avis
    if not a:
        return None
    income = (a.revenus_capitaux_mobiliers or 0) + (a.plus_values_mobilieres or 0)
    if income <= N("investment_income_trigger"):
        return None
    tax = income * N("pfu_rate")
    return Flag(
        "wrappers", "Investment income taxed at 31.4%", "medium",
        f"€{income:,.0f} of dividends, interest and gains declared. At today's flat tax rate "
        f"({N('pfu_rate'):.1%}), the same income would cost about €{tax:,.0f} of tax.",
        f"In a PEA (after {N('pea_years_for_tax_benefit')} years) only social charges apply. "
        f"In assurance-vie, social charges stay at {N('assurance_vie_social_rate'):.1%} and are paid only "
        f"when money is taken out. Ask which account produces this income.",
        ["pfu_rate", "assurance_vie_social_rate", "pea_years_for_tax_benefit", "investment_income_trigger"],
    )


# ---------------------------------------------------------------------------
# Flag 3: High income surcharge (CEHR) and 20% minimum tax (CDHR)
# ---------------------------------------------------------------------------
def rule_high_income(c: ClientFile) -> Optional[Flag]:
    a = c.avis
    if not a or a.revenu_fiscal_reference is None:
        return None
    couple = a.situation_famille == "marie_pacse"
    limit = N("cehr_threshold_couple") if couple else N("cehr_threshold_single")
    if a.revenu_fiscal_reference <= limit:
        return None
    return Flag(
        "high_income", "High income surcharge (CEHR / CDHR)", "high",
        f"Revenu fiscal de référence €{a.revenu_fiscal_reference:,.0f} is above €{limit:,}.",
        "An extra 3-4% tax applies above this level, and a 20% minimum tax rate (CDHR) "
        "for 2025 and 2026 income. One-off income (like selling a company) can push a client over.",
        ["cehr_threshold_single", "cehr_threshold_couple"],
    )


# ---------------------------------------------------------------------------
# Flag 4: Too much in one company
# ---------------------------------------------------------------------------
def rule_concentration(c: ClientFile) -> Optional[Flag]:
    s = c.statement
    if not s or s.grand_total <= 0:
        return None
    big = []
    for acc in s.accounts:
        for p in acc.positions:
            share = p.market_value / s.grand_total
            if p.asset_class == "equity" and share > N("single_stock_limit"):
                big.append(f"{p.name} {share:.1%}")
    if not big:
        return None
    return Flag(
        "concentration", "Too much in one company", "high",
        f"Single stock above {N('single_stock_limit'):.0%} of all assets: {', '.join(big)}.",
        "If this company falls, the whole plan suffers. Discuss reducing step by step, "
        "and the tax cost of selling.",
        ["single_stock_limit"],
    )


# ---------------------------------------------------------------------------
# Flag 5: Too much cash
# ---------------------------------------------------------------------------
def rule_cash(c: ClientFile) -> Optional[Flag]:
    s = c.statement
    if not s or s.grand_total <= 0:
        return None
    cash = total_cash(c)
    share = cash / s.grand_total
    if share <= N("cash_limit"):
        return None
    return Flag(
        "cash", "High cash balance", "medium",
        f"Cash and savings accounts: €{cash:,.0f}, which is {share:.1%} of all assets.",
        "Ask what this cash is for (emergency fund, a house, fear of markets?). "
        "Money that waits too long loses value to inflation.",
        ["cash_limit"],
    )


# ---------------------------------------------------------------------------
# Flag 6 (your idea 2): Assurance-vie and age 70
# ---------------------------------------------------------------------------
def rule_assurance_vie_70(c: ClientFile) -> Optional[Flag]:
    before, after = N("av_allowance_before_70"), N("av_allowance_after_70")
    over_70 = [p for p in c.profile.people if p.age >= 70]
    closing = [p for p in c.profile.people if N("av_window_warning_age") <= p.age < 70]
    if over_70:
        names = ", ".join(f"{p.name} ({p.age})" for p in over_70)
        return Flag(
            "assurance_vie_70", "Assurance-vie: client is over 70", "medium",
            f"{names}: new money paid in from now on gets the smaller allowance.",
            f"Before 70: €{before:,} tax-free per beneficiary. After 70: only €{after:,} in total, "
            "but gains stay tax-free. Review beneficiaries and estate plan.",
            ["av_allowance_before_70", "av_allowance_after_70"],
        )
    if closing:
        names = ", ".join(f"{p.name} ({p.age}, {70 - p.age} years left)" for p in closing)
        return Flag(
            "assurance_vie_70", "Assurance-vie: the 'before 70' window is closing", "medium",
            f"{names}.",
            f"Money paid in before 70 passes up to €{before:,} per beneficiary tax-free. "
            f"After 70 it is only €{after:,} in total. Consider funding assurance-vie now.",
            ["av_allowance_before_70", "av_allowance_after_70", "av_window_warning_age"],
        )
    return None


# ---------------------------------------------------------------------------
# Flag 7 (your idea 3): Open a PEA early
# ---------------------------------------------------------------------------
def rule_open_pea(c: ClientFile) -> Optional[Flag]:
    s = c.statement
    if not s or has_account(c, "pea"):
        return None
    french_residents = [p for p in c.profile.people if p.country_of_residence == "FR"]
    if not french_residents:
        return None  # only French tax residents can open a PEA
    invested = sum(p.market_value for acc in s.accounts if acc.account_type == "compte_titres"
                   for p in acc.positions if p.asset_class in ("equity", "fund"))
    if invested <= 0:
        return None
    return Flag(
        "open_pea", "No PEA yet: open one early", "low",
        f"€{invested:,.0f} of shares and funds in a normal account (compte-titres), and no PEA.",
        f"The {N('pea_years_for_tax_benefit')}-year clock starts on the day the PEA is opened, even with a "
        f"small amount. Limit €{N('pea_ceiling'):,} per person. Only EU shares and eligible funds fit in it.",
        ["pea_years_for_tax_benefit", "pea_ceiling"],
    )


# ---------------------------------------------------------------------------
# Flag 8 (your idea 1): International client
# ---------------------------------------------------------------------------
def rule_international(c: ClientFile) -> Optional[Flag]:
    links: dict[str, list[str]] = {}  # country -> ["Thomas: works there", ...]
    for p in c.profile.people:
        for code in p.nationalities:
            links.setdefault(code, []).append(f"{p.name}: citizen")
        if p.country_of_work:
            links.setdefault(p.country_of_work, []).append(f"{p.name}: works there")
        links.setdefault(p.country_of_residence, []).append(f"{p.name}: lives there")
    if c.avis and c.avis.pays_revenus_etrangers:
        links.setdefault(c.avis.pays_revenus_etrangers, []).append("foreign income on tax notice")
    links.pop("FR", None)
    if not links:
        return None

    lines, urls = [], []
    for code, why in links.items():
        info = COUNTRIES.get(code)
        header = f"**{info['name'] if info else code}** ({'; '.join(why)})"
        if info and info["status"] == "ready":
            points = "".join(f"\n- {pt['text']}" for pt in info["points"])
            asks = " / ".join(info["questions"])
            lines.append(f"{header}:{points}\n- *Ask:* {asks}")
            urls += [pt["url"] for pt in info["points"] if pt["url"]]
        else:
            lines.append(f"{header}: not researched yet in our country table. "
                         "Check the rules for this country manually.")
    names = [COUNTRIES[c]["name"] if c in COUNTRIES else c for c in links]
    return Flag(
        "international", "International client", "high",
        "Links to other countries: " + ", ".join(names) + ".",
        "\n\n".join(lines),
        sorted(set(urls)),
    )


# ---------------------------------------------------------------------------
# YOUR RULE: an empty slot for your own idea (optional). See the guide.
# ---------------------------------------------------------------------------
def rule_my_rule(c: ClientFile) -> Optional[Flag]:
    return None


ALL_RULES = [
    rule_per, rule_wrappers, rule_high_income, rule_concentration, rule_cash,
    rule_assurance_vie_70, rule_open_pea, rule_international, rule_my_rule,
]

PRIORITY = {"high": 0, "medium": 1, "low": 2}


def run_rules(client: ClientFile) -> list[Flag]:
    flags = [f for rule in ALL_RULES if (f := rule(client)) is not None]
    return sorted(flags, key=lambda f: PRIORITY[f.priority])

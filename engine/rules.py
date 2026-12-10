"""
STEP 4: The rules engine (plain Python, NO AI).

Each rule is a small function. It looks at the client and returns:
  - a Flag  -> "advisor, talk about this", with the numbers and the sources behind it
  - None    -> nothing to say

Why plain code and not AI?
  - Same client -> always the same flags. The AI can vary from one run to the next.
  - Every rule can be tested automatically (tests/test_engine.py).
  - A compliance officer can read the rule and its source and see exactly why a flag appeared.

Every number comes from sources.py with N("..."). Every text comes from i18n.py with t("..."),
so the same rule speaks English, French or German.
"""
from dataclasses import dataclass, field
from typing import Optional

from .countries import COUNTRIES
from .i18n import country, money, pct, t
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
    cash = 0.0
    for acc in client.statement.accounts:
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
def rule_per(c: ClientFile, lang="en") -> Optional[Flag]:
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
    talk = t("per.talk", lang, pct=f"{tmi * 100:.0f}", years=N("per_carry_forward_years"),
             age=N("per_max_deductible_age"), names=", ".join(eligible))
    if a.revenus_source_etrangere:
        talk += t("per.foreign", lang)
    return Flag(
        "per", t("per.title", lang), "high",
        t("per.reason", lang, tmi=pct(tmi, lang), room=money(room, lang), saving=money(room * tmi, lang)),
        talk,
        ["tax_brackets_2026", "per_min_marginal_rate", "per_carry_forward_years", "per_max_deductible_age"],
    )


# ---------------------------------------------------------------------------
# Flag 2: Investment income taxed at the flat tax -> better wrappers
# ---------------------------------------------------------------------------
def rule_wrappers(c: ClientFile, lang="en") -> Optional[Flag]:
    a = c.avis
    if not a:
        return None
    income = (a.revenus_capitaux_mobiliers or 0) + (a.plus_values_mobilieres or 0)
    if income <= N("investment_income_trigger"):
        return None
    return Flag(
        "wrappers", t("wrappers.title", lang), "medium",
        t("wrappers.reason", lang, income=money(income, lang), rate=pct(N("pfu_rate"), lang, 1),
          tax=money(income * N("pfu_rate"), lang)),
        t("wrappers.talk", lang, years=N("pea_years_for_tax_benefit"),
          av_rate=pct(N("assurance_vie_social_rate"), lang, 1)),
        ["pfu_rate", "assurance_vie_social_rate", "pea_years_for_tax_benefit", "investment_income_trigger"],
    )


# ---------------------------------------------------------------------------
# Flag 3: High income surcharge (CEHR) and 20% minimum tax (CDHR)
# ---------------------------------------------------------------------------
def rule_high_income(c: ClientFile, lang="en") -> Optional[Flag]:
    a = c.avis
    if not a or a.revenu_fiscal_reference is None:
        return None
    couple = a.situation_famille == "marie_pacse"
    limit = N("cehr_threshold_couple") if couple else N("cehr_threshold_single")
    if a.revenu_fiscal_reference <= limit:
        return None
    return Flag(
        "high_income", t("high_income.title", lang), "high",
        t("high_income.reason", lang, rfr=money(a.revenu_fiscal_reference, lang), limit=money(limit, lang)),
        t("high_income.talk", lang),
        ["cehr_threshold_single", "cehr_threshold_couple"],
    )


# ---------------------------------------------------------------------------
# Flag 4: Too much in one company
# ---------------------------------------------------------------------------
def rule_concentration(c: ClientFile, lang="en") -> Optional[Flag]:
    s = c.statement
    if not s or s.grand_total <= 0:
        return None
    big = []
    for acc in s.accounts:
        for p in acc.positions:
            share = p.market_value / s.grand_total
            if p.asset_class == "equity" and share > N("single_stock_limit"):
                big.append(f"{p.name} {pct(share, lang, 1)}")
    if not big:
        return None
    return Flag(
        "concentration", t("concentration.title", lang), "high",
        t("concentration.reason", lang, limit=pct(N("single_stock_limit"), lang), items=", ".join(big)),
        t("concentration.talk", lang),
        ["single_stock_limit"],
    )


# ---------------------------------------------------------------------------
# Flag 5: Too much cash
# ---------------------------------------------------------------------------
def rule_cash(c: ClientFile, lang="en") -> Optional[Flag]:
    s = c.statement
    if not s or s.grand_total <= 0:
        return None
    cash = total_cash(c)
    share = cash / s.grand_total
    if share <= N("cash_limit"):
        return None
    return Flag(
        "cash", t("cash.title", lang), "medium",
        t("cash.reason", lang, cash=money(cash, lang), share=pct(share, lang, 1)),
        t("cash.talk", lang),
        ["cash_limit"],
    )


# ---------------------------------------------------------------------------
# Flag 6: Assurance-vie and age 70
# ---------------------------------------------------------------------------
def rule_assurance_vie_70(c: ClientFile, lang="en") -> Optional[Flag]:
    before, after = money(N("av_allowance_before_70"), lang), money(N("av_allowance_after_70"), lang)
    over_70 = [p for p in c.profile.people if p.age >= 70]
    closing = [p for p in c.profile.people if N("av_window_warning_age") <= p.age < 70]
    if over_70:
        names = ", ".join(f"{p.name} ({p.age})" for p in over_70)
        return Flag(
            "assurance_vie_70", t("av70.title_over", lang), "medium",
            t("av70.reason_over", lang, names=names),
            t("av70.talk_over", lang, before=before, after=after),
            ["av_allowance_before_70", "av_allowance_after_70"],
        )
    if closing:
        names = ", ".join(f"{p.name} ({t('av70.years_left', lang, age=p.age, left=70 - p.age)})" for p in closing)
        return Flag(
            "assurance_vie_70", t("av70.title_closing", lang), "medium",
            names + ".",
            t("av70.talk_closing", lang, before=before, after=after),
            ["av_allowance_before_70", "av_allowance_after_70", "av_window_warning_age"],
        )
    return None


# ---------------------------------------------------------------------------
# Flag 7: Open a PEA early
# ---------------------------------------------------------------------------
def rule_open_pea(c: ClientFile, lang="en") -> Optional[Flag]:
    s = c.statement
    if not s or has_account(c, "pea"):
        return None
    if not [p for p in c.profile.people if p.country_of_residence == "FR"]:
        return None  # only French tax residents can open a PEA
    invested = sum(p.market_value for acc in s.accounts if acc.account_type == "compte_titres"
                   for p in acc.positions if p.asset_class in ("equity", "fund"))
    if invested <= 0:
        return None
    return Flag(
        "open_pea", t("pea.title", lang), "low",
        t("pea.reason", lang, invested=money(invested, lang)),
        t("pea.talk", lang, years=N("pea_years_for_tax_benefit"), ceiling=money(N("pea_ceiling"), lang)),
        ["pea_years_for_tax_benefit", "pea_ceiling"],
    )


# ---------------------------------------------------------------------------
# Flag 8: International client
# ---------------------------------------------------------------------------
def rule_international(c: ClientFile, lang="en") -> Optional[Flag]:
    links: dict[str, list[str]] = {}  # country -> ["Thomas: works there", ...]
    for p in c.profile.people:
        for code in p.nationalities:
            links.setdefault(code, []).append(f"{p.name}: {t('intl.citizen', lang)}")
        if p.country_of_work:
            links.setdefault(p.country_of_work, []).append(f"{p.name}: {t('intl.works', lang)}")
        links.setdefault(p.country_of_residence, []).append(f"{p.name}: {t('intl.lives', lang)}")
    if c.avis and c.avis.pays_revenus_etrangers:
        links.setdefault(c.avis.pays_revenus_etrangers, []).append(t("intl.income", lang))
    links.pop("FR", None)
    links.pop("Other", None)
    if not links:
        return None

    lines, urls = [], []
    for code, why in links.items():
        info = COUNTRIES.get(code)
        header = f"**{country(code, lang)}** ({'; '.join(why)})"
        if info and info["status"] == "ready":
            points = "".join(f"\n- {pt['text'][lang]}" for pt in info["points"])
            asks = " / ".join(info["questions"][lang])
            lines.append(f"{header}:{points}\n- *{t('intl.ask', lang)}:* {asks}")
            urls += [pt["url"] for pt in info["points"] if pt["url"]]
        else:
            lines.append(f"{header}: {t('intl.unknown', lang)}")
    return Flag(
        "international", t("intl.title", lang), "high",
        t("intl.reason", lang, names=", ".join(country(c_, lang) for c_ in links)),
        "\n\n".join(lines),
        sorted(set(urls)),
    )


# ---------------------------------------------------------------------------
# Flags 9 to 13: full balance sheet, investor profile, family protection
# ---------------------------------------------------------------------------
def rule_ifi(c: ClientFile, lang="en") -> Optional[Flag]:
    from .wealth import ifi
    if not c.profile.real_estate:
        return None
    r = ifi(c)
    limit = money(N("ifi_threshold"), lang)
    if r["due"]:
        return Flag("ifi", t("ifi.title", lang), "medium",
                    t("ifi.reason", lang, net=money(r["net"], lang), limit=limit, tax=money(r["tax"], lang)),
                    t("ifi.talk", lang), ["ifi_threshold", "ifi_brackets", "ifi_main_home_allowance"])
    if 0 < r["gap"] <= N("ifi_threshold") * 0.15:
        return Flag("ifi", t("ifi.title_near", lang), "low",
                    t("ifi.reason_near", lang, net=money(r["net"], lang), gap=money(r["gap"], lang), limit=limit),
                    t("ifi.talk", lang), ["ifi_threshold", "ifi_main_home_allowance"])
    return None


def rule_debt(c: ClientFile, lang="en") -> Optional[Flag]:
    from .wealth import budget_view
    b = budget_view(c)
    if not b or b["ratio_ok"]:
        return None
    return Flag("debt", t("debt.title", lang), "medium",
                t("debt.reason", lang, loans=money(b["loans"], lang), income=money(b["income"], lang),
                  ratio=pct(b["ratio"], lang)),
                t("debt.talk", lang), ["debt_ratio_max"])


def rule_emergency(c: ClientFile, lang="en") -> Optional[Flag]:
    from .wealth import emergency
    if not c.statement:
        return None
    e = emergency(c, total_cash(c))
    if not e or e["ok"]:
        return None
    return Flag("emergency", t("emerg.title", lang), "medium",
                t("emerg.reason", lang, months=f"{e['months']:.1f}".replace(".", "," if lang != "en" else "."),
                  target=e["goal"]),
                t("emerg.talk", lang), ["emergency_months"] + (["emergency_months_unstable"] if e["unstable"] else []))


def rule_suitability(c: ClientFile, lang="en") -> Optional[Flag]:
    from .suitability import PROFILES, adequacy, profile_for
    if not c.statement:
        return None
    if not c.profile.risk:
        return Flag("suitability", t("suit.missing_title", lang), "high", t("suit.missing", lang),
                    t("suit.missing_talk", lang), ["mifid_suitability"])
    p = profile_for(c)
    a = adequacy(c, p["max_sri"])
    if a["fits"]:
        return None
    return Flag("suitability", t("suit.title", lang), "high",
                t("suit.reason", lang, profile=PROFILES[p["level"]][lang], max=p["max_sri"],
                  avg=f"{a['avg']:.1f}".replace(".", "," if lang != "en" else "."), above=pct(a["above_share"], lang)),
                t("suit.talk", lang), ["mifid_suitability", "sri_scale"])


def rule_partner(c: ClientFile, lang="en") -> Optional[Flag]:
    pr = c.profile
    if len(pr.people) < 2 or pr.union not in ("pacs", "cohabiting") or pr.has_will:
        return None
    key = "partner.reason_pacs" if pr.union == "pacs" else "partner.reason_free"
    return Flag("partner", t("partner.title", lang), "high", t(key, lang), t("partner.talk", lang),
                ["spouse_legal_share", "other_heir_rate"])


def rule_kyc(c: ClientFile, lang="en") -> Optional[Flag]:
    from .kyc import check
    k = check(c)
    if k["expired"]:
        return Flag("kyc", t("kyc.expired_title", lang), "high", t("kyc.expired", lang, names=", ".join(k["expired"])),
                    t("kyc.talk", lang), ["kyc_identity"])
    if not k["missing"]:
        return None
    prio = "high" if k["score"] < 0.6 else "medium"
    return Flag("kyc", t("kyc.title", lang), prio,
                t("kyc.reason", lang, n=len(k["missing"]), score=pct(k["score"], lang)),
                t("kyc.talk", lang), ["kyc_identity", "kyc_relationship", "crs_self_cert"])


def rule_pep(c: ClientFile, lang="en") -> Optional[Flag]:
    from .kyc import check
    k = check(c)
    if not k["enhanced"]:
        return None
    return Flag("pep", t("pep.title", lang), "high", t("pep.reason", lang, names=k["reasons"][0][1]),
                t("pep.talk", lang), ["pep_rule"])


# ---------------------------------------------------------------------------
# YOUR RULE: an empty slot for your own idea (optional). See the README.
# ---------------------------------------------------------------------------
def rule_my_rule(c: ClientFile, lang="en") -> Optional[Flag]:
    return None


ALL_RULES = [
    rule_per, rule_wrappers, rule_high_income, rule_concentration, rule_cash,
    rule_assurance_vie_70, rule_open_pea, rule_international,
    rule_ifi, rule_debt, rule_emergency, rule_suitability, rule_partner, rule_kyc, rule_pep, rule_my_rule,
]

PRIORITY = {"high": 0, "medium": 1, "low": 2}


def run_rules(client: ClientFile, lang: str = "en") -> list[Flag]:
    flags = [f for rule in ALL_RULES if (f := rule(client, lang)) is not None]
    return sorted(flags, key=lambda f: PRIORITY[f.priority])

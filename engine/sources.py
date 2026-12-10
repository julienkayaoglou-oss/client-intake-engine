"""
THE SOURCES TABLE: every number the engine uses, and WHY we use it.

Each number has:
  value    -> the number itself
  kind     -> "law"    = fixed by law, we cannot choose it
              "policy" = OUR choice (like a bank's internal rule). You must be able to explain it.
              "fact"   = a statistic, used only for context
  meaning  -> what it is, in simple words
  source   -> where it comes from (law name or article)
  url      -> link to check it
  checked  -> the date we checked it

Rules in rules.py never write a number directly. They always ask this table: N("pfu_rate").
So if a law changes, you change ONE line here, and the dashboard shows the new source.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Number:
    value: object
    kind: str
    meaning: str
    source: str
    url: str
    checked: str


CHECKED = "2026-12-10"

SOURCES: dict[str, Number] = {
    # ---------------- FRANCE: income tax ----------------
    "tax_brackets_2026": Number(
        value=[(0, 0.0), (11_600, 0.11), (29_579, 0.30), (84_577, 0.41), (181_917, 0.45)],
        kind="law",
        meaning="French income tax brackets for 2025 income (paid in 2026), per 'part'. "
                "Each pair = (income where the rate starts, rate).",
        source="Loi de finances pour 2026 (JO of 20 Feb 2026), brackets indexed +0.9%",
        url="https://www.moneyvox.fr/impot/actualites/107671/voici-le-nouveau-bareme-officiel-de-impot-sur-le-revenu-pour-2026",
        checked=CHECKED,
    ),
    "pfu_rate": Number(
        value=0.314,
        kind="law",
        meaning="Flat tax (PFU) on dividends, interest and capital gains in a normal account: "
                "12.8% income tax + 18.6% social charges",
        source="LFSS 2026 (CSG increase), applies since 1 Jan 2026",
        url="https://www.legifiscal.fr/reperes-fiscaux/flat-tax-pfu-champ-application-taux-applicables-2026.html",
        checked=CHECKED,
    ),
    "assurance_vie_social_rate": Number(
        value=0.172,
        kind="law",
        meaning="Social charges on assurance-vie gains stay at 17.2% (they did not rise to 18.6%)",
        source="LFSS 2026",
        url="https://www.legifiscal.fr/reperes-fiscaux/flat-tax-pfu-champ-application-taux-applicables-2026.html",
        checked=CHECKED,
    ),
    "livret_a_rate": Number(
        value=0.017,
        kind="law",
        meaning="Interest rate of the Livret A and the LDDS since 1 August 2026",
        source="Gouvernement, info.gouv.fr (1 August 2026)",
        url="https://www.info.gouv.fr/actualite/augmentation-du-taux-du-livret-a-a-compter-du-1er-aout-2026",
        checked=CHECKED,
    ),
    "fonds_euros_avg": Number(
        value=0.0263,
        kind="policy",
        meaning="Average fonds euros return in 2025 (ACPR). Our estimate for a contract whose own rate we do not know",
        source="ACPR via Moneyvox (30 June 2026)",
        url="https://www.moneyvox.fr/assurance-vie/actualites/108096/le-taux-moyen-reste-a-2-63-en-2025-comme-en-2024-selon-acpr",
        checked=CHECKED,
    ),
    "pfu_income_tax_part": Number(
        value=0.128,
        kind="law",
        meaning="Income tax part of the flat tax (the rest of the 31.4% is social charges)",
        source="CGI art. 200 A",
        url="https://www.legifiscal.fr/reperes-fiscaux/flat-tax-pfu-champ-application-taux-applicables-2026.html",
        checked=CHECKED,
    ),
    "social_charges_capital": Number(
        value=0.186,
        kind="law",
        meaning="Social charges on dividends, interest and gains received from 2026 (17.2% before)",
        source="LFSS 2026: CSG goes from 9.2% to 10.6%",
        url="https://advizexperts.fr/dividendes-sas-2026-flat-tax-bareme-progressif/",
        checked=CHECKED,
    ),
    "dividend_allowance": Number(
        value=0.40,
        kind="law",
        meaning="If the client chooses the tax scale instead of the flat tax, only 60% of dividends are taxed",
        source="CGI art. 158-3-2°",
        url="https://advizexperts.fr/dividendes-sas-2026-flat-tax-bareme-progressif/",
        checked=CHECKED,
    ),
    "csg_deductible": Number(
        value=0.068,
        kind="law",
        meaning="With the tax scale option, 6.8% of the income (part of the CSG) is deducted from next year's taxable income",
        source="CGI art. 154 quinquies",
        url="https://advizexperts.fr/dividendes-sas-2026-flat-tax-bareme-progressif/",
        checked=CHECKED,
    ),
    # ---------------- FRANCE: PER (retirement plan) ----------------
    "per_carry_forward_years": Number(
        value=5,
        kind="law",
        meaning="Unused PER deduction room can be used for 5 years (was 3), from 2026 income",
        source="Loi de finances pour 2026",
        url="https://www.legifiscal.fr/actualites-fiscales/4438-mesures-loi-finances-2026-per-versement-70-ans.html",
        checked=CHECKED,
    ),
    "per_max_deductible_age": Number(
        value=70,
        kind="law",
        meaning="PER payments made from age 70 are no longer tax-deductible (since 1 Jan 2026)",
        source="Loi de finances pour 2026",
        url="https://www.legifiscal.fr/actualites-fiscales/4438-mesures-loi-finances-2026-per-versement-70-ans.html",
        checked=CHECKED,
    ),
    "per_min_marginal_rate": Number(
        value=0.30,
        kind="policy",
        meaning="We suggest PER only when the marginal tax rate is 30% or more. "
                "Below that, the tax saving today is small.",
        source="Our choice. 30% is the first 'high' bracket of the French scale.",
        url="",
        checked=CHECKED,
    ),
    # ---------------- FRANCE: high income surcharge ----------------
    "cehr_threshold_single": Number(
        value=250_000,
        kind="law",
        meaning="High income surcharge (CEHR) starts above this revenu fiscal de référence, single person",
        source="CGI art. 223 sexies",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F31130",
        checked=CHECKED,
    ),
    "cehr_threshold_couple": Number(
        value=500_000,
        kind="law",
        meaning="Same, for a married or PACS couple taxed together. "
                "Same thresholds for the 20% minimum tax (CDHR) on 2025 and 2026 income.",
        source="CGI art. 223 sexies; CDHR (LF 2025, extended)",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F31130",
        checked=CHECKED,
    ),
    # ---------------- FRANCE: assurance-vie and inheritance ----------------
    "av_allowance_before_70": Number(
        value=152_500,
        kind="law",
        meaning="Tax-free amount PER BENEFICIARY for assurance-vie money paid in before age 70",
        source="CGI art. 990 I",
        url="https://bofip.impots.gouv.fr/doctrine/BOI-TCAS-AUT-60",
        checked=CHECKED,
    ),
    "av_allowance_after_70": Number(
        value=30_500,
        kind="law",
        meaning="Tax-free amount IN TOTAL (all beneficiaries together) for money paid in after age 70",
        source="CGI art. 757 B",
        url="https://www.allianz.fr/assurance-particulier/epargne-retraite/assurance-vie/conseils-pratiques/fiscalite-deces-assurance-vie.html",
        checked=CHECKED,
    ),
    "av_window_warning_age": Number(
        value=60,
        kind="policy",
        meaning="From this age we remind the advisor that the 'before 70' window is closing",
        source="Our choice: about 10 years before 70 leaves time to plan",
        url="",
        checked=CHECKED,
    ),
    # ---------------- FRANCE: PEA ----------------
    "pea_ceiling": Number(
        value=150_000,
        kind="law",
        meaning="Maximum you can pay into a classic PEA",
        source="Code monétaire et financier; Service-Public F2385",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F2385",
        checked=CHECKED,
    ),
    "pea_years_for_tax_benefit": Number(
        value=5,
        kind="law",
        meaning="After 5 years, PEA gains are free of income tax (only social charges). "
                "The clock starts the day the PEA is opened. Only French tax residents can open one.",
        source="Service-Public F2385",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F2385",
        checked=CHECKED,
    ),
    # ---------------- Portfolio rules (our policies) ----------------
    "investment_income_trigger": Number(
        value=2_000,
        kind="policy",
        meaning="Dividends + interest + gains taxed at the flat tax above this amount -> talk about wrappers",
        source="Our choice: at 31.4%, €2,000 of income costs about €630 of tax per year",
        url="",
        checked=CHECKED,
    ),
    "single_stock_limit": Number(
        value=0.10,
        kind="policy",
        meaning="One single company above 10% of all assets -> concentration risk",
        source="Our choice, same line as EU fund rules (UCITS Directive 2009/65/EC art. 52: "
               "a fund may not hold more than 10% in one issuer)",
        url="https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32009L0065",
        checked=CHECKED,
    ),
    "cash_limit": Number(
        value=0.10,
        kind="policy",
        meaning="Cash (current account + savings accounts) above 10% of all assets -> ask why",
        source="Our choice",
        url="",
        checked=CHECKED,
    ),
    # ---------------- Number checks ----------------
    "tolerance_eur": Number(
        value=5,
        kind="policy",
        meaning="Differences of up to €5 are treated as rounding, not as errors",
        source="Our choice",
        url="",
        checked=CHECKED,
    ),
}


def N(key: str):
    """Get the value of a number from the table. Example: N('pfu_rate') -> 0.314"""
    return SOURCES[key].value

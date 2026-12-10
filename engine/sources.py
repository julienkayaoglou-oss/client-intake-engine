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
    # ---------------- FRANCE: family (quotient familial) ----------------
    "qf_half_part_cap": Number(
        value=1_807,
        kind="law",
        meaning="Most tax a family can save for each extra half-part (children). "
                "Couple = 2 parts, 1st and 2nd child +0.5 each, 3rd child and after +1 each.",
        source="CGI art. 197, 2026 tax return (2025 income)",
        url="https://www.economie.gouv.fr/particuliers/gerer-mon-impot-sur-le-revenu/quotient-familial-et-impot-sur-le-revenu-comment-ca",
        checked=CHECKED,
    ),
    # ---------------- FRANCE: gifts to charities ----------------
    "gift_charity_rate": Number(
        value=0.66,
        kind="law",
        meaning="Tax reduction for gifts to associations and foundations of public interest",
        source="CGI art. 200",
        url="https://www.legifiscal.fr/reperes-fiscaux/reduction-impot-dons-taux-applicables.html",
        checked=CHECKED,
    ),
    "gift_charity_income_cap": Number(
        value=0.20,
        kind="law",
        meaning="Gifts count up to 20% of taxable income. Above that, the rest moves to the next 5 years.",
        source="CGI art. 200",
        url="https://www.legifiscal.fr/reperes-fiscaux/reduction-impot-dons-taux-applicables.html",
        checked=CHECKED,
    ),
    "gift_help_rate": Number(
        value=0.75,
        kind="law",
        meaning="Higher reduction for gifts that give free meals, care or housing to people in difficulty",
        source="CGI art. 200 ('Coluche' rule)",
        url="https://www.legifiscal.fr/reperes-fiscaux/reduction-impot-dons-taux-applicables.html",
        checked=CHECKED,
    ),
    "gift_help_ceiling": Number(
        value=2_000,
        kind="law",
        meaning="Most gifts per year at 75% (payments from 14 Oct 2025). Above it, the rest gets 66%.",
        source="CGI art. 200, ceiling raised from €1,000 to €2,000",
        url="https://www.legifiscal.fr/reperes-fiscaux/reduction-impot-dons-taux-applicables.html",
        checked=CHECKED,
    ),
    # ---------------- FRANCE: gifts to children and partner ----------------
    "donation_child_allowance": Number(
        value=100_000,
        kind="law",
        meaning="Tax-free gift from EACH parent to EACH child, renewed every 15 years",
        source="CGI art. 779",
        url="https://www.impots.gouv.fr/particulier/questions/que-puis-je-donner-mes-enfants-petits-enfants-sans-avoir-payer-de-droits",
        checked=CHECKED,
    ),
    "donation_cash_extra": Number(
        value=31_865,
        kind="law",
        meaning="Extra tax-free gift of money (don familial), with conditions on the age of giver and child",
        source="CGI art. 790 G",
        url="https://www.impots.gouv.fr/particulier/questions/que-puis-je-donner-mes-enfants-petits-enfants-sans-avoir-payer-de-droits",
        checked=CHECKED,
    ),
    "donation_home_extra": Number(
        value=100_000,
        kind="law",
        meaning="Temporary: extra tax-free gift of money per giver to buy or build a main home or for energy "
                "works, used within 6 months. Max €300,000 per child. Only gifts made until 31 Dec 2026.",
        source="CGI art. 790 A bis (gifts from 15 Feb 2025 to 31 Dec 2026)",
        url="https://www.impots.gouv.fr/particulier/questions/que-puis-je-donner-mes-enfants-petits-enfants-sans-avoir-payer-de-droits",
        checked=CHECKED,
    ),
    "donation_home_end": Number(
        value="2026-12-31",
        kind="law",
        meaning="Last day for the temporary home gift",
        source="CGI art. 790 A bis",
        url="https://www.impots.gouv.fr/particulier/questions/que-puis-je-donner-mes-enfants-petits-enfants-sans-avoir-payer-de-droits",
        checked=CHECKED,
    ),
    "donation_child_brackets": Number(
        value=[(0, 0.05), (8_072, 0.10), (12_109, 0.15), (15_932, 0.20), (552_324, 0.30),
               (902_838, 0.40), (1_805_677, 0.45)],
        kind="law",
        meaning="Gift and inheritance tax between parents and children, after the allowance",
        source="CGI art. 777",
        url="https://www.impots.gouv.fr/particulier/calcul-et-paiement-des-droits",
        checked=CHECKED,
    ),
    "donation_spouse_allowance": Number(
        value=80_724,
        kind="law",
        meaning="Tax-free gift to a husband, wife or PACS partner",
        source="CGI art. 790 E and 790 F",
        url="https://www.impots.gouv.fr/particulier/calcul-et-paiement-des-droits",
        checked=CHECKED,
    ),
    "donation_spouse_brackets": Number(
        value=[(0, 0.05), (8_072, 0.10), (15_932, 0.15), (31_865, 0.20), (552_324, 0.30),
               (902_838, 0.40), (1_805_677, 0.45)],
        kind="law",
        meaning="Gift tax between husband and wife or PACS partners, after the allowance",
        source="CGI art. 777",
        url="https://www.impots.gouv.fr/particulier/calcul-et-paiement-des-droits",
        checked=CHECKED,
    ),
    "inheritance_spouse_exempt": Number(
        value=True,
        kind="law",
        meaning="A surviving husband, wife or PACS partner pays no inheritance tax",
        source="CGI art. 796-0 bis",
        url="https://www.impots.gouv.fr/particulier/questions/comment-dois-je-calculer-les-droits-de-succession",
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

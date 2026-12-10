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
    # ---------------- FRANCE: income tax step by step (revenus 2025, déclaration 2026) ----------------
    "salary_deduction": Number(
        value={"rate": 0.10, "min": 509, "max": 14_555}, kind="law",
        meaning="Automatic 10% deduction on salaries for work costs, per person, with a minimum and a maximum. "
                "The person can choose real costs instead.",
        source="CGI art. 83, 3°; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "pension_deduction": Number(
        value={"rate": 0.10, "min": 454, "max": 4_439}, kind="law",
        meaning="10% deduction on pensions: minimum per pensioner, maximum for the whole household.",
        source="CGI art. 158, 5-a; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "km_scale": Number(
        value={"thermal": {3: [(0.529, 0), (0.316, 1_065), (0.370, 0)], 4: [(0.606, 0), (0.340, 1_330), (0.407, 0)],
                              5: [(0.636, 0), (0.357, 1_395), (0.427, 0)], 6: [(0.665, 0), (0.374, 1_457), (0.447, 0)],
                              7: [(0.697, 0), (0.394, 1_515), (0.470, 0)]},
               "electric_bonus": 0.20, "bands": [5_000, 20_000]}, kind="law",
        meaning="Car costs for work: per CV, (rate per km, fixed part) for up to 5,000 km, 5,001 to 20,000 km, "
                "above 20,000 km. Electric cars +20%. Capped at 7 CV. Unchanged for 2025 income.",
        source="Barème kilométrique fiscal, revenus 2025 (arrêté, unchanged since 2024)",
        url="https://www.legifiscal.fr/reperes-fiscaux/bareme-kilometrique-fiscal.html", checked=CHECKED),
    "micro_foncier": Number(
        value={"limit": 15_000, "allowance": 0.30}, kind="law",
        meaning="Rent from unfurnished homes up to 15,000 € a year: 30% off for costs, nothing else to deduct. "
                "Above, or by choice for 3 years, the real regime (form 2044).",
        source="CGI art. 32; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "deficit_foncier": Number(
        value={"global": 10_700, "energy": 21_400, "carry_years": 10, "keep_renting_years": 3}, kind="law",
        meaning="A rental loss (real regime) lowers other income by up to 10,700 € a year, without the loan interest. "
                "21,400 € for energy works from class E-G to A-D paid in 2026 and 2027. The rest is used on "
                "rent of the next 10 years. The home must stay rented until the end of the 3rd year.",
        source="CGI art. 156, I-3°; BOFiP BOI-RFPI-BASE-30-20; LF 2026 (energy limit)",
        url="https://www.weblex.fr/weblex-actualite/deficit-foncier-le-plafond-majore-de-21-400-eur-precise-pour-2026-et-2027",
        checked=CHECKED),
    "social_charges_property": Number(
        value=0.172, kind="law",
        meaning="Social charges on unfurnished rent: they stay at 17.2% in 2026 (the 18.6% rate is for dividends, "
                "interest and furnished rent).",
        source="LFSS 2026, CSG on capital income",
        url="https://www.lafinancepourtous.com/2026/01/20/csg-quels-sont-les-placements-concernes-par-la-hausse-de-la-contribution-sociale-generalisee/",
        checked=CHECKED),
    "alimony_adult_child": Number(
        value=6_855, kind="law",
        meaning="Money given to an adult child who is not attached to the parents' return: deductible up to "
                "6,855 € per child per year. The child declares it as income.",
        source="CGI art. 156, II-2°; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "attach_age": Number(
        value={"any": 21, "student": 25}, kind="law",
        meaning="An adult child can join the parents' tax return until age 21, or 25 if a student.",
        source="CGI art. 6, 3",
        url="https://www.impots.gouv.fr/particulier/questions/mon-enfant-est-majeur-comment-le-declarer", checked=CHECKED),
    "qf_caps": Number(
        value={"half": 1_807, "single_parent_first": 4_262, "raised_alone": 1_079}, kind="law",
        meaning="Most tax saved per extra half-part: 1,807 € in general; 4,262 € for the first two half-parts "
                "of a parent living alone (case T); 1,079 € for a person who raised a child alone (case L).",
        source="CGI art. 197, I-2; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "decote": Number(
        value={"single": (1_982, 897), "couple": (3_277, 1_483), "rate": 0.4525}, kind="law",
        meaning="Small tax bills are reduced: if the tax is below 1,982 € (single) or 3,277 € (couple), "
                "minus 897 € (or 1,483 €) minus 45.25% of the tax.",
        source="CGI art. 197, I-4; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "elderly_allowance": Number(
        value=[(17_670, 2_822), (28_430, 1_411)], kind="law",
        meaning="People over 65: 2,822 € off the taxable income if it is up to 17,670 €, 1,411 € up to 28,430 €.",
        source="CGI art. 157 bis; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "childcare_credit": Number(
        value={"ceiling": 3_500, "rate": 0.50, "age": 6}, kind="law",
        meaning="Childcare outside the home for children under 6: tax credit of 50% of up to 3,500 € per child.",
        source="CGI art. 200 quater B; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "home_help_credit": Number(
        value={"ceiling": 12_000, "per_child": 1_500, "max": 15_000, "rate": 0.50}, kind="law",
        meaning="Help at home (cleaning, gardening, nanny at home): tax credit of 50% of up to 12,000 €, "
                "+1,500 € per child, at most 15,000 €.",
        source="CGI art. 199 sexdecies; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "school_reduction": Number(
        value={"college": 61, "lycee": 153, "sup": 183}, kind="law",
        meaning="Tax reduction per child at school: middle school 61 €, high school 153 €, higher education 183 €.",
        source="CGI art. 199 quater F; Brochure pratique IR 2026, aide-mémoire (revenus 2025)", url="https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", checked=CHECKED),
    "niches_cap": Number(
        value=10_000, kind="law",
        meaning="Most a household can save each year with tax credits and reductions together "
                "(gifts to charities and school costs are not counted).",
        source="CGI art. 200-0 A",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F31179", checked=CHECKED),
    "pas_neutral": Number(
        value=[(0, 0), (1_635, .005), (1_698, .013), (1_807, .021), (1_928, .029), (2_060, .035), (2_170, .041),
               (2_315, .053), (2_738, .075), (3_135, .099), (3_571, .119), (4_019, .138), (4_690, .158),
               (5_624, .179), (7_037, .20), (8_789, .24), (12_200, .28), (16_523, .33), (25_937, .38), (55_558, .43)],
        kind="law",
        meaning="Neutral rate of the withholding tax (prélèvement à la source), mainland France, by monthly salary. "
                "Used when the client does not want the employer to see the household's rate.",
        source="BOFiP BOI-BAREME-000037 (grid from 1 May 2026)",
        url="https://bofip.impots.gouv.fr/bofip/11255-PGP.html/identifiant=BOI-BAREME-000037-20260407", checked=CHECKED),
    "foreign_income_credit": Number(
        value="credit = French tax", kind="law",
        meaning="Salary taxed in Luxembourg or Switzerland: declared in France to set the rate, then a tax credit "
                "equal to the French tax on it (tax treaties). In practice it raises the rate on the other income.",
        source="Convention fiscale France-Luxembourg (2018), case 8TK; Frontaliers Grand Est, pas-à-pas 2025",
        url="https://frontaliers-grandest.eu/wp-content/uploads/2025/04/pas-a-pas_convention_franco-luxembourgeoise_2025.pdf",
        checked=CHECKED),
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
    # ---------------- FRANCE: real estate wealth tax (IFI) ----------------
    "ifi_threshold": Number(
        value=1_300_000,
        kind="law",
        meaning="IFI is due when NET real estate wealth on 1 January is above this amount",
        source="CGI art. 964 and 977 (service-public.gouv.fr, checked 6 March 2026)",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F138",
        checked=CHECKED,
    ),
    "ifi_brackets": Number(
        value=[(0, 0.0), (800_000, 0.005), (1_300_000, 0.007), (2_570_000, 0.01), (5_000_000, 0.0125),
               (10_000_000, 0.015)],
        kind="law",
        meaning="IFI rates on net taxable real estate. Each pair = (amount where the rate starts, rate).",
        source="CGI art. 977",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F138",
        checked=CHECKED,
    ),
    "ifi_decote": Number(
        value=(1_400_000, 17_500, 0.0125),
        kind="law",
        meaning="Reduction between 1.3 and 1.4 million: 17,500 € minus 1.25% of net taxable real estate",
        source="CGI art. 977",
        url="https://www.service-public.gouv.fr/particuliers/vosdroits/F138",
        checked=CHECKED,
    ),
    "ifi_main_home_allowance": Number(
        value=0.30,
        kind="law",
        meaning="The main home owned directly (not through an SCI) counts for 70% of its value",
        source="CGI art. 973",
        url="https://www.indy.fr/guide/sci/fiscalite/ifi/bareme/",
        checked=CHECKED,
    ),
    # ---------------- Loans (bank rule) ----------------
    "debt_ratio_max": Number(
        value=0.35,
        kind="law",
        meaning="Banks may lend if loan payments stay under 35% of net income (insurance included). "
                "Banks can go above for 20% of their new loans.",
        source="HCSF norm (legally binding since 1 Jan 2022), ACPR report on housing loans 2025",
        url="https://acpr.banque-france.fr/system/files/2026-07/202607_AS183_Financement_habitat_2025.pdf",
        checked=CHECKED,
    ),
    "emergency_months": Number(
        value=3,
        kind="policy",
        meaning="Keep at least 3 months of spending on accounts that can be used at once",
        source="Our choice: common advice from banks and consumer guides (3 to 6 months)",
        url="",
        checked=CHECKED,
    ),
    # ---------------- Inheritance ----------------
    "reserve_children": Number(
        value={1: 1 / 2, 2: 2 / 3, 3: 3 / 4},
        kind="law",
        meaning="Part of the estate that MUST go to the children (réserve): 1 child 1/2, 2 children 2/3, "
                "3 or more 3/4. The rest (quotité disponible) can go to anyone by will.",
        source="Code civil art. 913",
        url="https://www.legifrance.gouv.fr/codes/id/LEGISCTA000006150544/",
        checked=CHECKED,
    ),
    "spouse_legal_share": Number(
        value=0.25,
        kind="law",
        meaning="Without a will, a married spouse gets 1/4 in full ownership, or (if all children are "
                "common) can choose the usufruct of everything instead. A PACS partner gets nothing without a will.",
        source="Code civil art. 757 (notaires.fr)",
        url="https://www.notaires.fr/fr/donation-succession/succession/les-droits-du-conjoint-survivant",
        checked=CHECKED,
    ),
    "usufruct_scale": Number(
        value=[(21, 0.9), (31, 0.8), (41, 0.7), (51, 0.6), (61, 0.5), (71, 0.4), (81, 0.3), (91, 0.2), (999, 0.1)],
        kind="law",
        meaning="Value of a usufruct by age of the person who has it. Pair = (under this age, share of full value).",
        source="CGI art. 669",
        url="https://bofip.impots.gouv.fr/export/pdf/3849",
        checked=CHECKED,
    ),
    "av_990i_rates": Number(
        value=(852_500, 0.20, 0.3125),
        kind="law",
        meaning="Assurance-vie paid before 70, above the 152,500 € allowance: 20% up to 852,500 € per beneficiary, "
                "31.25% above. Husband, wife and PACS partner pay nothing.",
        source="CGI art. 990 I (Allianz guide, 6 Nov 2026)",
        url="https://www.allianz.fr/assurance-particulier/epargne-retraite/assurance-vie/conseils-pratiques/fiscalite-deces-assurance-vie.html",
        checked=CHECKED,
    ),
    "other_heir_rate": Number(
        value=(1_594, 0.60),
        kind="law",
        meaning="People with no family link (for example an unmarried partner): allowance 1,594 €, then 60%",
        source="CGI art. 777 and 788 (notaires.fr, updated 28 Aug 2025)",
        url="https://www.notaires.fr/fr/donation-succession/succession/succession-ordres-des-heritiers-et-bareme-des-droits-de-succession",
        checked=CHECKED,
    ),
    # ---------------- Inheritance: no children, blended family, past gifts ----------------
    "siblings_rate": Number(
        value=(15_932, [(0, 0.35), (24_430, 0.45)]),
        kind="law",
        meaning="Brothers and sisters: allowance 15,932 €, then 35% up to 24,430 € and 45% above. "
                "Fully exempt if single (or widowed, divorced), over 50 or disabled, and living with the deceased "
                "for the last 5 years (CGI art. 796-0 ter).",
        source="CGI art. 777, 779 IV and 796-0 ter (notaires.fr, updated 28 Aug 2025)",
        url="https://www.notaires.fr/fr/donation-succession/succession/succession-ordres-des-heritiers-et-bareme-des-droits-de-succession",
        checked=CHECKED,
    ),
    "disabled_allowance": Number(
        value=159_325,
        kind="law",
        meaning="Extra allowance for an heir with a disability, added to the family allowance",
        source="CGI art. 779 II (notaires.fr, updated 28 Aug 2025)",
        url="https://www.notaires.fr/fr/donation-succession/succession/succession-ordres-des-heritiers-et-bareme-des-droits-de-succession",
        checked=CHECKED,
    ),
    "no_children_shares": Number(
        value={"spouse_2parents": (0.5, 0.25), "spouse_1parent": (0.75, 0.25), "both_parents_siblings": 0.25},
        kind="law",
        meaning="No children, no will. Married: the spouse takes 1/2 if both parents live (each parent 1/4), "
                "3/4 if one parent lives, everything if none. Not married: each living parent takes 1/4, "
                "brothers and sisters share the rest.",
        source="Code civil art. 757-1, 757-2 and 738 (e-Justice portal of the EU, France page)",
        url="https://e-justice.europa.eu/pdf-export/2368_fr",
        checked=CHECKED,
    ),
    "blended_family_spouse": Number(
        value=0.25,
        kind="law",
        meaning="When at least one child is not a child of both spouses, the spouse without a will gets 1/4 in full "
                "ownership only (no usufruct choice).",
        source="Code civil art. 757",
        url="https://hayot-expertise.fr/blog/donation-au-dernier-vivant",
        checked=CHECKED,
    ),
    "dernier_vivant_free": Number(
        value={1: 1 / 2, 2: 1 / 3, 3: 1 / 4},
        kind="law",
        meaning="Donation au dernier vivant: the spouse chooses (a) the free part in full ownership "
                "(1/2 with 1 child, 1/3 with 2, 1/4 with 3 or more), (b) 1/4 full ownership + 3/4 usufruct, "
                "or (c) usufruct of everything.",
        source="Code civil art. 1094-1",
        url="https://hayot-expertise.fr/blog/donation-au-dernier-vivant",
        checked=CHECKED,
    ),
    "main_home_succession_allowance": Number(
        value=0.20,
        kind="law",
        meaning="At death, the main home is valued 20% lower for the tax if the spouse, PACS partner or a minor "
                "child still lives in it.",
        source="CGI art. 764 bis (BOFiP BOI-ENR-DMTG-10-40-10-20)",
        url="https://bofip.impots.gouv.fr/bofip/1774-PGP.html",
        checked=CHECKED,
    ),
    "gift_recall_years": Number(
        value=15,
        kind="law",
        meaning="Gifts made less than 15 years ago use the same allowance: they are added back at death "
                "(rappel fiscal).",
        source="CGI art. 784 (BOFiP BOI-ENR-DMTG-10-50-50)",
        url="https://bofip.impots.gouv.fr/doctrine/pgp/1767-PGP",
        checked=CHECKED,
    ),
    # ---------------- Structuring ideas (SCI, holding, Dutreil, gifts) ----------------
    "dutreil": Number(
        value={"exempt": 0.75, "collective_years": 2, "individual_years": 6},
        kind="law",
        meaning="Company shares passed on to family: 75% of the value is free of gift and inheritance tax if the "
                "family keeps them (2 years together, then 6 years each heir, since 21 Feb 2026) and one of them "
                "runs the company. Since 2026, assets not used for the business are excluded.",
        source="CGI art. 787 B, changed by the Loi de finances pour 2026 (notaires.fr)",
        url="https://www.notaires.fr/fr/entreprise/transmission-reprise/dispositif-dutreil-et-transmission-dentreprise-familiale",
        checked=CHECKED,
    ),
    "av_757b": Number(
        value=30_500,
        kind="law",
        meaning="Assurance-vie paid in AFTER 70: one allowance of 30,500 € for all beneficiaries together; above it, "
                "the payments (not the gains) are taxed like an inheritance. Spouse and PACS partner pay nothing.",
        source="CGI art. 757 B (Que Choisir, 2025)",
        url="https://www.quechoisir.org/actualite-primes-versees-sur-une-assurance-vie-apres-70-ans-du-flou-assume-dans-la-repartition-de-l-abattement-de-30-500-eur-n116166/",
        checked=CHECKED,
    ),
    "apport_cession": Number(
        value={"reinvest": 0.70, "years": 3, "keep_years": 5},
        kind="law",
        meaning="Selling a company through a holding: the tax on the gain is postponed if the holding reinvests 70% "
                "of the price in business activities within 3 years and keeps them 5 years (Loi de finances 2026).",
        source="CGI art. 150-0 B ter, changed by the Loi de finances pour 2026 (legifiscal.fr)",
        url="https://www.legifiscal.fr/actualites-fiscales/4421-loi-finances-2026-durcissement-dispositif-apportcession.html",
        checked=CHECKED,
    ),
    "sci_family": Number(
        value="SCI",
        kind="fact",
        meaning="A family property company (SCI) lets parents give shares little by little within the allowances, "
                "keep control as managers, give only the bare ownership, and avoid joint ownership between heirs.",
        source="notaires.fr, La société civile immobilière familiale",
        url="https://www.notaires.fr/fr/immobilier-fiscalite/fiscalite-et-gestion-du-patrimoine/la-societe-civile-immobiliere-familiale-sci",
        checked=CHECKED,
    ),
    "donation_partage": Number(
        value=31_865,
        kind="law",
        meaning="A donation-partage fixes the value of the gifts on the day of the gift: no new calculation at death, "
                "fewer disputes. It can skip a generation (to grandchildren: 31,865 € allowance per grandparent).",
        source="Code civil art. 1075 and following; CGI art. 790 B (notaires.fr)",
        url="https://www.notaires.fr/fr/donation-succession/donation/succession-donation-partage-et-donation-transgenerationnelle?lang=en",
        checked=CHECKED,
    ),
    "emergency_months_unstable": Number(
        value=6,
        kind="policy",
        meaning="Safety cushion target when an income is not stable (fixed-term contract, temp work, self-employed): "
                "6 months instead of 3",
        source="Our choice: an irregular income needs a bigger cushion",
        url="",
        checked=CHECKED,
    ),
    # ---------------- Know your client (KYC) and anti money laundering ----------------
    "kyc_identity": Number(
        value="CMF L561-5, R561-5",
        kind="law",
        meaning="Before opening the relationship the bank identifies the client and checks a valid official "
                "document with a photo. An expired document is not accepted.",
        source="Code monétaire et financier L561-5, R561-5 and R561-5-1; ACPR guidelines on identification (2022)",
        url="https://cclrf.banque-france.fr/sites/default/files/media/2022/05/11/20220404_lignes_directrices_revisees_relatives_identification_verification_connaissance.pdf",
        checked=CHECKED,
    ),
    "kyc_relationship": Number(
        value="CMF L561-5-1",
        kind="law",
        meaning="The bank must know the purpose and nature of the relationship and keep the client file up to date.",
        source="Code monétaire et financier L561-5-1; ACPR guidelines (2022)",
        url="https://cclrf.banque-france.fr/sites/default/files/media/2022/05/11/20220404_lignes_directrices_revisees_relatives_identification_verification_connaissance.pdf",
        checked=CHECKED,
    ),
    "pep_rule": Number(
        value=12,
        kind="law",
        meaning="A politically exposed person (PEP) holds, or left less than 12 months ago, an important public "
                "function. Their spouse, children and parents, and close business associates, count too. The bank "
                "must apply stronger checks and find out the origin of the wealth and of the funds.",
        source="Code monétaire et financier L561-10 and R561-18; ACPR guidelines on PEPs (July 2024)",
        url="https://acpr.banque-france.fr/sites/default/files/medias/documents/20240705_personnes_politiquement_exposees_hr.pdf",
        checked=CHECKED,
    ),
    "crs_self_cert": Number(
        value=1_500,
        kind="law",
        meaning="The bank must collect each client's countries of tax residence and their tax number abroad "
                "(self-certification). A client who does not answer within 30 days can get a 1,500 € fine.",
        source="CGI art. 1649 AC and 1740 C (impots.gouv.fr)",
        url="https://www.impots.gouv.fr/particulier/questions/pourquoi-ma-banque-me-demande-de-lui-fournir-les-informations-concernant-ma",
        checked=CHECKED,
    ),
    "kyc_review_months": Number(
        value=24,
        kind="policy",
        meaning="We ask to update the investor questionnaire every 2 years at least (sooner if life changes).",
        source="Our choice. ESMA asks to keep the information up to date (guideline 6).",
        url="https://www.esma.europa.eu/node/101543",
        checked=CHECKED,
    ),
    "mifid_method": Number(
        value="ESMA guidelines 1 to 8",
        kind="law",
        meaning="The questionnaire follows the ESMA list: who the client is (education, job), knowledge and "
                "experience per product family, a short test so we do not rely only on what the client says, "
                "goals with their horizon, money needed soon, risk tolerance, loss the client can bear, and "
                "sustainability preferences (share in green and sustainable investments, impacts to avoid). "
                "Answers are checked for contradictions.",
        source="ESMA35-43-3172, guidelines 1 to 8 (paragraphs 22-27, 30, 36-37, 42-49, 80)",
        url="https://prod.finanssivalvonta.fi/globalassets/en/publications/supervision-releases/2023/esma35-43-3172_guidelines_on_certain_aspects_of_the_mifid_ii_suitability_requirements.pdf",
        checked=CHECKED,
    ),
    # ---------------- Fees ----------------
    "fee_av_uc": Number(
        value=0.0088,
        kind="fact",
        meaning="Average yearly management fee of assurance-vie contracts on units (UC), 2025",
        source="ACPR data in the CCSF savings products report (OPEF), 25 June 2026",
        url="https://www.moneyvox.fr/assurance-vie/actualites/109415/votre-contrat-est-il-plus-gourmand-en-frais-que-la-moyenne",
        checked=CHECKED,
    ),
    "fee_av_euro": Number(
        value=0.0067,
        kind="fact",
        meaning="Average yearly management fee of assurance-vie contracts on the fonds euros, 2025",
        source="ACPR data in the CCSF savings products report (OPEF), 25 June 2026",
        url="https://www.moneyvox.fr/assurance-vie/actualites/109415/votre-contrat-est-il-plus-gourmand-en-frais-que-la-moyenne",
        checked=CHECKED,
    ),
    "fee_fund_active": Number(
        value=0.013,
        kind="fact",
        meaning="Average yearly ongoing charges of French equity funds and diversified funds, 2025",
        source="AMF, 27 April 2026",
        url="https://www.amf-france.org/fr/actualites-publications/actualites/les-frais-des-placements-financiers-continuent-de-baisser-en-particulier-ceux-des-fonds",
        checked=CHECKED,
    ),
    "fee_etf": Number(
        value=0.002,
        kind="policy",
        meaning="Yearly fee used for an index fund (ETF) when its own fee is not known",
        source="Our choice: a typical world index ETF. Check the fund's key information document (DIC).",
        url="",
        checked=CHECKED,
    ),
    # ---------------- Investor profile (MiFID II) ----------------
    "mifid_suitability": Number(
        value="ESMA35-43-3172",
        kind="law",
        meaning="The bank must know the client (knowledge and experience, money situation including the loss "
                "the client can bear, goals including risk tolerance, sustainability wishes) before advising, "
                "and give a suitability report.",
        source="MiFID II Directive 2014/65/EU art. 25; ESMA guidelines on suitability, 23 Sept 2022",
        url="https://www.esma.europa.eu/node/101543",
        checked=CHECKED,
    ),
    "sri_scale": Number(
        value={"cash": 1, "fonds_euros": 1, "bond": 2, "fund": 4, "etf": 4, "equity": 6, "other": 4},
        kind="policy",
        meaning="Risk level 1 (low) to 7 (high), as on a key information document (SRI). Used only when the "
                "real document is not known: estimate by type.",
        source="Our choice, based on the PRIIPs SRI scale (AMF guide). Emerging market equity funds are often 6 or 7.",
        url="https://www.amf-france.org/sites/institutionnel/files/pdf/59166/fr/Document_d%27informations_cles__comprendre_l%27information_sur_le_risque_du_placement.pdf",
        checked=CHECKED,
    ),
    # ---------------- Retirement projection ----------------
    "inflation_target": Number(
        value=0.02,
        kind="fact",
        meaning="Inflation used in projections: the ECB target",
        source="European Central Bank, monetary policy strategy",
        url="https://www.ecb.europa.eu/mopo/strategy/html/index.en.html",
        checked=CHECKED,
    ),
    "projection_returns": Number(
        value={1: 0.015, 2: 0.025, 3: 0.035, 4: 0.045, 5: 0.055},
        kind="policy",
        meaning="Yearly return after fees used for each investor profile (1 prudent to 5 offensive). "
                "Not a promise: past results do not predict the future.",
        source="Our choice, prudent assumptions. Fonds euros 2025 average: 2.63% (ACPR).",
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

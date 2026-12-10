"""
TRANSLATIONS: every text the user sees, in English, French and German.

t("cash.title", "fr") -> "Trésorerie élevée"
Texts with {name} get values filled in: t("cash.reason", "de", cash="€45,050", share="12%")

To add a language: add a new code (for example "it") next to "en", "fr", "de" in every entry.
"""

LANGS = {"en": "English", "fr": "Français", "de": "Deutsch"}

TEXT = {
    # ------------------------------------------------------------------ rules: PER
    "per.title": {"en": "Retirement plan (PER) to lower income tax",
                  "fr": "Plan d'épargne retraite (PER) pour réduire l'impôt",
                  "de": "Altersvorsorgeplan (PER) zur Senkung der Einkommensteuer"},
    "per.reason": {"en": "Marginal rate {tmi} and {room} of unused PER room on the tax notice (max tax saving about {saving}).",
                   "fr": "Tranche marginale de {tmi} et {room} de plafond PER non utilisé sur l'avis d'impôt (économie d'impôt maximale d'environ {saving}).",
                   "de": "Grenzsteuersatz {tmi} und {room} ungenutzter PER-Spielraum laut Steuerbescheid (maximale Steuerersparnis etwa {saving})."},
    "per.talk": {"en": "Each €100 paid into a PER lowers income tax by about €{pct}. Unused room can be used for {years} years. Only people under {age} can deduct: {names}.",
                 "fr": "Chaque 100 € versés sur un PER réduisent l'impôt d'environ {pct} €. Le plafond non utilisé reste disponible {years} ans. Seules les personnes de moins de {age} ans peuvent déduire : {names}.",
                 "de": "Jede 100 € Einzahlung in einen PER senken die Einkommensteuer um etwa {pct} €. Ungenutzter Spielraum bleibt {years} Jahre verfügbar. Nur Personen unter {age} Jahren können abziehen: {names}."},
    "per.foreign": {"en": " Careful: part of the income is foreign (tax credit method), so the real saving is lower. Check with a tax specialist.",
                    "fr": " Attention : une partie des revenus est étrangère (méthode du crédit d'impôt), l'économie réelle est donc plus faible. À vérifier avec un fiscaliste.",
                    "de": " Achtung: Ein Teil des Einkommens stammt aus dem Ausland (Anrechnungsmethode), die tatsächliche Ersparnis ist daher geringer. Mit einem Steuerberater prüfen."},
    # ------------------------------------------------------------------ rules: wrappers
    "wrappers.title": {"en": "Investment income taxed at the flat tax (31.4%)",
                       "fr": "Revenus financiers soumis à la flat tax (31,4 %)",
                       "de": "Kapitalerträge mit Pauschalsteuer (31,4 %)"},
    "wrappers.reason": {"en": "{income} of dividends, interest and gains declared. At today's flat tax rate ({rate}), the same income would cost about {tax} of tax.",
                        "fr": "{income} de dividendes, intérêts et plus-values déclarés. Au taux actuel de la flat tax ({rate}), ces revenus coûteraient environ {tax} d'impôt.",
                        "de": "{income} an Dividenden, Zinsen und Gewinnen erklärt. Zum heutigen Pauschalsatz ({rate}) würden diese Erträge etwa {tax} Steuer kosten."},
    "wrappers.talk": {"en": "In a PEA (after {years} years) only social charges apply. In assurance-vie, social charges stay at {av_rate} and are paid only when money is taken out. Ask which account produces this income.",
                      "fr": "Dans un PEA (après {years} ans), seuls les prélèvements sociaux s'appliquent. En assurance-vie, les prélèvements sociaux restent à {av_rate} et ne sont payés qu'au rachat. Demander quel compte génère ces revenus.",
                      "de": "In einem PEA (nach {years} Jahren) fallen nur Sozialabgaben an. In der Assurance-vie bleiben die Sozialabgaben bei {av_rate} und werden erst bei Entnahme fällig. Fragen, welches Konto diese Erträge erzeugt."},
    # ------------------------------------------------------------------ rules: high income
    "high_income.title": {"en": "High income surcharge (CEHR / CDHR)",
                          "fr": "Contribution sur les hauts revenus (CEHR / CDHR)",
                          "de": "Zuschlag auf hohe Einkommen (CEHR / CDHR)"},
    "high_income.reason": {"en": "Revenu fiscal de référence {rfr} is above {limit}.",
                           "fr": "Le revenu fiscal de référence ({rfr}) dépasse {limit}.",
                           "de": "Das Referenzeinkommen (revenu fiscal de référence) von {rfr} liegt über {limit}."},
    "high_income.talk": {"en": "An extra 3-4% tax applies above this level, and a 20% minimum tax rate (CDHR) for 2025 and 2026 income. One-off income (like selling shares or a company) can push a client over.",
                         "fr": "Une contribution de 3 à 4 % s'applique au-delà de ce seuil, ainsi qu'un taux minimum d'imposition de 20 % (CDHR) sur les revenus 2025 et 2026. Un revenu exceptionnel (vente d'actions ou d'entreprise) peut faire franchir le seuil.",
                         "de": "Oberhalb dieser Grenze fällt ein Zuschlag von 3-4 % an, dazu ein Mindeststeuersatz von 20 % (CDHR) auf Einkommen 2025 und 2026. Einmalige Einkünfte (z. B. Verkauf von Aktien oder einer Firma) können die Grenze überschreiten."},
    # ------------------------------------------------------------------ rules: concentration
    "concentration.title": {"en": "Too much in one company", "fr": "Trop concentré sur une seule société",
                            "de": "Zu viel in einem einzigen Unternehmen"},
    "concentration.reason": {"en": "Single stock above {limit} of all assets: {items}.",
                             "fr": "Action unique au-dessus de {limit} du patrimoine : {items}.",
                             "de": "Einzelaktie über {limit} des Vermögens: {items}."},
    "concentration.talk": {"en": "If this company falls, the whole plan suffers. Discuss reducing step by step, and the tax cost of selling.",
                           "fr": "Si cette société chute, tout le patrimoine en souffre. Discuter d'une réduction progressive et du coût fiscal de la vente.",
                           "de": "Fällt dieses Unternehmen, leidet das ganze Vermögen. Einen schrittweisen Abbau und die Steuerkosten eines Verkaufs besprechen."},
    # ------------------------------------------------------------------ rules: cash
    "cash.title": {"en": "High cash balance", "fr": "Trésorerie élevée", "de": "Hoher Bargeldanteil"},
    "cash.reason": {"en": "Cash and savings accounts: {cash}, which is {share} of all assets.",
                    "fr": "Comptes courants et livrets : {cash}, soit {share} du patrimoine.",
                    "de": "Giro- und Sparkonten: {cash}, das sind {share} des Vermögens."},
    "cash.talk": {"en": "Ask what this cash is for (emergency fund, a house, fear of markets?). Money that waits too long loses value to inflation.",
                  "fr": "Demander à quoi sert cette trésorerie (épargne de précaution, achat immobilier, peur des marchés ?). L'argent qui dort perd de la valeur avec l'inflation.",
                  "de": "Fragen, wofür dieses Geld gedacht ist (Notreserve, Immobilienkauf, Angst vor den Märkten?). Geld, das zu lange liegt, verliert durch Inflation an Wert."},
    # ------------------------------------------------------------------ rules: assurance-vie 70
    "av70.title_over": {"en": "Assurance-vie: client is over 70", "fr": "Assurance-vie : client de plus de 70 ans",
                        "de": "Assurance-vie: Kunde über 70"},
    "av70.reason_over": {"en": "{names}: new money paid in from now on gets the smaller allowance.",
                         "fr": "{names} : les nouveaux versements bénéficient désormais de l'abattement réduit.",
                         "de": "{names}: Neue Einzahlungen erhalten ab jetzt nur den kleineren Freibetrag."},
    "av70.talk_over": {"en": "Before 70: {before} tax-free per beneficiary. After 70: only {after} in total, but gains stay tax-free. Review beneficiaries and estate plan.",
                       "fr": "Avant 70 ans : {before} exonérés par bénéficiaire. Après 70 ans : seulement {after} au total, mais les gains restent exonérés. Revoir la clause bénéficiaire et la transmission.",
                       "de": "Vor 70: {before} steuerfrei pro Begünstigtem. Nach 70: nur {after} insgesamt, Gewinne bleiben aber steuerfrei. Begünstigte und Nachlassplanung prüfen."},
    "av70.title_closing": {"en": "Assurance-vie: the 'before 70' window is closing",
                           "fr": "Assurance-vie : la fenêtre « avant 70 ans » se referme",
                           "de": "Assurance-vie: Das Fenster „vor 70“ schließt sich"},
    "av70.years_left": {"en": "{age}, {left} years left", "fr": "{age} ans, encore {left} ans", "de": "{age}, noch {left} Jahre"},
    "av70.talk_closing": {"en": "Money paid in before 70 passes up to {before} per beneficiary tax-free. After 70 it is only {after} in total. Consider funding assurance-vie now.",
                          "fr": "Les versements avant 70 ans se transmettent jusqu'à {before} par bénéficiaire sans impôt. Après 70 ans, seulement {after} au total. Envisager d'alimenter l'assurance-vie maintenant.",
                          "de": "Einzahlungen vor 70 gehen bis {before} pro Begünstigtem steuerfrei über. Nach 70 sind es nur {after} insgesamt. Jetzt Einzahlungen in die Assurance-vie erwägen."},
    # ------------------------------------------------------------------ rules: PEA
    "pea.title": {"en": "No PEA yet: open one early", "fr": "Pas encore de PEA : l'ouvrir tôt",
                  "de": "Noch kein PEA: früh eröffnen"},
    "pea.reason": {"en": "{invested} of shares and funds in a normal account (compte-titres), and no PEA.",
                   "fr": "{invested} d'actions et de fonds sur un compte-titres ordinaire, et pas de PEA.",
                   "de": "{invested} in Aktien und Fonds auf einem normalen Depot (compte-titres), kein PEA."},
    "pea.talk": {"en": "The {years}-year clock starts on the day the PEA is opened, even with a small amount. Limit {ceiling} per person. Only EU shares and eligible funds fit in it.",
                 "fr": "Le délai de {years} ans démarre à l'ouverture du PEA, même avec un petit montant. Plafond de {ceiling} par personne. Seules les actions européennes et les fonds éligibles y entrent.",
                 "de": "Die {years}-Jahres-Frist beginnt mit der Eröffnung des PEA, auch mit kleinem Betrag. Obergrenze {ceiling} pro Person. Nur EU-Aktien und zulässige Fonds sind erlaubt."},
    # ------------------------------------------------------------------ rules: international
    "intl.title": {"en": "International client", "fr": "Client international", "de": "Internationaler Kunde"},
    "intl.reason": {"en": "Links to other countries: {names}.", "fr": "Liens avec d'autres pays : {names}.",
                    "de": "Verbindungen zu anderen Ländern: {names}."},
    "intl.citizen": {"en": "citizen", "fr": "nationalité", "de": "Staatsangehörigkeit"},
    "intl.works": {"en": "works there", "fr": "y travaille", "de": "arbeitet dort"},
    "intl.lives": {"en": "lives there", "fr": "y réside", "de": "wohnt dort"},
    "intl.income": {"en": "foreign income on tax notice", "fr": "revenus étrangers sur l'avis d'impôt",
                    "de": "Auslandseinkünfte im Steuerbescheid"},
    "intl.ask": {"en": "Ask", "fr": "À demander", "de": "Fragen"},
    "intl.unknown": {"en": "not researched yet in our country table. Check the rules for this country manually.",
                     "fr": "pas encore étudié dans notre table pays. Vérifier les règles de ce pays manuellement.",
                     "de": "noch nicht in unserer Ländertabelle erfasst. Regeln für dieses Land manuell prüfen."},
    # ------------------------------------------------------------------ checks
    "chk.imposable": {"en": "Taxable income = gross income - deductible charges",
                      "fr": "Revenu imposable = revenu brut global - charges déductibles",
                      "de": "Zu versteuerndes Einkommen = Bruttoeinkommen - abziehbare Ausgaben"},
    "chk.rfr": {"en": "Reference income (RFR) >= taxable income", "fr": "Revenu fiscal de référence >= revenu imposable",
                "de": "Referenzeinkommen (RFR) >= zu versteuerndes Einkommen"},
    "chk.parts": {"en": "A couple has at least 2 tax parts", "fr": "Un couple a au moins 2 parts",
                  "de": "Ein Paar hat mindestens 2 Steueranteile"},
    "chk.account": {"en": "{account}: positions + cash = account total", "fr": "{account} : positions + liquidités = total du compte",
                    "de": "{account}: Positionen + Bargeld = Kontostand"},
    "chk.total": {"en": "All accounts add up to the grand total", "fr": "La somme des comptes = total du patrimoine",
                  "de": "Summe aller Konten = Gesamtvermögen"},
    "chk.expected": {"en": "Expected {a}, document shows {b}", "fr": "Attendu {a}, le document indique {b}",
                     "de": "Erwartet {a}, Dokument zeigt {b}"},
    "chk.compare": {"en": "{la} {a}, {lb} {b}", "fr": "{la} {a}, {lb} {b}", "de": "{la} {a}, {lb} {b}"},
}

COUNTRY_NAMES = {
    "FR": {"en": "France", "fr": "France", "de": "Frankreich"},
    "LU": {"en": "Luxembourg", "fr": "Luxembourg", "de": "Luxemburg"},
    "US": {"en": "United States", "fr": "États-Unis", "de": "USA"},
    "CH": {"en": "Switzerland", "fr": "Suisse", "de": "Schweiz"},
    "BE": {"en": "Belgium", "fr": "Belgique", "de": "Belgien"},
    "DE": {"en": "Germany", "fr": "Allemagne", "de": "Deutschland"},
    "IT": {"en": "Italy", "fr": "Italie", "de": "Italien"},
    "ES": {"en": "Spain", "fr": "Espagne", "de": "Spanien"},
    "NL": {"en": "Netherlands", "fr": "Pays-Bas", "de": "Niederlande"},
    "LI": {"en": "Liechtenstein", "fr": "Liechtenstein", "de": "Liechtenstein"},
    "CA": {"en": "Canada", "fr": "Canada", "de": "Kanada"},
}


def t(key: str, lang: str = "en", **kw) -> str:
    entry = TEXT[key]
    text = entry.get(lang) or entry["en"]
    return text.format(**kw) if kw else text


def country(code: str, lang: str = "en") -> str:
    return COUNTRY_NAMES.get(code, {}).get(lang, code or "-")


def money(x: float, lang: str = "en") -> str:
    """€45,050 in English, 45 050 € in French, 45.050 € in German."""
    if x is None:
        return "-"
    s = f"{x:,.0f}"
    if lang == "fr":
        return s.replace(",", " ") + " €"
    if lang == "de":
        return s.replace(",", ".") + " €"
    return "€" + s


def pct(x: float, lang: str = "en", digits: int = 0) -> str:
    s = f"{x * 100:.{digits}f}"
    if lang in ("fr", "de"):
        return s.replace(".", ",") + " %"
    return s + "%"

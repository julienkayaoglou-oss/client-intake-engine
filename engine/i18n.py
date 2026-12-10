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
    "per.reason": {"en": "Tax rate on the last euro: {tmi}. Unused PER room: {room}. Possible tax saving: up to about {saving}.",
                   "fr": "Tranche d'impôt : {tmi}. Plafond PER non utilisé : {room}. Économie d'impôt possible : jusqu'à environ {saving}.",
                   "de": "Steuersatz auf den letzten Euro: {tmi}. Ungenutzter PER-Spielraum: {room}. Mögliche Steuerersparnis: bis etwa {saving}."},
    "per.talk": {"en": "Each €100 paid into a PER lowers income tax by about €{pct}. Unused room can be used for {years} years. Only people under {age} can deduct: {names}.",
                 "fr": "Chaque 100 € versés sur un PER réduisent l'impôt d'environ {pct} €. Le plafond non utilisé reste disponible {years} ans. Seules les personnes de moins de {age} ans peuvent déduire : {names}.",
                 "de": "Jede 100 € Einzahlung in einen PER senken die Einkommensteuer um etwa {pct} €. Ungenutzter Spielraum bleibt {years} Jahre verfügbar. Nur Personen unter {age} Jahren können abziehen: {names}."},
    "per.foreign": {"en": " Careful: part of the income comes from abroad, so the real saving is smaller. Check with a tax expert.",
                    "fr": " Attention : une partie des revenus vient de l'étranger, l'économie réelle est donc plus petite. À vérifier avec un fiscaliste.",
                    "de": " Achtung: Ein Teil des Einkommens kommt aus dem Ausland, die echte Ersparnis ist daher kleiner. Mit einem Steuerberater prüfen."},
    # ------------------------------------------------------------------ rules: wrappers
    "wrappers.title": {"en": "Investment income taxed at the flat tax (31.4%)",
                       "fr": "Revenus financiers soumis à la flat tax (31,4 %)",
                       "de": "Kapitalerträge mit Pauschalsteuer (31,4 %)"},
    "wrappers.reason": {"en": "{income} of dividends, interest and gains declared. At today's flat tax rate ({rate}), the same income would cost about {tax} of tax.",
                        "fr": "{income} de dividendes, intérêts et plus-values déclarés. Au taux actuel de la flat tax ({rate}), ces revenus coûteraient environ {tax} d'impôt.",
                        "de": "{income} an Dividenden, Zinsen und Gewinnen erklärt. Zum heutigen Pauschalsatz ({rate}) würden diese Erträge etwa {tax} Steuer kosten."},
    "wrappers.talk": {"en": "In a PEA, after {years} years, there is no income tax on gains, only social charges. In assurance-vie, tax is paid only when money is taken out. Ask which account produces this income.",
                      "fr": "Dans un PEA, après {years} ans, pas d'impôt sur le revenu sur les gains, seulement les prélèvements sociaux. En assurance-vie, l'impôt n'est payé qu'au retrait. Demander quel compte produit ces revenus.",
                      "de": "In einem PEA fällt nach {years} Jahren keine Einkommensteuer auf Gewinne an, nur Sozialabgaben. In der Assurance-vie wird erst bei Entnahme Steuer fällig. Fragen, welches Konto diese Erträge bringt."},
    # ------------------------------------------------------------------ rules: high income
    "high_income.title": {"en": "Extra tax on high incomes",
                          "fr": "Impôt en plus sur les hauts revenus",
                          "de": "Zusatzsteuer auf hohe Einkommen"},
    "high_income.reason": {"en": "Revenu fiscal de référence {rfr} is above {limit}.",
                           "fr": "Le revenu fiscal de référence ({rfr}) dépasse {limit}.",
                           "de": "Das Referenzeinkommen (revenu fiscal de référence) von {rfr} liegt über {limit}."},
    "high_income.talk": {"en": "Above this level, there is an extra tax of 3 to 4% (CEHR). The client also pays at least 20% tax in total (CDHR, for 2025 and 2026 income). A big one-time income, like selling a company, can push a client above the line.",
                         "fr": "Au-dessus de ce seuil, il y a un impôt en plus de 3 à 4 % (CEHR). Le client paie aussi au moins 20 % d'impôt au total (CDHR, revenus 2025 et 2026). Un gros revenu ponctuel, comme la vente d'une entreprise, peut faire passer le seuil.",
                         "de": "Über dieser Grenze gibt es eine Zusatzsteuer von 3 bis 4 % (CEHR). Der Kunde zahlt außerdem insgesamt mindestens 20 % Steuer (CDHR, Einkommen 2025 und 2026). Ein großes einmaliges Einkommen, etwa ein Firmenverkauf, kann die Grenze überschreiten."},
    # ------------------------------------------------------------------ rules: concentration
    "concentration.title": {"en": "Too much in one company", "fr": "Trop concentré sur une seule société",
                            "de": "Zu viel in einem einzigen Unternehmen"},
    "concentration.reason": {"en": "One share is more than {limit} of all assets: {items}.",
                             "fr": "Une action pèse plus de {limit} du patrimoine : {items}.",
                             "de": "Eine Aktie macht mehr als {limit} des Vermögens aus: {items}."},
    "concentration.talk": {"en": "If this company falls, the whole plan suffers. Discuss reducing step by step, and the tax cost of selling.",
                           "fr": "Si cette société chute, tout le patrimoine en souffre. Discuter d'une réduction progressive et du coût fiscal de la vente.",
                           "de": "Fällt dieses Unternehmen, leidet das ganze Vermögen. Einen schrittweisen Abbau und die Steuerkosten eines Verkaufs besprechen."},
    # ------------------------------------------------------------------ rules: new (balance sheet, profile, family)
    "ifi.title": {"en": "Real estate wealth tax (IFI) is due", "fr": "Impôt sur la fortune immobilière (IFI) dû",
                  "de": "Immobilienvermögensteuer (IFI) fällig"},
    "ifi.title_near": {"en": "Close to the real estate wealth tax (IFI)", "fr": "Proche du seuil de l'IFI",
                       "de": "Nahe an der Immobilienvermögensteuer (IFI)"},
    "ifi.reason": {"en": "Net real estate after the 30% main home allowance and loans: {net}. Threshold: {limit}. Estimated IFI: {tax} per year.",
                   "fr": "Immobilier net, après l'abattement de 30 % sur la résidence principale et les crédits : {net}. Seuil : {limit}. IFI estimé : {tax} par an.",
                   "de": "Nettoimmobilien nach 30 % Abschlag auf den Hauptwohnsitz und Krediten: {net}. Schwelle: {limit}. Geschätzte IFI: {tax} pro Jahr."},
    "ifi.reason_near": {"en": "Net real estate: {net}, only {gap} below the {limit} threshold.",
                        "fr": "Immobilier net : {net}, seulement {gap} sous le seuil de {limit}.",
                        "de": "Nettoimmobilien: {net}, nur {gap} unter der Schwelle von {limit}."},
    "ifi.talk": {"en": "The value is the one on 1 January, declared with the income tax return. Topics: value of each property, loans still owed, gifts of bare ownership to the children, real estate held through funds.",
                 "fr": "La valeur retenue est celle du 1er janvier, déclarée avec l'impôt sur le revenu. À aborder : la valeur de chaque bien, les crédits restants, la donation de la nue-propriété aux enfants, l'immobilier détenu via des fonds.",
                 "de": "Maßgeblich ist der Wert am 1. Januar, erklärt mit der Einkommensteuer. Themen: Wert jeder Immobilie, offene Kredite, Schenkung des nackten Eigentums an die Kinder, Immobilien über Fonds."},
    "debt.title": {"en": "Loan payments above 35% of income", "fr": "Crédits au-dessus de 35 % des revenus",
                   "de": "Kreditraten über 35 % des Einkommens"},
    "debt.reason": {"en": "Loan payments {loans} per month for {income} of net income: {ratio}.",
                    "fr": "Mensualités de {loans} pour {income} de revenus nets par mois : {ratio}.",
                    "de": "Kreditraten von {loans} bei {income} Nettoeinkommen pro Monat: {ratio}."},
    "debt.talk": {"en": "A new loan will be hard to get. Ask about ending dates, early repayment, or using savings to lower a loan.",
                  "fr": "Un nouveau crédit sera difficile à obtenir. Demander les dates de fin, un remboursement anticipé, ou utiliser l'épargne pour réduire un prêt.",
                  "de": "Ein neuer Kredit wird schwer. Nach Laufzeiten, Sondertilgung oder Einsatz von Ersparnissen fragen."},
    "emerg.title": {"en": "Small safety cushion", "fr": "Épargne de précaution faible", "de": "Kleiner Notgroschen"},
    "emerg.reason": {"en": "Cash covers {months} months of spending and loans. Target: {target} months.",
                     "fr": "Les liquidités couvrent {months} mois de dépenses et de crédits. Objectif : {target} mois.",
                     "de": "Die Liquidität deckt {months} Monate Ausgaben und Kredite. Ziel: {target} Monate."},
    "emerg.talk": {"en": "Before investing more, build a cushion on a Livret A or LDDS: money available at once, no risk.",
                   "fr": "Avant d'investir plus, constituer un matelas sur Livret A ou LDDS : argent disponible tout de suite, sans risque.",
                   "de": "Vor weiteren Anlagen einen Puffer auf Livret A oder LDDS aufbauen: sofort verfügbar, ohne Risiko."},
    "suit.title": {"en": "Investments riskier than the investor profile", "fr": "Placements plus risqués que le profil investisseur",
                   "de": "Anlagen riskanter als das Anlegerprofil"},
    "suit.reason": {"en": "Profile: {profile} (risk up to {max} on 7). Average risk of the investments: {avg}. Above the profile: {above} of the assets.",
                    "fr": "Profil : {profile} (risque jusqu'à {max} sur 7). Risque moyen des placements : {avg}. Au-dessus du profil : {above} du patrimoine financier.",
                    "de": "Profil: {profile} (Risiko bis {max} von 7). Durchschnittliches Risiko der Anlagen: {avg}. Über dem Profil: {above} des Finanzvermögens."},
    "suit.talk": {"en": "The law (MiFID II) asks that advice fits the profile. Either reduce the riskiest lines, or check with the client whether the profile is still right, and write it down.",
                  "fr": "La loi (MiFID II) demande que le conseil corresponde au profil. Soit réduire les lignes les plus risquées, soit revoir le profil avec le client, et l'écrire.",
                  "de": "Das Gesetz (MiFID II) verlangt, dass die Beratung zum Profil passt. Entweder die riskantesten Positionen reduzieren oder das Profil mit dem Kunden prüfen und dokumentieren."},
    "suit.missing_title": {"en": "Investor profile not done", "fr": "Profil investisseur à faire", "de": "Anlegerprofil fehlt"},
    "suit.missing": {"en": "No answers to the investor questionnaire yet.", "fr": "Pas encore de réponses au questionnaire investisseur.",
                     "de": "Noch keine Antworten im Anlegerfragebogen."},
    "suit.missing_talk": {"en": "Required before any advice (MiFID II). Takes 5 minutes: tab Investor profile.",
                          "fr": "Obligatoire avant tout conseil (MiFID II). 5 minutes : onglet Profil investisseur.",
                          "de": "Vor jeder Beratung Pflicht (MiFID II). 5 Minuten: Reiter Anlegerprofil."},
    "kyc.title": {"en": "Client file not complete", "fr": "Dossier client incomplet", "de": "Kundenakte unvollständig"},
    "kyc.reason": {"en": "{n} items missing. File complete at {score}.", "fr": "{n} éléments manquants. Dossier complet à {score}.",
                   "de": "{n} Angaben fehlen. Akte zu {score} vollständig."},
    "kyc.talk": {"en": "No advice before the file is complete (anti money laundering and MiFID II). See tab Know the client.",
                 "fr": "Pas de conseil avant un dossier complet (lutte contre le blanchiment et MiFID II). Voir l'onglet Connaissance client.",
                 "de": "Keine Beratung vor vollständiger Akte (Geldwäsche und MiFID II). Siehe Reiter Kundenkenntnis."},
    "kyc.expired_title": {"en": "Identity document expired", "fr": "Pièce d'identité expirée", "de": "Ausweis abgelaufen"},
    "kyc.expired": {"en": "Expired document for: {names}. An expired document is not accepted.",
                    "fr": "Pièce expirée pour : {names}. Une pièce expirée n'est pas acceptée.",
                    "de": "Abgelaufener Ausweis für: {names}. Ein abgelaufener Ausweis wird nicht akzeptiert."},
    "pep.title": {"en": "Politically exposed person: stronger checks", "fr": "Personne politiquement exposée : vigilance renforcée",
                  "de": "Politisch exponierte Person: verstärkte Prüfung"},
    "pep.reason": {"en": "{names}: politically exposed, or family or close associate of such a person.",
                   "fr": "{names} : personne politiquement exposée, ou famille ou proche d'une telle personne.",
                   "de": "{names}: politisch exponiert, oder Familie oder enge Person einer solchen Person."},
    "pep.talk": {"en": "The law asks to find out the origin of the wealth and of the funds, with documents, and to check the account more often. Tell the compliance team. It is not a suspicion.",
                 "fr": "La loi demande d'établir l'origine du patrimoine et des fonds, avec des justificatifs, et de suivre le compte de plus près. Prévenir la conformité. Ce n'est pas un soupçon.",
                 "de": "Das Gesetz verlangt, die Herkunft des Vermögens und der Gelder mit Belegen festzustellen und das Konto enger zu prüfen. Compliance informieren. Es ist kein Verdacht."},
    "partner.title": {"en": "Partner not protected if one dies", "fr": "Partenaire non protégé en cas de décès",
                      "de": "Partner im Todesfall nicht geschützt"},
    "partner.reason_pacs": {"en": "PACS without a will: the partner inherits nothing.", "fr": "PACS sans testament : le partenaire n'hérite de rien.",
                            "de": "PACS ohne Testament: der Partner erbt nichts."},
    "partner.reason_free": {"en": "Not married, no will: the partner inherits nothing, and would pay 60% tax on a gift by will.",
                            "fr": "Pas marié, pas de testament : le partenaire n'hérite de rien, et paierait 60 % sur un legs.",
                            "de": "Nicht verheiratet, kein Testament: der Partner erbt nichts und zahlte 60 % auf ein Vermächtnis."},
    "partner.talk": {"en": "Talk about a will with a notary, the assurance-vie beneficiary clause, and marriage or PACS.",
                     "fr": "Parler d'un testament chez le notaire, de la clause bénéficiaire de l'assurance-vie, et du mariage ou du PACS.",
                     "de": "Über ein Testament beim Notar, die Begünstigtenklausel der Assurance-vie und Heirat oder PACS sprechen."},
    # ------------------------------------------------------------------ rules: cash
    "cash.title": {"en": "High cash balance", "fr": "Trésorerie élevée", "de": "Hoher Bargeldanteil"},
    "cash.reason": {"en": "Cash and savings accounts: {cash}, which is {share} of all assets.",
                    "fr": "Comptes courants et livrets : {cash}, soit {share} du patrimoine.",
                    "de": "Giro- und Sparkonten: {cash}, das sind {share} des Vermögens."},
    "cash.talk": {"en": "Ask what this cash is for: a safety cushion, buying a house, or fear of the markets? Money that sleeps loses value with inflation.",
                  "fr": "Demander à quoi sert cet argent : une réserve de sécurité, un achat immobilier, ou la peur des marchés ? L'argent qui dort perd de la valeur avec l'inflation.",
                  "de": "Fragen, wofür dieses Geld gedacht ist: Notreserve, Immobilienkauf oder Angst vor den Märkten? Geld, das nur liegt, verliert durch Inflation an Wert."},
    # ------------------------------------------------------------------ rules: assurance-vie 70
    "av70.title_over": {"en": "Assurance-vie: client is over 70", "fr": "Assurance-vie : client de plus de 70 ans",
                        "de": "Assurance-vie: Kunde über 70"},
    "av70.reason_over": {"en": "{names}: new money paid in now gets a much smaller tax-free amount at death.",
                         "fr": "{names} : les nouveaux versements ont maintenant un abattement bien plus petit au décès.",
                         "de": "{names}: Neue Einzahlungen haben jetzt einen viel kleineren Freibetrag im Todesfall."},
    "av70.talk_over": {"en": "Before 70: {before} tax-free per beneficiary. After 70: only {after} in total, but gains stay tax-free. Review beneficiaries and estate plan.",
                       "fr": "Avant 70 ans : {before} exonérés par bénéficiaire. Après 70 ans : seulement {after} au total, mais les gains restent exonérés. Revoir qui reçoit l'argent (clause bénéficiaire).",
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
    "pea.reason": {"en": "{invested} of shares and funds in a normal account, and no PEA.",
                   "fr": "{invested} d'actions et de fonds sur un compte-titres, et pas de PEA.",
                   "de": "{invested} in Aktien und Fonds auf einem normalen Depot, und kein PEA."},
    "pea.talk": {"en": "The {years}-year clock starts the day the PEA is opened, even with a small amount. Maximum {ceiling} per person. Only European shares and some funds can go in it.",
                 "fr": "Le compteur de {years} ans démarre le jour de l'ouverture, même avec un petit montant. Maximum {ceiling} par personne. Seules les actions européennes et certains fonds peuvent y entrer.",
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
    "intl.unknown": {"en": "not studied yet. Check the rules of this country by hand.",
                     "fr": "pas encore étudié. Vérifier les règles de ce pays à la main.",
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

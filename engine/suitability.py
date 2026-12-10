"""
INVESTOR PROFILE (MiFID II): know the client before advising.

The questionnaire follows the ESMA guidelines on suitability (ESMA35-43-3172, 2022), block by block:
  A. Who the client is: education, job in finance                  (guideline 2, para 24)
  B. Knowledge and experience PER PRODUCT FAMILY: knows it, has
     invested, for how long, how many operations per year            (guideline 3, para 36; guideline 4, para 46)
  C. A short test of 6 true or false questions, so we do not rely
     only on what the client says about themselves                   (guideline 4, paras 44-47)
  D. Goals, each with its own horizon, and money needed soon         (guideline 3, paras 37 and 42)
  E. Risk: horizon, reaction to a fall, a choice between 4
     portfolios, loss the client can bear, main goal                 (guideline 4, para 48; guideline 8, para 80)
  F. Sustainability preferences: minimum share in green
     (Taxonomy) and sustainable (SFDR) investments, impacts to avoid  (guideline 2, paras 26-27)
  G. Contradictions between answers are listed, to clear up with
     the client before advising                                      (guideline 4, paras 45, 49, 51)

How the profile is found (our method, prudent):
  1. Risk tolerance (reaction + choice of portfolio + main goal) gives a first level, 1 (prudent) to 5 (offensive).
  2. Limits can only LOWER it: horizon, loss the client can bear, knowledge and experience (checked by the test),
     money needed soon, and the safety cushion (from the balance sheet). The most prudent answer wins.
  3. Each profile has a highest risk level allowed on the 1-7 scale (SRI) of the key information document.

Then the adequacy check compares each investment's risk level with the profile.
"""
from .schema import ClientFile, RiskAnswers
from .sources import N


def _t(en, fr, de):
    return {"en": en, "fr": fr, "de": de}


# Single choice questions. Each answer = index (0 = most prudent).
QUESTIONS = {
    "education": {"block": "A", "q": _t("Education", "Niveau d'études", "Ausbildung"),
                  "a": {"en": ["Secondary school", "Higher education", "Higher education in finance or economics"],
                        "fr": ["Lycée ou moins", "Études supérieures", "Études supérieures en finance ou en économie"],
                        "de": ["Schule", "Hochschule", "Hochschule in Finanzen oder Wirtschaft"]}},
    "income_stability": {"block": "G", "q": _t("In the next 5 years, the client's income will probably...",
                                              "Dans les 5 prochaines années, les revenus du client vont probablement...",
                                              "In den nächsten 5 Jahren wird das Einkommen des Kunden wahrscheinlich..."),
                         "a": {"en": ["Fall a lot", "Fall a little", "Stay stable", "Rise"],
                               "fr": ["Baisser fortement", "Baisser un peu", "Rester stables", "Augmenter"],
                               "de": ["Stark sinken", "Etwas sinken", "Stabil bleiben", "Steigen"]}},
    "big_expense": {"block": "G", "q": _t("A big expense planned within 5 years?", "Une grosse dépense prévue d'ici 5 ans ?",
                                         "Eine große Ausgabe in den nächsten 5 Jahren?"),
                    "a": {"en": ["None", "Buying a home", "Children's studies", "Other"],
                          "fr": ["Aucune", "Achat d'un logement", "Études des enfants", "Autre"],
                          "de": ["Keine", "Wohnungskauf", "Studium der Kinder", "Andere"]}},
    "wealth_share": {"block": "G", "q": _t("This money is what share of all the client's wealth?",
                                          "Cet argent représente quelle part de tout le patrimoine du client ?",
                                          "Welchen Anteil am Gesamtvermögen hat dieses Geld?"),
                     "a": {"en": ["More than half", "25 to 50%", "10 to 25%", "Less than 10%"],
                           "fr": ["Plus de la moitié", "25 à 50 %", "10 à 25 %", "Moins de 10 %"],
                           "de": ["Mehr als die Hälfte", "25 bis 50 %", "10 bis 25 %", "Unter 10 %"]}},
    "liquidity": {"block": "D", "q": _t("Part of the money that may be needed within 2 years",
                                       "Part de l'argent dont le client peut avoir besoin d'ici 2 ans",
                                       "Anteil des Geldes, der in 2 Jahren gebraucht werden kann"),
                  "a": {"en": ["None", "Less than 10%", "10 to 30%", "More than 30%"],
                        "fr": ["Aucune", "Moins de 10 %", "10 à 30 %", "Plus de 30 %"],
                        "de": ["Keiner", "Unter 10 %", "10 bis 30 %", "Über 30 %"]}},
    "horizon": {"block": "E", "q": _t("When could the client need this money?",
                                     "Dans combien de temps le client peut-il avoir besoin de cet argent ?",
                                     "Wann könnte der Kunde dieses Geld brauchen?"),
                "a": {"en": ["Within 2 years", "2 to 5 years", "5 to 8 years", "More than 8 years"],
                      "fr": ["Moins de 2 ans", "2 à 5 ans", "5 à 8 ans", "Plus de 8 ans"],
                      "de": ["In weniger als 2 Jahren", "2 bis 5 Jahre", "5 bis 8 Jahre", "Mehr als 8 Jahre"]}},
    "reaction": {"block": "E", "q": _t("The investments lose 20% in 3 months. What does the client do?",
                                      "Les placements perdent 20 % en 3 mois. Que fait le client ?",
                                      "Die Anlagen verlieren 20 % in 3 Monaten. Was macht der Kunde?"),
                 "a": {"en": ["Sells everything", "Sells a part", "Waits", "Buys more"],
                       "fr": ["Il vend tout", "Il vend une partie", "Il attend", "Il achète plus"],
                       "de": ["Verkauft alles", "Verkauft einen Teil", "Wartet ab", "Kauft nach"]}},
    "choice": {"block": "E", "q": _t("Which portfolio would the client choose for one year?",
                                    "Quel portefeuille le client choisirait-il pour un an ?",
                                    "Welches Portfolio würde der Kunde für ein Jahr wählen?"),
               "a": {"en": ["A: from -2% to +4%", "B: from -8% to +12%", "C: from -18% to +25%", "D: from -30% to +40%"],
                     "fr": ["A : de -2 % à +4 %", "B : de -8 % à +12 %", "C : de -18 % à +25 %", "D : de -30 % à +40 %"],
                     "de": ["A: von -2 % bis +4 %", "B: von -8 % bis +12 %", "C: von -18 % bis +25 %", "D: von -30 % bis +40 %"]}},
    "loss": {"block": "E", "q": _t("What loss in one year can the client bear without changing their life?",
                                  "Quelle perte sur un an le client peut-il supporter sans changer sa vie ?",
                                  "Welchen Verlust in einem Jahr kann der Kunde tragen, ohne sein Leben zu ändern?"),
             "a": {"en": ["None", "Up to 10%", "Up to 20%", "More than 20%"],
                   "fr": ["Aucune", "Jusqu'à 10 %", "Jusqu'à 20 %", "Plus de 20 %"],
                   "de": ["Keinen", "Bis 10 %", "Bis 20 %", "Mehr als 20 %"]}},
    "objective": {"block": "E", "q": _t("Main goal of the client?", "Objectif principal du client ?", "Hauptziel des Kunden?"),
                  "a": {"en": ["Protect the capital", "Regular income", "Moderate growth", "Strong growth"],
                        "fr": ["Protéger le capital", "Des revenus réguliers", "Une croissance modérée", "Une forte croissance"],
                        "de": ["Kapital schützen", "Regelmäßige Erträge", "Moderates Wachstum", "Starkes Wachstum"]}},
    "esg": {"block": "F", "q": _t("Does the client want sustainable investments?",
                                 "Le client souhaite-t-il des placements durables ?",
                                 "Wünscht der Kunde nachhaltige Anlagen?"),
            "a": {"en": ["No preference", "Yes, for a part", "Yes, as much as possible"],
                  "fr": ["Pas de préférence", "Oui, pour une partie", "Oui, le plus possible"],
                  "de": ["Keine Präferenz", "Ja, für einen Teil", "Ja, so viel wie möglich"]}},
    "esg_taxonomy": {"block": "F", "q": _t("Minimum share in green activities (EU Taxonomy)",
                                          "Part minimum dans des activités vertes (taxonomie européenne)",
                                          "Mindestanteil an grünen Tätigkeiten (EU-Taxonomie)"),
                     "a": {k: ["0 %", "5 %", "10 %", "20 %", "50 %"] for k in ("en", "fr", "de")}},
    "esg_sfdr": {"block": "F", "q": _t("Minimum share in sustainable investments (SFDR)",
                                      "Part minimum en investissements durables (SFDR)",
                                      "Mindestanteil an nachhaltigen Investitionen (SFDR)"),
                 "a": {k: ["0 %", "5 %", "10 %", "20 %", "50 %"] for k in ("en", "fr", "de")}},
}

# B. Product families: (key, label, knowledge level 0-3)
FAMILIES = [
    ("savings", _t("Savings accounts, money market funds", "Livrets, fonds monétaires", "Sparkonten, Geldmarktfonds"), 0),
    ("fonds_euros", _t("Fonds euros (assurance-vie)", "Fonds euros (assurance-vie)", "Fonds euros (Lebensversicherung)"), 1),
    ("bonds", _t("Bonds", "Obligations", "Anleihen"), 1),
    ("shares", _t("Shares", "Actions", "Aktien"), 2),
    ("funds", _t("Funds and ETFs", "Fonds et ETF", "Fonds und ETF"), 2),
    ("scpi", _t("Real estate funds (SCPI)", "Immobilier papier (SCPI)", "Immobilienfonds (SCPI)"), 2),
    ("structured", _t("Structured products", "Produits structurés", "Strukturierte Produkte"), 3),
    ("private_equity", _t("Private equity", "Capital-investissement (private equity)", "Private Equity"), 3),
    ("derivatives", _t("Options, futures, leverage", "Options, contrats à terme, effet de levier", "Optionen, Futures, Hebel"), 3),
]
YEARS = _t(["Never", "Under 2 years", "2 to 5 years", "Over 5 years"],
           ["Jamais", "Moins de 2 ans", "2 à 5 ans", "Plus de 5 ans"],
           ["Nie", "Unter 2 Jahren", "2 bis 5 Jahre", "Über 5 Jahre"])
TRADES = _t(["None", "1 to 5", "6 to 20", "More than 20"], ["Aucune", "1 à 5", "6 à 20", "Plus de 20"],
            ["Keine", "1 bis 5", "6 bis 20", "Mehr als 20"])

# C. Short test (answer True or False). Checks basic notions (ESMA guideline 4, paras 46-47).
QUIZ = [   # (question, right answer, product family it checks; "basics" = everyone)
    (_t("A share can lose all its value.", "Une action peut perdre toute sa valeur.", "Eine Aktie kann ihren ganzen Wert verlieren."), True, "basics"),
    (_t("A bond can never lose value.", "Une obligation ne peut jamais perdre de valeur.", "Eine Anleihe kann nie an Wert verlieren."), False, "basics"),
    (_t("A higher expected return comes with a higher risk.", "Un rendement espéré plus élevé va avec un risque plus élevé.",
        "Eine höhere erwartete Rendite geht mit höherem Risiko einher."), True, "basics"),
    (_t("A fund of 50 companies is usually less risky than one share.", "Un fonds de 50 sociétés est en général moins risqué qu'une seule action.",
        "Ein Fonds mit 50 Firmen ist meist weniger riskant als eine einzelne Aktie."), True, "basics"),
    (_t("The capital of a structured product is always protected.", "Le capital d'un produit structuré est toujours protégé.",
        "Das Kapital eines strukturierten Produkts ist immer geschützt."), False, "basics"),
    (_t("When interest rates rise, existing bonds lose value.", "Quand les taux montent, les obligations existantes perdent de la valeur.",
        "Wenn die Zinsen steigen, verlieren bestehende Anleihen an Wert."), True, "basics"),
    (_t("A bond usually pays a fixed interest until it ends.", "Une obligation verse en général un intérêt fixe jusqu'à son échéance.",
        "Eine Anleihe zahlt meist bis zum Ende einen festen Zins."), True, "bonds"),
    (_t("If the issuer goes bankrupt, part of the capital can be lost.", "Si l'émetteur fait faillite, on peut perdre une partie du capital.",
        "Wenn der Emittent pleitegeht, kann Kapital verloren gehen."), True, "bonds"),
    (_t("A dividend is guaranteed every year.", "Un dividende est garanti chaque année.", "Eine Dividende ist jedes Jahr garantiert."), False, "shares"),
    (_t("A share price can fall even when the company makes a profit.", "Le cours d'une action peut baisser même si l'entreprise fait des bénéfices.",
        "Ein Aktienkurs kann fallen, auch wenn die Firma Gewinn macht."), True, "shares"),
    (_t("An ETF follows an index, for example the CAC 40.", "Un ETF suit un indice, par exemple le CAC 40.",
        "Ein ETF bildet einen Index ab, zum Beispiel den CAC 40."), True, "funds"),
    (_t("A fund's fees make no difference over the long term.", "Les frais d'un fonds ne changent rien sur le long terme.",
        "Die Gebühren eines Fonds spielen langfristig keine Rolle."), False, "funds"),
    (_t("SCPI shares can be sold at any time, without delay.", "Les parts de SCPI se revendent à tout moment, sans délai.",
        "SCPI-Anteile kann man jederzeit ohne Wartezeit verkaufen."), False, "scpi"),
    (_t("The income of an SCPI depends on the rents it receives.", "Le revenu d'une SCPI dépend des loyers encaissés.",
        "Der Ertrag einer SCPI hängt von den Mieteinnahmen ab."), True, "scpi"),
    (_t("A structured product can end early, depending on an index.", "Un produit structuré peut s'arrêter avant son terme selon un indice.",
        "Ein strukturiertes Produkt kann je nach Index vorzeitig enden."), True, "structured"),
    (_t("Its protection depends on the strength of the bank that issued it.", "Sa protection dépend de la solidité de la banque qui l'émet.",
        "Sein Schutz hängt von der Stärke der ausgebenden Bank ab."), True, "structured"),
    (_t("Money in private equity is often locked for 8 to 10 years.", "L'argent placé en private equity est souvent bloqué 8 à 10 ans.",
        "Geld in Private Equity ist oft 8 bis 10 Jahre gebunden."), True, "private_equity"),
    (_t("With leverage, one can lose more than the money put in.", "Avec un effet de levier, on peut perdre plus que la mise de départ.",
        "Mit Hebel kann man mehr als den Einsatz verlieren."), True, "derivatives"),
]
GOALS = {"protect": _t("Protect the capital", "Protéger le capital", "Kapital schützen"),
         "income": _t("Extra income", "Revenus complémentaires", "Zusatzeinkommen"),
         "growth": _t("Grow the capital", "Faire croître le capital", "Kapital vermehren"),
         "retirement": _t("Retirement", "Retraite", "Ruhestand"),
         "home": _t("Buy a home", "Achat immobilier", "Immobilienkauf"),
         "transmit": _t("Pass on to children", "Transmettre", "Vererben")}
PAI = {"climate": _t("Climate (greenhouse gas)", "Climat (gaz à effet de serre)", "Klima (Treibhausgase)"),
       "biodiversity": _t("Biodiversity", "Biodiversité", "Biodiversität"),
       "water": _t("Water and waste", "Eau et déchets", "Wasser und Abfall"),
       "social": _t("Human rights, work conditions", "Droits humains, conditions de travail", "Menschenrechte, Arbeitsbedingungen"),
       "weapons": _t("Controversial weapons", "Armes controversées", "Umstrittene Waffen"),
       "governance": _t("Corruption, governance", "Corruption, gouvernance", "Korruption, Unternehmensführung")}
PROFILES = {
    1: {"en": "Prudent", "fr": "Prudent", "de": "Vorsichtig"},
    2: {"en": "Moderate", "fr": "Modéré", "de": "Moderat"},
    3: {"en": "Balanced", "fr": "Équilibré", "de": "Ausgewogen"},
    4: {"en": "Dynamic", "fr": "Dynamique", "de": "Dynamisch"},
    5: {"en": "Offensive", "fr": "Offensif", "de": "Offensiv"},
}
MAX_SRI = {1: 2, 2: 3, 3: 4, 4: 5, 5: 7}   # our choice: highest risk level (1-7) allowed per profile

# Limits: answer index -> highest profile allowed by that answer
HORIZON_CAP = [1, 3, 4, 5]
LOSS_CAP = [1, 2, 4, 5]
LIQUIDITY_CAP = [5, 5, 3, 2]
KNOW_CAP = {0: 2, 1: 2, 2: 3, 3: 3, 4: 4, 5: 4, 6: 5}     # knowledge + experience (0 to 6)
TOLERANCE = {0: 1, 1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 6: 4, 7: 4, 8: 5, 9: 5}   # reaction + choice + objective (0 to 9)
CUSHION_CAP = 3          # our choice: without a safety cushion, not more than Balanced
LEVEL = {k: lvl for k, _, lvl in FAMILIES}


def quiz_score(r: RiskAnswers, family: str = None):
    answered = [(a, QUIZ[i][1]) for i, a in enumerate(r.quiz[:len(QUIZ)])
                if a is not None and (family is None or QUIZ[i][2] == family)]
    return sum(a == ok for a, ok in answered), len(answered)


def family_checks(r: RiskAnswers) -> dict:
    """For each product family the client says they know: True (test right), False (a wrong answer), None (not tested)."""
    out = {}
    for p in r.products:
        if p.knows and LEVEL.get(p.family, 0) >= 1:
            right, n = quiz_score(r, p.family)
            out[p.family] = None if n == 0 else right == n
    return out


def knowledge(r: RiskAnswers) -> dict:
    """Knowledge 0-3 and experience 0-3, from the product table, checked by the test."""
    if not r.products:                       # old short questionnaire
        return {"declared": r.knowledge, "k": r.knowledge, "e": r.experience, "test_ok": None}
    known = [LEVEL.get(p.family, 0) for p in r.products if p.knows]
    declared = max(known, default=0)
    e = max((p.years for p in r.products if p.invested and LEVEL.get(p.family, 0) >= 2), default=0)
    right, n = quiz_score(r)
    b_right, b_n = quiz_score(r, "basics")
    test_ok = None if b_n == 0 else b_right / b_n >= 0.5
    checks = family_checks(r)
    k = max([LEVEL.get(p.family, 0) for p in r.products if p.knows and checks.get(p.family) is not False], default=0)
    if test_ok is False:
        k = min(k, 1)                          # what the client says is not confirmed by the test
    elif test_ok and (r.finance_job or r.education == 2) and right == n:
        k = max(k, 2)
    return {"declared": declared, "k": k, "e": e, "test_ok": test_ok, "right": right, "n": n, "checks": checks,
            "failed": [f for f, ok in checks.items() if ok is False]}


def contradictions(r: RiskAnswers, kn: dict = None) -> list:
    kn = kn or knowledge(r)
    out = []
    if kn["test_ok"] is False and kn["declared"] >= 2:
        out.append("know_test")
    if r.objective == 3 and r.horizon == 0:
        out.append("growth_short")
    if r.loss == 3 and r.reaction == 0:
        out.append("loss_reaction")
    if r.choice == 3 and r.loss <= 1:
        out.append("choice_loss")
    if any(g.horizon < 2 for g in r.goals) and r.horizon >= 2:
        out.append("goal_horizon")
    if r.liquidity >= 2 and r.horizon >= 2:
        out.append("liquidity_horizon")
    if kn["declared"] == 3 and kn["e"] == 0 and r.products:
        out.append("complex_no_exp")
    if kn.get("failed") and "know_test" not in out:
        out.append("family_test")
    if r.big_expense and r.horizon >= 3:
        out.append("expense_horizon")
    if r.wealth_share == 0 and r.loss == 3:
        out.append("share_loss")
    return out


def profile(r: RiskAnswers, cushion_ok: bool = True) -> dict:
    kn = knowledge(r)
    base = TOLERANCE[min(r.reaction + r.choice + r.objective + (r.reaction if not r.products and not r.choice else 0), 9)]
    caps = {"horizon": HORIZON_CAP[r.horizon], "loss": LOSS_CAP[r.loss], "knowledge": KNOW_CAP[kn["k"] + kn["e"]],
            "liquidity": LIQUIDITY_CAP[r.liquidity]}
    if not cushion_ok:
        caps["capacity"] = CUSHION_CAP
    if r.wealth_share == 0:
        caps["wealth_share"] = CUSHION_CAP
    if r.income_stability == 0:
        caps["income"] = CUSHION_CAP
    level = min([base] + list(caps.values()))
    limited_by = [k for k, v in caps.items() if v == level and v < base]
    return {"level": level, "base": base, "caps": caps, "limited_by": limited_by, "max_sri": MAX_SRI[level],
            "knowledge": kn, "contradictions": contradictions(r, kn)}


def answered(r: RiskAnswers) -> int:
    """How many answers the questionnaire holds (to show it is complete)."""
    return (len(QUESTIONS) + 3 + 3 * len(r.products) + sum(a is not None for a in r.quiz) + 2 * len(r.goals)
            + len(r.esg_pai))


def position_sri(asset_class: str, name: str = "", sector: str = "") -> int:
    scale = N("sri_scale")
    if asset_class == "fund" and "etf" in name.lower():
        return scale["etf"]
    if asset_class == "fund" and sector == "bonds":
        return scale["bond"]
    return scale.get(asset_class, scale["other"])


def adequacy(c: ClientFile, max_sri: int) -> dict:
    """Risk level of each line of the financial assets, compared with the profile."""
    rows, total = [], 0.0
    for a in c.statement.accounts:
        if a.account_type in ("compte_courant", "livret"):
            rows.append({"name": a.account_name, "value": a.total_value, "sri": 1})
            continue
        for p in a.positions:
            rows.append({"name": p.name, "value": p.market_value, "sri": position_sri(p.asset_class, p.name, p.sector or "")})
        if a.cash_value:
            rows.append({"name": a.account_name, "value": a.cash_value, "sri": 1})
    total = sum(r["value"] for r in rows) or 1
    avg = sum(r["value"] * r["sri"] for r in rows) / total
    above = [r for r in rows if r["sri"] > max_sri]
    above_share = sum(r["value"] for r in above) / total
    for r in rows:
        r["ok"] = r["sri"] <= max_sri
        r["weight"] = r["value"] / total
    # Our rule: the portfolio fits if its average risk is within the profile and less than a quarter is above it.
    fits = avg <= max_sri and above_share <= 0.25
    return {"rows": rows, "avg": avg, "above": above, "above_share": above_share, "fits": fits}


def profile_for(c: ClientFile) -> dict | None:
    """Profile of a client, using the safety cushion from the balance sheet (capacity to bear losses)."""
    if not c.profile.risk:
        return None
    from .rules import total_cash
    from .wealth import emergency
    em = emergency(c, total_cash(c))
    return profile(c.profile.risk, cushion_ok=em["ok"] if em else True)

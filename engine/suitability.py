"""
INVESTOR PROFILE (MiFID II): know the client before advising.

The law (MiFID II art. 25, ESMA guidelines 2022) asks the bank to collect:
  - knowledge and experience      -> questions "knowledge" and "experience"
  - money situation, loss it can bear -> question "loss"
  - goals and risk tolerance      -> questions "horizon", "reaction", "objective"
  - sustainability wishes         -> question "esg" (recorded, does not change the risk level)

How the profile is found (our method, kept simple and prudent):
  1. Risk tolerance (reaction + objective) gives a first level, 1 (prudent) to 5 (offensive).
  2. Three limits can only LOWER it: time horizon, loss the client can bear, knowledge and experience.
     The most prudent answer wins. The app says which answer set the limit.
  3. Each profile has a highest risk level allowed on the 1-7 scale (SRI) of the key information document.

Then the adequacy check compares each investment's risk level with the profile.
"""
from .schema import ClientFile, RiskAnswers
from .sources import N

QUESTIONS = {
    "horizon": {
        "q": {"en": "When could the client need this money?", "fr": "Dans combien de temps le client peut-il avoir besoin de cet argent ?",
              "de": "Wann könnte der Kunde dieses Geld brauchen?"},
        "a": {"en": ["Within 2 years", "2 to 5 years", "5 to 8 years", "More than 8 years"],
              "fr": ["Moins de 2 ans", "2 à 5 ans", "5 à 8 ans", "Plus de 8 ans"],
              "de": ["In weniger als 2 Jahren", "2 bis 5 Jahre", "5 bis 8 Jahre", "Mehr als 8 Jahre"]}},
    "knowledge": {
        "q": {"en": "Which investments does the client know well?", "fr": "Quels placements le client connaît-il bien ?",
              "de": "Welche Anlagen kennt der Kunde gut?"},
        "a": {"en": ["Savings accounts only", "Also fonds euros and bonds", "Also shares and funds",
                     "Also complex products (structured products, options)"],
              "fr": ["Seulement les livrets", "Aussi le fonds euros et les obligations", "Aussi les actions et les fonds",
                     "Aussi les produits complexes (produits structurés, options)"],
              "de": ["Nur Sparkonten", "Auch fonds euros und Anleihen", "Auch Aktien und Fonds",
                     "Auch komplexe Produkte (strukturierte Produkte, Optionen)"]}},
    "experience": {
        "q": {"en": "For how long has the client invested in shares or funds?", "fr": "Depuis combien de temps le client investit-il en actions ou en fonds ?",
              "de": "Seit wann investiert der Kunde in Aktien oder Fonds?"},
        "a": {"en": ["Never", "Less than 2 years", "2 to 5 years", "More than 5 years"],
              "fr": ["Jamais", "Moins de 2 ans", "2 à 5 ans", "Plus de 5 ans"],
              "de": ["Nie", "Weniger als 2 Jahre", "2 bis 5 Jahre", "Mehr als 5 Jahre"]}},
    "reaction": {
        "q": {"en": "The investments lose 20% in 3 months. What does the client do?",
              "fr": "Les placements perdent 20 % en 3 mois. Que fait le client ?",
              "de": "Die Anlagen verlieren 20 % in 3 Monaten. Was macht der Kunde?"},
        "a": {"en": ["Sells everything", "Sells a part", "Waits", "Buys more"],
              "fr": ["Il vend tout", "Il vend une partie", "Il attend", "Il achète plus"],
              "de": ["Verkauft alles", "Verkauft einen Teil", "Wartet ab", "Kauft nach"]}},
    "loss": {
        "q": {"en": "What loss in one year can the client bear without changing their life?",
              "fr": "Quelle perte sur un an le client peut-il supporter sans changer sa vie ?",
              "de": "Welchen Verlust in einem Jahr kann der Kunde tragen, ohne sein Leben zu ändern?"},
        "a": {"en": ["None", "Up to 10%", "Up to 20%", "More than 20%"],
              "fr": ["Aucune", "Jusqu'à 10 %", "Jusqu'à 20 %", "Plus de 20 %"],
              "de": ["Keinen", "Bis 10 %", "Bis 20 %", "Mehr als 20 %"]}},
    "objective": {
        "q": {"en": "Main goal of the client?", "fr": "Objectif principal du client ?", "de": "Hauptziel des Kunden?"},
        "a": {"en": ["Protect the capital", "Regular income", "Moderate growth", "Strong growth"],
              "fr": ["Protéger le capital", "Des revenus réguliers", "Une croissance modérée", "Une forte croissance"],
              "de": ["Kapital schützen", "Regelmäßige Erträge", "Moderates Wachstum", "Starkes Wachstum"]}},
    "esg": {
        "q": {"en": "Does the client want sustainable investments?", "fr": "Le client souhaite-t-il des placements durables ?",
              "de": "Wünscht der Kunde nachhaltige Anlagen?"},
        "a": {"en": ["No preference", "Yes, for a part", "Yes, as much as possible"],
              "fr": ["Pas de préférence", "Oui, pour une partie", "Oui, le plus possible"],
              "de": ["Keine Präferenz", "Ja, für einen Teil", "Ja, so viel wie möglich"]}},
}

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
KNOW_CAP = {0: 2, 1: 2, 2: 3, 3: 3, 4: 4, 5: 4, 6: 5}     # knowledge + experience (0 to 6)
TOLERANCE = {0: 1, 1: 1, 2: 2, 3: 3, 4: 3, 5: 4, 6: 5}    # reaction + objective (0 to 6)


def profile(r: RiskAnswers) -> dict:
    base = TOLERANCE[r.reaction + r.objective]
    caps = {"horizon": HORIZON_CAP[r.horizon], "loss": LOSS_CAP[r.loss],
            "knowledge": KNOW_CAP[r.knowledge + r.experience]}
    level = min([base] + list(caps.values()))
    limited_by = [k for k, v in caps.items() if v == level and v < base]
    return {"level": level, "base": base, "caps": caps, "limited_by": limited_by, "max_sri": MAX_SRI[level]}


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

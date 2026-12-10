"""
NEWS THAT CONCERN THE CLIENT.

The idea: a banker does not need all the news. They need the news that touch THIS client:
  - a tax change in the country where the client lives or works,
  - a company the client owns, or its sector,
  - something that moves an asset class the client holds (rates move cash, fonds euros, bonds).

How it works (plain Python, no AI, zero cost):
  1. NEWS is a list of news items. Each one has: date, title, short summary, source link, status
     (decided, proposed, upcoming), and TAGS that say who it concerns.
  2. relevant(client) reads the client file and keeps only the items whose tags match.
     For each match it writes WHY in one sentence, with the client's own numbers.

Rules for sources:
  - Only sources in TRUSTED (official sites, the company itself, established financial press).
    tests/test_engine.py checks that every item uses a trusted domain. No blogs, no social media.
  - Every item has a date and a link. "proposed" items are not law yet: we say it.
  - The app never says "buy" or "sell". Advice on a precise security is regulated (MiFID II).
    It says "to discuss" and the banker decides.

NEWS_CHECKED is the date the list was last checked. Update the list by hand, with sources.
"""
from urllib.parse import urlparse

from .portfolio import describe
from .schema import ClientFile

NEWS_CHECKED = "2026-12-10"

# Allowed sources. kind: official (state, central bank, court), company (the company itself),
# press (established news or specialist tax and finance press).
TRUSTED = {
    "legifiscal.fr": ("Legifiscal", "press"),
    "alexia.fr": ("Alexia", "press"),
    "blog.nalo.fr": ("Nalo", "press"),
    "lesfrontaliers.lu": ("Lesfrontaliers.lu", "press"),
    "centraledesscpi.com": ("Centrale des SCPI", "press"),
    "ecb.europa.eu": ("European Central Bank", "official"),
    "aljazeera.com": ("Al Jazeera", "press"),
    "cnbc.com": ("CNBC", "press"),
    "cnbcafrica.com": ("CNBC Africa", "press"),
    "aol.com": ("Reuters (via AOL)", "press"),
    "fortune.com": ("Fortune", "press"),
    "ideal-investisseur.fr": ("Idéal Investisseur", "press"),
    "globenewswire.com": ("GlobeNewswire (company release)", "company"),
}

STATUS = {
    "decided": {"en": "Decided", "fr": "Décidé", "de": "Beschlossen"},
    "proposed": {"en": "Proposed, not law yet", "fr": "Proposé, pas encore voté", "de": "Vorgeschlagen, noch nicht Gesetz"},
    "upcoming": {"en": "Upcoming", "fr": "À venir", "de": "Steht bevor"},
    "fact": {"en": "Happened", "fr": "Fait", "de": "Geschehen"},
}

GROUPS = {
    "tax": {"en": "Tax and rules", "fr": "Fiscalité et règles", "de": "Steuern und Regeln"},
    "holdings": {"en": "The client's investments", "fr": "Ses placements", "de": "Seine Anlagen"},
    "world": {"en": "Markets and world", "fr": "Marchés et monde", "de": "Märkte und Welt"},
}

# Tags (who it concerns):
#   countries: client lives or works there        accounts: client has this type of account
#   isins: client owns this security               sectors: client owns a share in this sector
#   holds: asset classes ("cash", "fonds_euros", "bond", "world_fund")
#   older: someone is 62 or more                   children: client has children
NEWS = [
    {
        "id": "fr_av_990i", "group": "tax", "date": "2026-12-09", "status": "proposed",
        "tags": {"countries": ["FR"], "accounts": ["assurance_vie"]},
        "title": {"en": "Life insurance: the €152,500 allowance could fall to €100,000",
                  "fr": "Assurance-vie : l'abattement de 152 500 € pourrait passer à 100 000 €",
                  "de": "Lebensversicherung: Freibetrag von 152.500 € könnte auf 100.000 € sinken"},
        "text": {"en": "The Senate voted the 2027 budget on 9 December with this change, for payments made from 2027. "
                       "The government is against it. The final vote is still to come.",
                 "fr": "Le Sénat a voté le budget 2027 le 9 décembre avec ce changement, pour les versements faits à partir de 2027. "
                       "Le gouvernement est contre. Le vote final reste à venir.",
                 "de": "Der Senat hat den Haushalt 2027 am 9. Dezember mit dieser Änderung beschlossen, für Einzahlungen ab 2027. "
                       "Die Regierung ist dagegen. Die Schlussabstimmung steht noch aus."},
        "discuss": {"en": "Payments made before 31 December 2026 keep the current rule.",
                    "fr": "Les versements faits avant le 31 décembre 2026 gardent la règle actuelle.",
                    "de": "Einzahlungen vor dem 31. Dezember 2026 behalten die heutige Regel."},
        "sources": ["https://www.legifiscal.fr/actualites-fiscales/4773-plf-2027-senat-adopte-budget.html",
                    "https://blog.nalo.fr/abattement-152-500-assurance-vie/"],
    },
    {
        "id": "fr_gifts", "group": "tax", "date": "2026-12-09", "status": "proposed",
        "tags": {"countries": ["FR"], "children": True},
        "title": {"en": "Cash gifts to children: a reduced 6% tax in 2027",
                  "fr": "Dons d'argent aux enfants : un taux réduit de 6 % en 2027",
                  "de": "Geldschenkungen an Kinder: reduzierter Satz von 6 % im Jahr 2027"},
        "text": {"en": "The 2027 budget plans a 6% rate on cash gifts, up to €100,000 per giver and per child. "
                       "The Senate extended it to all of 2027. Not final yet.",
                 "fr": "Le budget 2027 prévoit un taux de 6 % sur les dons d'argent, jusqu'à 100 000 € par donateur et par enfant. "
                       "Le Sénat l'a étendu à toute l'année 2027. Pas encore définitif.",
                 "de": "Der Haushalt 2027 sieht 6 % auf Geldschenkungen vor, bis 100.000 € pro Schenker und Kind. "
                       "Der Senat hat es auf ganz 2027 ausgeweitet. Noch nicht endgültig."},
        "discuss": {"en": "If the client plans to help the children, the timing could matter.",
                    "fr": "Si le client veut aider ses enfants, le bon moment peut compter.",
                    "de": "Wenn der Kunde den Kindern helfen will, kann der Zeitpunkt zählen."},
        "sources": ["https://www.alexia.fr/fiche/13429/plf-2027-les-principales-mesures-fiscales-a-connaitre-pour-particuliers-et-entreprises.htm",
                    "https://www.legifiscal.fr/actualites-fiscales/4773-plf-2027-senat-adopte-budget.html"],
    },
    {
        "id": "fr_pensions", "group": "tax", "date": "2026-12-09", "status": "proposed",
        "tags": {"countries": ["FR"], "older": True},
        "title": {"en": "Pensions: a smaller 10% allowance",
                  "fr": "Retraites : un abattement de 10 % plus petit",
                  "de": "Renten: kleinerer Freibetrag von 10 %"},
        "text": {"en": "Today the 10% allowance on pensions is capped at €4,439. The Senate's version of the 2027 budget caps it at €1,000. "
                       "Not final yet.",
                 "fr": "Aujourd'hui, l'abattement de 10 % sur les pensions est plafonné à 4 439 €. La version du Sénat du budget 2027 le plafonne à 1 000 €. "
                       "Pas encore définitif.",
                 "de": "Heute ist der 10 %-Freibetrag auf Renten auf 4.439 € begrenzt. Die Senatsfassung des Haushalts 2027 begrenzt ihn auf 1.000 €. "
                       "Noch nicht endgültig."},
        "discuss": {"en": "Retired clients could pay more income tax from 2027.",
                    "fr": "Les clients retraités pourraient payer plus d'impôt à partir de 2027.",
                    "de": "Rentner könnten ab 2027 mehr Einkommensteuer zahlen."},
        "sources": ["https://www.legifiscal.fr/actualites-fiscales/4773-plf-2027-senat-adopte-budget.html"],
    },
    {
        "id": "fr_brackets", "group": "tax", "date": "2026-10-05", "status": "proposed",
        "tags": {"countries": ["FR"]},
        "title": {"en": "Income tax brackets raised by 2.1%",
                  "fr": "Tranches de l'impôt relevées de 2,1 %",
                  "de": "Steuerstufen um 2,1 % angehoben"},
        "text": {"en": "The 2027 budget raises the income tax brackets by 2.1% to follow prices. Not final yet.",
                 "fr": "Le budget 2027 relève les tranches de l'impôt de 2,1 % pour suivre les prix. Pas encore définitif.",
                 "de": "Der Haushalt 2027 hebt die Steuerstufen um 2,1 % an, wie die Preise. Noch nicht endgültig."},
        "discuss": {"en": "Small effect. The tax bracket of the client can stay the same.",
                    "fr": "Effet faible. La tranche d'impôt du client peut rester la même.",
                    "de": "Kleiner Effekt. Die Steuerstufe des Kunden kann gleich bleiben."},
        "sources": ["https://www.alexia.fr/fiche/13429/plf-2027-les-principales-mesures-fiscales-a-connaitre-pour-particuliers-et-entreprises.htm"],
    },
    {
        "id": "lu_class_u", "group": "tax", "date": "2026-10-28", "status": "decided",
        "tags": {"countries": ["LU"]},
        "title": {"en": "Luxembourg: one single tax class from 2028",
                  "fr": "Luxembourg : une seule classe d'impôt à partir de 2028",
                  "de": "Luxemburg: eine einzige Steuerklasse ab 2028"},
        "text": {"en": "Parliament voted law 8676 on 28 October 2026. Married couples can keep their class for 25 years, "
                       "or switch once, for good.",
                 "fr": "Le Parlement a voté la loi 8676 le 28 octobre 2026. Les couples mariés peuvent garder leur classe pendant 25 ans, "
                       "ou changer une seule fois, sans retour.",
                 "de": "Das Parlament hat das Gesetz 8676 am 28. Oktober 2026 beschlossen. Verheiratete Paare können ihre Klasse 25 Jahre behalten "
                       "oder einmal endgültig wechseln."},
        "discuss": {"en": "Check with a tax adviser which choice is better for the couple.",
                    "fr": "Vérifier avec un fiscaliste le meilleur choix pour le couple.",
                    "de": "Mit einem Steuerberater die beste Wahl für das Paar prüfen."},
        "sources": ["https://www.lesfrontaliers.lu/fiscalite/le-parlement-donne-son-feu-vert-a-la-reforme-fiscale-au-luxembourg/"],
    },
    {
        "id": "ecb_dec", "group": "world", "date": "2026-12-17", "status": "upcoming",
        "tags": {"holds": ["cash", "fonds_euros", "bond"]},
        "title": {"en": "ECB meeting on 17 December: markets expect a rate rise",
                  "fr": "BCE le 17 décembre : les marchés attendent une hausse des taux",
                  "de": "EZB am 17. Dezember: Märkte erwarten eine Zinserhöhung"},
        "text": {"en": "The deposit rate is 2.50% since September. Markets expect 2.75%. This is an expectation, not a decision.",
                 "fr": "Le taux de dépôt est à 2,50 % depuis septembre. Les marchés attendent 2,75 %. C'est une attente, pas une décision.",
                 "de": "Der Einlagensatz liegt seit September bei 2,50 %. Märkte erwarten 2,75 %. Eine Erwartung, keine Entscheidung."},
        "discuss": {"en": "Higher rates: better return on cash and new bonds, existing bonds lose a little value.",
                    "fr": "Taux plus hauts : l'épargne et les nouvelles obligations rapportent plus, les anciennes obligations perdent un peu de valeur.",
                    "de": "Höhere Zinsen: mehr Ertrag auf Erspartes und neue Anleihen, alte Anleihen verlieren etwas Wert."},
        "sources": ["https://www.centraledesscpi.com/article/bce-17-decembre-2026-hausse-taux-epargne-scpi"],
    },
    {
        "id": "nvda_china", "group": "world", "date": "2026-12-08", "status": "fact",
        "tags": {"sectors": ["tech"], "holds": ["world_fund"]},
        "title": {"en": "US cracks down on Nvidia chips going to China",
                  "fr": "Les États-Unis serrent la vis sur les puces Nvidia envoyées en Chine",
                  "de": "USA gehen gegen Nvidia-Chips nach China vor"},
        "text": {"en": "On 8 December the US Justice Department charged people accused of sending Nvidia AI chips to China. "
                       "US rules on chip sales to China are getting stricter.",
                 "fr": "Le 8 décembre, la justice américaine a inculpé des personnes accusées d'avoir envoyé des puces IA Nvidia en Chine. "
                       "Les règles américaines sur la vente de puces à la Chine se durcissent.",
                 "de": "Am 8. Dezember hat das US-Justizministerium Personen angeklagt, die Nvidia-KI-Chips nach China geschickt haben sollen. "
                       "Die US-Regeln für Chipverkäufe nach China werden strenger."},
        "discuss": {"en": "US tech shares weigh a lot in world indexes. Check the client's exposure.",
                    "fr": "La tech américaine pèse lourd dans les indices mondiaux. Vérifier l'exposition du client.",
                    "de": "US-Tech wiegt schwer in Weltindizes. Engagement des Kunden prüfen."},
        "sources": ["https://www.aljazeera.com/news/2026/12/8/us-government-accuses-executive-of-diverting-nvidia-ai-chips-to-china",
                    "https://www.cnbc.com/2026/12/03/nvidia-china-chip-access-rules.html"],
    },
    {
        "id": "aapl_eu", "group": "holdings", "date": "2026-12-09", "status": "fact",
        "tags": {"isins": ["US0378331005"]},
        "title": {"en": "Apple fights its €1.84 billion EU fine in court",
                  "fr": "Apple conteste en justice son amende européenne de 1,84 milliard €",
                  "de": "Apple kämpft vor Gericht gegen 1,84 Mrd. € EU-Strafe"},
        "text": {"en": "Apple argued before the EU General Court in Luxembourg. The fine is about App Store rules against music apps like Spotify. "
                       "A ruling can take years.",
                 "fr": "Apple a plaidé devant le Tribunal de l'UE à Luxembourg. L'amende porte sur les règles de l'App Store contre les applis de musique comme Spotify. "
                       "La décision peut prendre des années.",
                 "de": "Apple hat vor dem EU-Gericht in Luxemburg verhandelt. Es geht um App-Store-Regeln gegen Musik-Apps wie Spotify. "
                       "Ein Urteil kann Jahre dauern."},
        "discuss": {"en": "Long-term legal risk. No short-term effect expected.",
                    "fr": "Risque juridique de long terme. Pas d'effet attendu à court terme.",
                    "de": "Langfristiges Rechtsrisiko. Kurzfristig kein Effekt erwartet."},
        "sources": ["https://www.aol.com/apple-challenges-2-billion-eu-163212192.html"],
    },
    {
        "id": "tte_enerparc", "group": "holdings", "date": "2026-12-02", "status": "fact",
        "tags": {"isins": ["FR0000120271"]},
        "title": {"en": "TotalEnergies buys 2 GW of solar plants in Germany",
                  "fr": "TotalEnergies rachète 2 GW de centrales solaires en Allemagne",
                  "de": "TotalEnergies kauft 2 GW Solarparks in Deutschland"},
        "text": {"en": "Agreement with Enerparc, a German solar producer in insolvency. Competition authorities must still approve it.",
                 "fr": "Accord avec Enerparc, producteur solaire allemand en faillite. Les autorités de la concurrence doivent encore valider.",
                 "de": "Einigung mit Enerparc, einem insolventen deutschen Solarproduzenten. Die Wettbewerbsbehörden müssen noch zustimmen."},
        "discuss": {"en": "The group keeps growing in electricity, next to oil and gas.",
                    "fr": "Le groupe continue de grandir dans l'électricité, à côté du pétrole et du gaz.",
                    "de": "Der Konzern wächst weiter im Strom, neben Öl und Gas."},
        "sources": ["https://www.ideal-investisseur.fr/en/stock-news/totalenergies-shares-gain-4-over-one-week-following-its-german-deal/31014.html"],
    },
    {
        "id": "mc_dividend", "group": "holdings", "date": "2026-12-03", "status": "fact",
        "tags": {"isins": ["FR0000121014"]},
        "title": {"en": "LVMH paid an interim dividend of €5.50 per share",
                  "fr": "LVMH a versé un acompte sur dividende de 5,50 € par action",
                  "de": "LVMH hat eine Zwischendividende von 5,50 € je Aktie gezahlt"},
        "text": {"en": "Paid on 3 December 2026 to shareholders on 30 November.",
                 "fr": "Versé le 3 décembre 2026 aux actionnaires du 30 novembre.",
                 "de": "Gezahlt am 3. Dezember 2026 an die Aktionäre vom 30. November."},
        "discuss": {"en": "This dividend is taxed this year: compare flat tax and scale in the Simulations tab.",
                    "fr": "Ce dividende est imposé cette année : comparer flat tax et barème dans l'onglet Simulations.",
                    "de": "Diese Dividende wird dieses Jahr besteuert: Pauschalsteuer und Tarif im Tab Simulationen vergleichen."},
        "sources": ["https://www.ideal-investisseur.fr/en/stock-news/lvmh-to-pay-an-interim-dividend-of-eur5-50-per-share-on-december-3/30395.html"],
    },
    {
        "id": "dangote_ipo", "group": "world", "date": "2026-12-01", "status": "fact",
        "tags": {"sectors": ["energy"]},
        "title": {"en": "Dangote refinery: Africa's largest IPO",
                  "fr": "Raffinerie Dangote : la plus grosse introduction en Bourse d'Afrique",
                  "de": "Dangote-Raffinerie: größter Börsengang Afrikas"},
        "text": {"en": "Listed on the Nigerian Exchange on 1 December after raising about $2 billion. +20% on day one, then most of it lost in the same week.",
                 "fr": "Cotée à la Bourse du Nigeria le 1er décembre après une levée d'environ 2 milliards $. +20 % le premier jour, puis presque tout reperdu dans la semaine.",
                 "de": "Seit 1. Dezember an der nigerianischen Börse, nach rund 2 Mrd. $. +20 % am ersten Tag, dann fast alles in derselben Woche verloren."},
        "discuss": {"en": "Same sector as the client's energy shares. A frontier market: currency risk (naira) and limited access from France.",
                    "fr": "Même secteur que les actions énergie du client. Marché frontière : risque de change (naira) et accès limité depuis la France.",
                    "de": "Gleiche Branche wie die Energieaktien des Kunden. Grenzmarkt: Währungsrisiko (Naira), Zugang aus Frankreich begrenzt."},
        "sources": ["https://www.cnbcafrica.com/2026/nigerias-dangote-oil-refinery-to-list-shares-after-africas-largest-ever-ipo",
                    "https://fortune.com/2026/12/05/dangote-refinery-ipo-net-worth-29-billion/"],
    },
]

WHY = {
    "live": {"en": ("{who} lives {c}.", "{who} live {c}."), "fr": ("{who} habite {c}.", "{who} habitent {c}."),
             "de": ("{who} wohnt {c}.", "{who} wohnen {c}.")},
    "work": {"en": ("{who} works {c}.", "{who} work {c}."), "fr": ("{who} travaille {c}.", "{who} travaillent {c}."),
             "de": ("{who} arbeitet {c}.", "{who} arbeiten {c}.")},
    "account": {"en": "The client has {v} in {a}.", "fr": "Le client a {v} en {a}.", "de": "Der Kunde hat {v} in {a}."},
    "isin": {"en": "The client owns {n}: {v}, {p} of the assets.", "fr": "Le client détient {n} : {v}, soit {p} du patrimoine.",
             "de": "Der Kunde hält {n}: {v}, {p} des Vermögens."},
    "sector": {"en": "The client owns shares in the same sector: {n}.", "fr": "Le client détient des actions du même secteur : {n}.",
               "de": "Der Kunde hält Aktien derselben Branche: {n}."},
    "cash": {"en": "{v} of savings and cash.", "fr": "{v} d'épargne et de liquidités.", "de": "{v} Erspartes und Bargeld."},
    "fonds_euros": {"en": "{v} in fonds euros.", "fr": "{v} en fonds euros.", "de": "{v} in Fonds euros."},
    "bond": {"en": "{v} in bonds.", "fr": "{v} en obligations.", "de": "{v} in Anleihen."},
    "world_fund": {"en": "World funds ({v}): US tech is a big part of them.", "fr": "Fonds monde ({v}) : la tech américaine en est une grosse part.",
                   "de": "Weltfonds ({v}): US-Tech ist ein großer Teil davon."},
    "older": {"en": "{who} is {a}.", "fr": "{who} a {a} ans.", "de": "{who} ist {a} Jahre alt."},
    "children": {"en": "{n} children.", "fr": "{n} enfants.", "de": "{n} Kinder."},
}

COUNTRY_NAMES = {"FR": {"en": "in France", "fr": "en France", "de": "in Frankreich"},
                 "LU": {"en": "in Luxembourg", "fr": "au Luxembourg", "de": "in Luxemburg"}}


def _and(names, lang):
    word = {"en": "and", "fr": "et", "de": "und"}[lang]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + f" {word} " + names[-1]
ACCOUNT_NAMES = {"assurance_vie": {"en": "life insurance", "fr": "assurance-vie", "de": "Lebensversicherung"}}


def source_info(url: str) -> tuple[str, str]:
    """(name, kind) of a trusted source. Raises if the source is not in TRUSTED."""
    host = urlparse(url).netloc.lower().removeprefix("www.")
    if host not in TRUSTED:
        raise ValueError(f"Source not trusted: {host}")
    return TRUSTED[host]


def _money(x, lang):
    s = f"{x:,.0f}".replace(",", " " if lang == "fr" else ("." if lang == "de" else ","))
    return f"{s} €" if lang != "en" else f"€{s}"


def _pct(x, lang):
    s = f"{x * 100:.1f}"
    return (s.replace(".", ",") + " %") if lang in ("fr", "de") else s + "%"


def relevant(c: ClientFile, lang: str = "en") -> list[dict]:
    """The news items that concern this client, newest first, each with a list of reasons (WHY)."""
    people = c.profile.people
    total = c.statement.grand_total or 1
    by_account, by_class, owned, sectors = {}, {}, {}, {}
    for a in c.statement.accounts:
        by_account[a.account_type] = by_account.get(a.account_type, 0) + a.total_value
        if a.account_type in ("compte_courant", "livret"):
            by_class["cash"] = by_class.get("cash", 0) + a.total_value
        else:
            by_class["cash"] = by_class.get("cash", 0) + (a.cash_value or 0)
        for p in a.positions:
            d = describe(p)
            by_class[p.asset_class] = by_class.get(p.asset_class, 0) + p.market_value
            if p.asset_class == "fund" and d["market"] == "WORLD":
                by_class["world_fund"] = by_class.get("world_fund", 0) + p.market_value
            if p.isin:
                owned[p.isin] = (p.name, owned.get(p.isin, ("", 0))[1] + p.market_value)
            if p.asset_class == "equity" and d["sector"] != "unknown":
                sectors.setdefault(d["sector"], []).append(p.name)

    out = []
    for item in NEWS:
        t, why = item["tags"], []
        if "countries" in t:
            for cc in t["countries"]:
                live = [p.name.split()[0] for p in people if p.country_of_residence == cc]
                work = [p.name.split()[0] for p in people if p.country_of_work == cc and p.country_of_residence != cc]
                if live:
                    why.append(WHY["live"][lang][len(live) > 1].format(who=_and(live, lang), c=COUNTRY_NAMES[cc][lang]))
                if work:
                    why.append(WHY["work"][lang][len(work) > 1].format(who=_and(work, lang), c=COUNTRY_NAMES[cc][lang]))
            if not why:
                continue
        if "accounts" in t:
            acc = [a for a in t["accounts"] if by_account.get(a)]
            if not acc:
                continue
            why += [WHY["account"][lang].format(v=_money(by_account[a], lang), a=ACCOUNT_NAMES[a][lang]) for a in acc]
        if t.get("older"):
            old = [p for p in people if p.age >= 62]
            if not old:
                continue
            why += [WHY["older"][lang].format(who=p.name.split()[0], a=p.age) for p in old]
        if t.get("children"):
            if not c.profile.children:
                continue
            why.append(WHY["children"][lang].format(n=c.profile.children))
        # Holdings: at least one of isins, sectors, holds must match (they are alternatives).
        hold_keys = [k for k in ("isins", "sectors", "holds") if k in t]
        if hold_keys:
            hw = []
            for isin in t.get("isins", []):
                if isin in owned:
                    n, v = owned[isin]
                    hw.append(WHY["isin"][lang].format(n=n.rstrip("."), v=_money(v, lang), p=_pct(v / total, lang)))
            for s in t.get("sectors", []):
                if s in sectors:
                    hw.append(WHY["sector"][lang].format(n=", ".join(x.rstrip(".") for x in sectors[s])))
            for h in t.get("holds", []):
                if by_class.get(h):
                    hw.append(WHY[h][lang].format(v=_money(by_class[h], lang)))
            if not hw:
                continue
            why += hw
        out.append({**item, "why": why})
    return sorted(out, key=lambda x: x["date"], reverse=True)

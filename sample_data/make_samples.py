"""
Creates the 3 FAKE sample clients. For each client: a tax notice PDF, a bank statement PDF,
and the "correct answers" in client.json (what the AI should extract).

  1. mercier  - Couple near Luxembourg. Thomas works in Luxembourg, Hélène is French-American.
  2. durand   - Retired couple in Neuilly (72 and 70). Large wealth, sold shares in 2025.
  3. martin   - Léa, 29, single, lives near Geneva and works in Switzerland.

All names, numbers and banks are invented. Numbers are simplified for a demo:
they are consistent with each other, but they are not exact French tax calculations.

Run:  python sample_data/make_samples.py
"""
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = Path(__file__).parent / "clients"


def acc(name, type_, owner, total, cash=0, opened=None, positions=()):
    return {"account_name": name, "account_type": type_, "owner": owner, "opening_date": opened,
            "total_value": total, "cash_value": cash, "positions": list(positions)}


def pos(name, cls, value, cost=None, isin=None, market=None, qty=None):
    return {"name": name, "isin": isin, "asset_class": cls, "market_value": value, "cost_basis": cost,
            "quantity": qty, "sector": None, "market": market, "exchange": None}


def prod(family, years, trades=0, knows=True):
    """One line of the investor questionnaire: product family, years invested (0 = never), operations per year."""
    return {"family": family, "knows": knows, "invested": years > 0, "years": years, "trades": trades}


def avis(**kw):
    base = dict(salaires=None, revenus_source_etrangere=None, pays_revenus_etrangers=None,
                pensions_retraites=None, revenus_capitaux_mobiliers=None, plus_values_mobilieres=None,
                revenus_fonciers=None, charges_deductibles=None, plafond_per_declarant2=None)
    base.update(kw)
    return base


CLIENTS = {
    # -----------------------------------------------------------------------
    "mercier": {
        "label": "Hélène & Thomas Mercier: cross-border couple (Luxembourg, USA)",
        "address": "12 rue des Exemples, 57100 Thionville",
        "profile": {"people": [
            {"name": "Thomas Mercier", "age": 52, "nationalities": ["FR"],
             "country_of_residence": "FR", "country_of_work": "LU",
             "kyc": {"profession": "Ingénieur dans une banque à Luxembourg", "job_status": "cdi",
                     "employer": "Banque Exemple Luxembourg (fictive)", "job_since": 2011, "id_doc": "passport", "id_expiry": "2031-04-18",
                     "address_proof": True, "tax_residence": ["FR"], "us_person": False, "pep": "no",
                     "sanctions_checked": True}},
            {"name": "Hélène Mercier", "age": 49, "nationalities": ["FR", "US"],
             "country_of_residence": "FR", "country_of_work": "FR",
             "kyc": {"profession": "Professeure d'anglais", "job_status": "civil_servant", "job_since": 2003, "id_doc": "id_card", "id_expiry": "2029-09-02",
                     "address_proof": True, "tax_residence": ["FR"], "us_person": True, "tin": "XXX-XX-4821 (fictif)",
                     "pep": "no", "sanctions_checked": True}}], "children": 2,
            "union": "marriage", "regime": "communaute", "has_will": False, "av_beneficiary": "spouse",
            "real_estate": [
                {"name": "Maison, Thionville", "kind": "main_home", "value": 620000, "owner": "Joint"},
                {"name": "Appartement loué, Metz", "kind": "rental", "value": 240000, "owner": "Joint", "rent_year": 10800}],
            "debts": [
                {"name": "Prêt maison", "kind": "mortgage", "remaining": 280000, "monthly": 1950, "end_year": 2041,
                 "rate": 0.014, "property": "Maison, Thionville", "owner": "Joint"},
                {"name": "Prêt appartement", "kind": "mortgage", "remaining": 160000, "monthly": 1100, "end_year": 2039,
                 "rate": 0.031, "property": "Appartement loué, Metz", "owner": "Joint"}],
            "budget": {"income_month": 9400, "spending_month": 5600},
            "risk": {"education": 1, "finance_job": True,
                     "products": [prod("savings", 3), prod("fonds_euros", 3), prod("bonds", 0, knows=True),
                                  prod("shares", 3, 1), prod("funds", 3, 1)],
                     "quiz": [True, False, True, True, False, True, True, True, False, True, True, False,
                              None, None, None, None, None, None],
                     "income_stability": 2, "dependents": 2, "big_expense": 2, "wealth_share": 2, "other_holdings": False,
                     "goals": [{"kind": "retirement", "horizon": 12, "amount": 200000},
                               {"kind": "transmit", "horizon": 20}],
                     "liquidity": 1, "horizon": 3, "reaction": 2, "choice": 1, "loss": 2, "objective": 2,
                     "esg": 1, "esg_taxonomy": 1, "esg_sfdr": 2, "esg_pai": ["climate"], "date": "2026-11-30"},
            "onboarding": {"purpose": ["retirement", "tax", "transmit"], "wealth_origin": ["salary", "real_estate"],
                           "funds_origin": "Épargne sur salaires (Luxembourg)", "funds_amount": 60000,
                           "funds_proof": False, "date": "2026-11-30"},
            "retirement_age": 64, "pension_month": 5200, "target_month": 7500,
            "actions": [{"text": "Envoyer la liste des pièces pour ouvrir le PER", "due": "2026-12-18"}]},
        "avis": avis(
            declarants="MERCIER Thomas et MERCIER Hélène", annee_revenus=2025, situation_famille="marie_pacse",
            nombre_parts=3.0, salaires=62000, revenus_source_etrangere=98000, pays_revenus_etrangers="LU",
            revenus_capitaux_mobiliers=5400, plus_values_mobilieres=3200, revenu_brut_global=None,
            charges_deductibles=4000, revenu_imposable=None, revenu_fiscal_reference=None,
            impot_net=None, prelevements_sociaux=None, plafond_per_declarant1=9800,
            plafond_per_declarant2=14200),
        "statement": {"bank_name": "Banque Exemple (fictional)", "client_names": "M. et Mme Thomas et Hélène MERCIER",
                      "statement_date": "2026-11-30", "grand_total": 378950, "accounts": [
            acc("Compte courant joint", "compte_courant", "Joint", 18500, 18500),
            acc("Livret A", "livret", "Hélène Mercier", 22950, 22950),
            acc("Compte-titres joint", "compte_titres", "Joint", 181500, 3600, "2016-05-02", [
                pos("TotalEnergies SE", "equity", 52000, 38000, "FR0000120271", qty=640),
                pos("Air Liquide", "equity", 21400, 15900, "FR0000120073", qty=120),
                pos("ETF MSCI World (fictional fund)", "fund", 96300, 71000, market="WORLD"),
                pos("Apple Inc.", "equity", 8200, 5100, "US0378331005", qty=35)]),
            acc("Assurance-vie Horizon", "assurance_vie", "Hélène Mercier", 125000, 0, "2014-03-12", [
                pos("Fonds euros", "fonds_euros", 85000), pos("UC Actions Monde (fictional fund)", "fund", 40000, market="WORLD")]),
            acc("PER Individuel", "per", "Hélène Mercier", 31000, 0, "2023-01-10", [
                pos("Gestion pilotée Équilibre (fictional)", "fund", 31000, market="WORLD")])]},
    },
    # -----------------------------------------------------------------------
    "durand": {
        "label": "Bernard & Monique Durand: retired couple, large wealth (Belgium link)",
        "address": "8 avenue des Exemples, 92200 Neuilly-sur-Seine",
        "profile": {"people": [
            {"name": "Bernard Durand", "age": 72, "nationalities": ["FR"],
             "country_of_residence": "FR", "country_of_work": None,
             "kyc": {"profession": "Retraité, ancien chirurgien", "job_status": "retired", "id_doc": "id_card", "id_expiry": "2030-01-15",
                     "address_proof": True, "tax_residence": ["FR"], "us_person": False, "pep": "family",
                     "sanctions_checked": True}},
            {"name": "Monique Durand", "age": 70, "nationalities": ["FR", "BE"],
             "country_of_residence": "FR", "country_of_work": None,
             "kyc": {"profession": "Retraitée, ancienne pharmacienne", "job_status": "retired", "id_doc": "passport", "id_expiry": "2028-06-30",
                     "address_proof": True, "tax_residence": ["FR"], "us_person": False, "pep": "family",
                     "sanctions_checked": True}}], "children": 3,
            "union": "marriage", "regime": "communaute", "has_will": False, "av_beneficiary": "children",
            "real_estate": [
                {"name": "Appartement, Neuilly", "kind": "main_home", "value": 1400000, "owner": "Joint"},
                {"name": "Maison de vacances, Knokke (BE)", "kind": "second_home", "value": 520000, "owner": "Joint"},
                {"name": "SCPI Rendement (fictional)", "kind": "scpi", "value": 300000, "owner": "Bernard Durand",
                 "rent_year": 13500}],
            "debts": [],
            "budget": {"income_month": 10200, "spending_month": 7800},
            "risk": {"education": 1, "products": [prod("savings", 3), prod("fonds_euros", 3), prod("bonds", 3),
                                                   prod("shares", 3, 1), prod("funds", 3)],
                     "quiz": [True, False, True, True, False, False, True, True, False, True, True, True,
                              None, None, None, None, None, None],
                     "income_stability": 2, "dependents": 0, "big_expense": 0, "wealth_share": 2, "other_holdings": True,
                     "goals": [{"kind": "income", "horizon": 5, "amount": 300000},
                               {"kind": "transmit", "horizon": 15, "amount": 600000}],
                     "liquidity": 1, "horizon": 1, "reaction": 1, "choice": 1, "loss": 1, "objective": 1,
                     "esg": 0, "date": "2026-11-30"},
            "dernier_vivant": True,
            "businesses": [{"name": "Clinique Exemple (fictive)", "legal_form": "SAS", "share": 0.35, "value": 900000,
                            "owner": "Bernard Durand", "runs_it": False, "dutreil": False}],
            "av_after_70": {"Bernard Durand": 100000},
            "gifts": [{"year": 2018, "to": "each_child", "amount": 50000, "giver": "Joint"}],
            "onboarding": {"purpose": ["income", "transmit"], "wealth_origin": ["salary", "business", "inheritance"],
                           "funds_origin": "Vente d'actions LVMH en 2025", "funds_amount": 400000,
                           "funds_proof": True, "date": "2026-11-30"},
            "retirement_age": 62, "pension_month": 8000, "target_month": 9500},
        "avis": avis(
            declarants="DURAND Bernard et DURAND Monique", annee_revenus=2025, situation_famille="marie_pacse",
            nombre_parts=2.0, pensions_retraites=96000, revenus_capitaux_mobiliers=48000,
            plus_values_mobilieres=420000, revenus_fonciers=11800, revenu_brut_global=None,
            charges_deductibles=0, revenu_imposable=None, revenu_fiscal_reference=None,
            impot_net=None, prelevements_sociaux=None, plafond_per_declarant1=4637,
            plafond_per_declarant2=4637),
        "statement": {"bank_name": "Banque Exemple Privée (fictional)", "client_names": "M. et Mme Bernard et Monique DURAND",
                      "statement_date": "2026-11-30", "grand_total": 1533950, "accounts": [
            acc("Compte courant joint", "compte_courant", "Joint", 64000, 64000),
            acc("Livret A", "livret", "Monique Durand", 22950, 22950),
            acc("LDDS", "livret", "Bernard Durand", 12000, 12000),
            acc("Compte-titres joint", "compte_titres", "Joint", 595000, 40000, "1995-09-15", [
                pos("LVMH", "equity", 310000, 120000, "FR0000121014", qty=780),
                pos("Sanofi", "equity", 95000, 80000, "FR0000120578", qty=1050),
                pos("Fonds obligataire euro (fictional fund)", "bond", 150000, 148000, market="EU")]),
            acc("Assurance-vie Patrimoine", "assurance_vie", "Bernard Durand", 700000, 0, "1998-06-01", [
                pos("Fonds euros", "fonds_euros", 520000), pos("UC Europe (fictional fund)", "fund", 180000, market="EU")]),
            acc("PEA", "pea", "Monique Durand", 140000, 0, "2005-02-10", [
                pos("ETF Europe (fictional fund)", "fund", 140000, 90000, market="EU")])]},
    },
    # -----------------------------------------------------------------------
    "martin": {
        "label": "Léa Martin: young professional working in Geneva (Switzerland)",
        "address": "3 rue des Exemples, 74100 Annemasse",
        "profile": {"people": [
            {"name": "Léa Martin", "age": 29, "nationalities": ["FR"],
             "country_of_residence": "FR", "country_of_work": "CH",
             "kyc": {"profession": "Analyste financière à Genève", "job_status": "cdd", "employer": "Banque Exemple Genève (fictive)",
                     "job_since": 2025, "id_doc": "id_card", "id_expiry": "2033-05-11",
                     "tax_residence": ["FR"], "us_person": False}}], "children": 0,
            "union": "single", "parents_alive": 2, "siblings": 1,
            "onboarding": {"purpose": ["growth", "home"], "wealth_origin": ["salary"]}, "budget": {"income_month": 5200, "spending_month": 3300},
            "risk": {"horizon": 3, "knowledge": 1, "experience": 1, "reaction": 3, "loss": 2, "objective": 3,
                     "esg": 2, "date": "2026-11-30"},
            "retirement_age": 64, "pension_month": 2900, "target_month": 4200},
        "avis": avis(
            declarants="MARTIN Léa", annee_revenus=2025, situation_famille="celibataire", nombre_parts=1.0,
            revenus_source_etrangere=84000, pays_revenus_etrangers="CH", revenus_capitaux_mobiliers=300,
            revenu_brut_global=None, charges_deductibles=0, revenu_imposable=None,
            revenu_fiscal_reference=None, impot_net=None, prelevements_sociaux=None,
            plafond_per_declarant1=7560),
        "statement": {"bank_name": "Banque Exemple (fictional)", "client_names": "Mme Léa MARTIN",
                      "statement_date": "2026-11-30", "grand_total": 53750, "accounts": [
            acc("Compte courant", "compte_courant", "Léa Martin", 9800, 9800),
            acc("Livret A", "livret", "Léa Martin", 22950, 22950),
            acc("LDDS", "livret", "Léa Martin", 12000, 12000),
            acc("Compte-titres", "compte_titres", "Léa Martin", 9000, 500, "2024-09-01", [
                pos("ETF MSCI World (fictional fund)", "fund", 8500, 7600, market="WORLD")])]},
    },
}


# ---------------------------------------------------------------------------
# PDF writing
# ---------------------------------------------------------------------------
def eur(x: float) -> str:
    return f"{x:,.0f}".replace(",", " ") + " €"


class Page:
    def __init__(self, path):
        self.c = canvas.Canvas(str(path), pagesize=A4)
        self.y = 800

    def title(self, text, size=14):
        self.c.setFont("Helvetica-Bold", size)
        self.c.drawString(50, self.y, text)
        self.y -= 22

    def row(self, label, value=None, bold=False):
        self.c.setFont("Helvetica-Bold" if bold else "Helvetica", 10)
        self.c.drawString(50, self.y, label)
        if value is not None:
            self.c.drawRightString(540, self.y, value)
        self.y -= 16

    def gap(self, n=10):
        self.y -= n

    def save(self):
        self.c.setFont("Helvetica-Bold", 9)
        self.c.setFillGray(0.5)
        self.c.drawString(50, 20, "SPECIMEN FICTIF - document inventé pour une démonstration, aucune valeur officielle")
        self.c.save()


SITUATION = {"marie_pacse": "Marié(e)s / Pacsé(e)s", "celibataire": "Célibataire", "divorce": "Divorcé(e)", "veuf": "Veuf(ve)"}
COUNTRY_FR = {"LU": "Luxembourg", "CH": "Suisse"}


def make_avis(client, path):
    a = client["avis"]
    p = Page(path)
    p.title(f"AVIS D'IMPÔT {a['annee_revenus'] + 1} SUR LES REVENUS DE L'ANNÉE {a['annee_revenus']}")
    p.row("Exemple de document - données fictives")
    p.gap(14)
    p.row("Déclarant(s) :", a["declarants"])
    p.row("Adresse :", client["address"])
    p.row("Situation de famille :", SITUATION[a["situation_famille"]])
    p.row("Nombre de parts :", f"{a['nombre_parts']:.2f}".replace(".", ","))
    p.gap()
    p.row("DÉTAIL DES REVENUS", bold=True)
    lines = [
        ("salaires", "Salaires, traitements (déclarés en France)"),
        ("revenus_source_etrangere", "Revenus de source étrangère ouvrant droit à crédit d'impôt"
         + (f" ({COUNTRY_FR.get(a['pays_revenus_etrangers'], a['pays_revenus_etrangers'])})" if a["pays_revenus_etrangers"] else "")),
        ("pensions_retraites", "Pensions, retraites, rentes"),
        ("revenus_capitaux_mobiliers", "Revenus de capitaux mobiliers (soumis au PFU)"),
        ("plus_values_mobilieres", "Plus-values de cession de valeurs mobilières"),
        ("revenus_fonciers", "Revenus fonciers nets"),
    ]
    for key, label in lines:
        if a.get(key):
            p.row(label, eur(a[key]))
    p.gap(6)
    p.row("Revenu brut global", eur(a["revenu_brut_global"]))
    p.row("Charges déductibles (dont versements PER)", eur(a["charges_deductibles"] or 0))
    p.row("Revenu net imposable", eur(a["revenu_imposable"]), bold=True)
    p.gap()
    p.row("CALCUL DE L'IMPÔT", bold=True)
    p.row("Impôt sur le revenu net", eur(a["impot_net"]))
    p.row("Prélèvements sociaux", eur(a["prelevements_sociaux"]))
    p.gap()
    p.row("Revenu fiscal de référence", eur(a["revenu_fiscal_reference"]), bold=True)
    p.gap(20)
    p.row("PLAFOND ÉPARGNE RETRAITE (montant disponible pour les versements de 2026)", bold=True)
    names = [x["name"].split()[0] for x in client["profile"]["people"]]
    p.row(f"Déclarant 1 - {names[0]}", eur(a["plafond_per_declarant1"]))
    if a.get("plafond_per_declarant2"):
        p.row(f"Déclarant 2 - {names[1]}", eur(a["plafond_per_declarant2"]))
    p.save()


def make_statement(client, path):
    s = client["statement"]
    p = Page(path)
    p.title(f"{s['bank_name'].upper()} - Relevé de patrimoine")
    p.row(f"Client : {s['client_names']}    Arrêté au : 30/11/2026")
    p.gap(14)
    for a in s["accounts"]:
        title = a["account_name"] + f"  (titulaire : {a['owner']}"
        title += f", ouvert le {a['opening_date']})" if a["opening_date"] else ")"
        p.row(title, eur(a["total_value"]), bold=True)
        for x in a["positions"]:
            label = "   " + x["name"] + (f"  [{x['isin']}]" if x["isin"] else "")
            if x.get("quantity"):
                label += f"   {x['quantity']:g} titres"
            if x["cost_basis"]:
                label += f"   prix de revient {eur(x['cost_basis'])}"
            p.row(label, eur(x["market_value"]))
        if a["positions"] and a["cash_value"]:
            p.row("   Liquidités du compte", eur(a["cash_value"]))
        p.gap(8)
    p.gap()
    p.row("TOTAL DU PATRIMOINE", eur(s["grand_total"]), bold=True)
    p.save()


def fill_avis(client):
    """The totals of the sample tax notice come from the app's own tax engine (engine/incometax.py),
    so the notice, the step-by-step tab and every other screen show the same numbers."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from engine.incometax import compute
    from engine.schema import ClientFile
    a = client["avis"]
    for k in ("revenu_brut_global", "revenu_imposable", "revenu_fiscal_reference", "impot_net", "prelevements_sociaux"):
        a[k] = 0
    c = ClientFile(**{k: client[k] for k in ("profile", "avis", "statement")})
    r = compute(c)
    if c.profile.tax.rent_gross is not None:
        a["revenus_fonciers"] = round(r["rent"]["net"]) or None
    a["revenu_brut_global"] = round(r["rbg"])
    a["charges_deductibles"] = round(r["charges"])
    a["revenu_imposable"] = round(r["rni"])
    a["revenu_fiscal_reference"] = round(r["rni"] + r["rcm"] + r["gains"])
    a["impot_net"] = round(r["total"])
    a["prelevements_sociaux"] = round(r["ps_capital"] + r["ps_rent"])


# Income tax details that the notice does not show (typed by the advisor). Fictional.
TAX = {
    "mercier": {"dependants": 1,
                "adult_children": [{"age": 19, "student": True, "income": 2400, "support": 0}],
                "work": {"Hélène Mercier": {"salary": 62000, "km": 14400, "cv": 5, "meals": 900}},
                "rent_gross": 10800, "rent_costs": 1600, "rent_interest": 3100,
                "home_help": 4800, "school": {"lycee": 1}, "gifts_66": 600},
    "durand": {"dependants": 0, "home_help": 9000, "gifts_66": 5000, "gifts_75": 1500},
    "martin": {},
}

# Shares bought in the past (track record). Fictional purchases of real listed companies.
PURCHASES = {
    "mercier": [{"symbol": "NVDA", "name": "Nvidia", "date": "2011-03-14", "quantity": 15, "wrapper": "cto"},
                {"symbol": "AAPL", "name": "Apple", "date": "2012-09-20", "quantity": 10, "wrapper": "cto"},
                {"symbol": "MC.PA", "name": "LVMH", "date": "2015-06-01", "quantity": 20, "wrapper": "pea"},
                {"symbol": "TTE.PA", "name": "TotalEnergies", "date": "2016-02-10", "quantity": 40, "wrapper": "pea"}],
    "durand": [{"symbol": "AI.PA", "name": "Air Liquide", "date": "2008-10-15", "quantity": 120, "wrapper": "cto"},
               {"symbol": "MC.PA", "name": "LVMH", "date": "2009-03-10", "quantity": 60, "wrapper": "cto"}],
    "martin": [],
}

if __name__ == "__main__":
    for cid, client in CLIENTS.items():
        client["profile"]["tax"] = TAX[cid]
        client["profile"]["purchases"] = PURCHASES[cid]
        fill_avis(client)
        folder = OUT / cid
        folder.mkdir(parents=True, exist_ok=True)
        make_avis(client, folder / "avis_impot.pdf")
        make_statement(client, folder / "statement.pdf")
        data = {k: client[k] for k in ("label", "profile", "avis", "statement")}
        (folder / "client.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
        print("Created", folder)

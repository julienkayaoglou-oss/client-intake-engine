"""
Creates the FAKE sample client: two PDFs + the "correct answers" in JSON.

Client: Hélène and Thomas Mercier (fictional), living in Thionville, France.
- Thomas works in Luxembourg (cross-border worker).
- Hélène is French and American (dual nationality).
- 2 children.

All names, numbers and the bank are invented. Numbers are simplified for a demo:
they are consistent with each other, but this is not an exact French tax calculation.

Run:  python sample_data/make_samples.py
"""
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HERE = Path(__file__).parent


def eur(x: float) -> str:
    """French money format: 140 000 €"""
    return f"{x:,.0f}".replace(",", " ") + " €"


# ---------------------------------------------------------------------------
# The correct answers (what the AI should extract)
# ---------------------------------------------------------------------------
AVIS = {
    "declarants": "MERCIER Thomas et MERCIER Hélène",
    "annee_revenus": 2025,
    "situation_famille": "marie_pacse",
    "nombre_parts": 3.0,
    "salaires": 62000,
    "revenus_source_etrangere": 98000,
    "pays_revenus_etrangers": "LU",
    "revenus_capitaux_mobiliers": 5400,
    "plus_values_mobilieres": 3200,
    "revenus_fonciers": None,
    "revenu_brut_global": 144000,
    "charges_deductibles": 4000,
    "revenu_imposable": 140000,
    "revenu_fiscal_reference": 152600,
    "impot_net": 10631,
    "prelevements_sociaux": 1479,
    "plafond_per_declarant1": 9800,
    "plafond_per_declarant2": 14200,
}

STATEMENT = {
    "bank_name": "Banque Exemple (fictional)",
    "client_names": "M. et Mme Thomas et Hélène MERCIER",
    "statement_date": "2026-11-30",
    "accounts": [
        {"account_name": "Compte courant joint", "account_type": "compte_courant", "owner": "Joint",
         "opening_date": None, "total_value": 18500, "cash_value": 18500, "positions": []},
        {"account_name": "Livret A", "account_type": "livret", "owner": "Hélène Mercier",
         "opening_date": None, "total_value": 22950, "cash_value": 22950, "positions": []},
        {"account_name": "Compte-titres joint", "account_type": "compte_titres", "owner": "Joint",
         "opening_date": "2016-05-02", "total_value": 181500, "cash_value": 3600, "positions": [
             {"name": "TotalEnergies SE", "isin": "FR0000120271", "asset_class": "equity",
              "market_value": 52000, "cost_basis": 38000},
             {"name": "Air Liquide", "isin": "FR0000120073", "asset_class": "equity",
              "market_value": 21400, "cost_basis": 15900},
             {"name": "ETF MSCI World (fictional fund)", "isin": None, "asset_class": "fund",
              "market_value": 96300, "cost_basis": 71000},
             {"name": "Kering", "isin": "FR0000121485", "asset_class": "equity",
              "market_value": 8200, "cost_basis": 19500},
         ]},
        {"account_name": "Assurance-vie Horizon", "account_type": "assurance_vie", "owner": "Hélène Mercier",
         "opening_date": "2014-03-12", "total_value": 125000, "cash_value": 0, "positions": [
             {"name": "Fonds euros", "isin": None, "asset_class": "fonds_euros",
              "market_value": 85000, "cost_basis": None},
             {"name": "UC Actions Monde (fictional fund)", "isin": None, "asset_class": "fund",
              "market_value": 40000, "cost_basis": None},
         ]},
        {"account_name": "PER Individuel", "account_type": "per", "owner": "Hélène Mercier",
         "opening_date": "2023-01-10", "total_value": 31000, "cash_value": 0, "positions": [
             {"name": "Gestion pilotée Équilibre (fictional)", "isin": None, "asset_class": "fund",
              "market_value": 31000, "cost_basis": None},
         ]},
    ],
    "grand_total": 378950,
}

PROFILE = {
    "people": [
        {"name": "Thomas Mercier", "age": 52, "nationalities": ["FR"],
         "country_of_residence": "FR", "country_of_work": "LU"},
        {"name": "Hélène Mercier", "age": 49, "nationalities": ["FR", "US"],
         "country_of_residence": "FR", "country_of_work": "FR"},
    ],
    "children": 2,
}


# ---------------------------------------------------------------------------
# PDF writing helpers
# ---------------------------------------------------------------------------
def line(c, y, label, value="", x_val=420, bold=False):
    c.setFont("Helvetica-Bold" if bold else "Helvetica", 10)
    c.drawString(50, y, label)
    c.drawRightString(540, y, value) if value else None
    return y - 16


def specimen(c):
    c.setFont("Helvetica-Bold", 9)
    c.setFillGray(0.5)
    c.drawString(50, 20, "SPECIMEN FICTIF - document inventé pour une démonstration, aucune valeur officielle")
    c.setFillGray(0)


def make_avis(path: Path):
    a = AVIS
    c = canvas.Canvas(str(path), pagesize=A4)
    y = 800
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "AVIS D'IMPÔT 2026 SUR LES REVENUS DE L'ANNÉE 2025")
    y -= 22
    c.setFont("Helvetica", 10)
    c.drawString(50, y, "Exemple de document - données fictives")
    y -= 30
    y = line(c, y, "Déclarant(s) :", a["declarants"])
    y = line(c, y, "Adresse :", "12 rue des Exemples, 57100 Thionville")
    y = line(c, y, "Situation de famille :", "Marié(e)s")
    y = line(c, y, "Nombre de parts :", "3,00")
    y -= 10
    y = line(c, y, "DÉTAIL DES REVENUS", bold=True)
    y = line(c, y, "Salaires, traitements (déclarés en France)", eur(a["salaires"]))
    y = line(c, y, "Revenus de source étrangère ouvrant droit à crédit d'impôt (Luxembourg)",
             eur(a["revenus_source_etrangere"]))
    y = line(c, y, "Revenus de capitaux mobiliers (soumis au PFU)", eur(a["revenus_capitaux_mobiliers"]))
    y = line(c, y, "Plus-values de cession de valeurs mobilières", eur(a["plus_values_mobilieres"]))
    y -= 6
    y = line(c, y, "Revenu brut global", eur(a["revenu_brut_global"]))
    y = line(c, y, "Charges déductibles (dont versements PER)", eur(a["charges_deductibles"]))
    y = line(c, y, "Revenu net imposable", eur(a["revenu_imposable"]), bold=True)
    y -= 10
    y = line(c, y, "CALCUL DE L'IMPÔT", bold=True)
    y = line(c, y, "Impôt sur le revenu net", eur(a["impot_net"]))
    y = line(c, y, "Prélèvements sociaux", eur(a["prelevements_sociaux"]))
    y -= 10
    y = line(c, y, "Revenu fiscal de référence", eur(a["revenu_fiscal_reference"]), bold=True)
    y -= 20
    y = line(c, y, "PLAFOND ÉPARGNE RETRAITE (montant disponible pour les versements de 2026)", bold=True)
    y = line(c, y, "Déclarant 1 - Thomas", eur(a["plafond_per_declarant1"]))
    y = line(c, y, "Déclarant 2 - Hélène", eur(a["plafond_per_declarant2"]))
    specimen(c)
    c.save()


def make_statement(path: Path):
    s = STATEMENT
    c = canvas.Canvas(str(path), pagesize=A4)
    y = 800
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "BANQUE EXEMPLE - Relevé de patrimoine (fictif)")
    y -= 20
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Client : {s['client_names']}    Arrêté au : 30/11/2026")
    y -= 30
    for acc in s["accounts"]:
        title = acc["account_name"] + f"  (titulaire : {acc['owner']}"
        title += f", ouvert le {acc['opening_date']})" if acc["opening_date"] else ")"
        y = line(c, y, title, eur(acc["total_value"]), bold=True)
        for p in acc["positions"]:
            label = "   " + p["name"] + (f"  [{p['isin']}]" if p["isin"] else "")
            if p["cost_basis"]:
                label += f"   prix de revient {eur(p['cost_basis'])}"
            y = line(c, y, label, eur(p["market_value"]))
        if acc["positions"] and acc["cash_value"]:
            y = line(c, y, "   Liquidités du compte", eur(acc["cash_value"]))
        y -= 8
    y -= 10
    y = line(c, y, "TOTAL DU PATRIMOINE", eur(s["grand_total"]), bold=True)
    specimen(c)
    c.save()


if __name__ == "__main__":
    make_avis(HERE / "sample_avis_impot.pdf")
    make_statement(HERE / "sample_statement.pdf")
    (HERE / "sample_client.json").write_text(json.dumps(
        {"profile": PROFILE, "avis": AVIS, "statement": STATEMENT}, indent=2, ensure_ascii=False))
    print("Created sample_avis_impot.pdf, sample_statement.pdf and sample_client.json")

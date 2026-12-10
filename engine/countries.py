"""
THE COUNTRY TABLE: what an advisor must know when a client is linked to another country.

A client is "linked" to a country if they are a citizen of it, live there, or work there.
The "international client" rule (rules.py) looks up each linked country here.

To add a country: copy one block, fill in the points (in English, French and German),
and add a source for each point. A country with status "to_research" is known but not
filled yet: the engine tells the advisor "check this manually" instead of inventing anything.
"""

COUNTRIES = {
    "LU": {
        "name": "Luxembourg",
        "status": "ready",
        "points": [
            {
                "text": {
                    "en": "Salary for work done in Luxembourg is taxed in Luxembourg under the France-Luxembourg tax treaty. It is still declared in France, with a tax credit so it is not taxed twice.",
                    "fr": "Le salaire d'un travail effectué au Luxembourg est imposé au Luxembourg (convention fiscale France-Luxembourg). Il est aussi déclaré en France, avec un crédit d'impôt pour éviter la double imposition.",
                    "de": "Lohn für Arbeit in Luxemburg wird nach dem Doppelbesteuerungsabkommen Frankreich-Luxemburg in Luxemburg besteuert. Er wird trotzdem in Frankreich erklärt, mit einer Steuergutschrift gegen Doppelbesteuerung.",
                },
                "source": "France-Luxembourg tax treaty (impots.gouv.fr)",
                "url": "https://www.impots.gouv.fr/luxembourg",
            },
            {
                "text": {
                    "en": "Cross-border workers may work a limited number of days outside Luxembourg (34-day threshold agreement) before part of the salary becomes taxable in France. Ask how many days they work from home.",
                    "fr": "Les frontaliers peuvent travailler un nombre limité de jours hors du Luxembourg (seuil de 34 jours) avant qu'une partie du salaire devienne imposable en France. Demander le nombre de jours de télétravail.",
                    "de": "Grenzgänger dürfen nur eine begrenzte Zahl von Tagen außerhalb Luxemburgs arbeiten (34-Tage-Schwelle), bevor ein Teil des Lohns in Frankreich steuerpflichtig wird. Nach den Homeoffice-Tagen fragen.",
                },
                "source": "France-Luxembourg agreement on the 34-day threshold (impots.gouv.fr)",
                "url": "https://www.impots.gouv.fr/luxembourg",
            },
            {
                "text": {
                    "en": "If taxed in Luxembourg: private pension savings (art. 111bis LIR) are deductible up to €4,500 per person per year from tax year 2026 (was €3,200).",
                    "fr": "En cas d'imposition au Luxembourg : la prévoyance-vieillesse (art. 111bis LIR) est déductible jusqu'à 4 500 € par personne et par an à partir de 2026 (contre 3 200 €).",
                    "de": "Bei Besteuerung in Luxemburg: private Altersvorsorge (Art. 111bis LIR) ist ab dem Steuerjahr 2026 bis 4.500 € pro Person und Jahr abziehbar (vorher 3.200 €).",
                },
                "source": "Administration des contributions directes (Luxembourg)",
                "url": "https://impotsdirects.public.lu/fr/az/p/prevoyance_vieillesse.html",
            },
            {
                "text": {
                    "en": "Context: about 131,300 French residents work in Luxembourg (2026).",
                    "fr": "Contexte : environ 131 300 résidents français travaillent au Luxembourg (2026).",
                    "de": "Kontext: Rund 131.300 Einwohner Frankreichs arbeiten in Luxemburg (2026).",
                },
                "source": "Observatoire territorial transfrontalier, via lesfrontaliers.lu (30 Sep 2026)",
                "url": "https://www.lesfrontaliers.lu/emploi/le-nombre-de-frontaliers-francais-en-hausse-de-3-7-par-rapport-a-2025/",
            },
        ],
        "questions": {
            "en": ["How many days per year do you work outside Luxembourg?", "Do you have pension savings in Luxembourg?"],
            "fr": ["Combien de jours par an travaillez-vous hors du Luxembourg ?", "Avez-vous une épargne retraite au Luxembourg ?"],
            "de": ["Wie viele Tage pro Jahr arbeiten Sie außerhalb Luxemburgs?", "Haben Sie Altersvorsorge in Luxemburg?"],
        },
    },
    "US": {
        "name": "United States",
        "status": "ready",
        "points": [
            {
                "text": {
                    "en": "US citizens are taxed by the US on their worldwide income, even when they live in France, and must file a US tax return every year.",
                    "fr": "Les citoyens américains sont imposés par les États-Unis sur leurs revenus mondiaux, même s'ils vivent en France, et doivent déposer une déclaration américaine chaque année.",
                    "de": "US-Bürger werden von den USA auf ihr weltweites Einkommen besteuert, auch wenn sie in Frankreich leben, und müssen jedes Jahr eine US-Steuererklärung abgeben.",
                },
                "source": "IRS: U.S. citizens and resident aliens abroad",
                "url": "https://www.irs.gov/individuals/international-taxpayers/us-citizens-and-resident-aliens-abroad",
            },
            {
                "text": {
                    "en": "Foreign bank accounts above a threshold must be reported to the US (FBAR, FinCEN Form 114). European banks also report accounts of US persons to the US (FATCA). Check the bank's internal policy for US clients before opening accounts.",
                    "fr": "Les comptes bancaires étrangers au-delà d'un seuil doivent être déclarés aux États-Unis (FBAR, formulaire FinCEN 114). Les banques européennes déclarent aussi les comptes des « US persons » (FATCA). Vérifier la politique interne de la banque pour les clients américains.",
                    "de": "Ausländische Bankkonten über einem Schwellenwert müssen den USA gemeldet werden (FBAR, FinCEN Form 114). Europäische Banken melden Konten von US-Personen ebenfalls (FATCA). Interne Bankrichtlinie für US-Kunden prüfen.",
                },
                "source": "IRS: U.S. citizens and resident aliens abroad (FBAR, FATCA)",
                "url": "https://www.irs.gov/individuals/international-taxpayers/us-citizens-and-resident-aliens-abroad",
            },
            {
                "text": {
                    "en": "Before suggesting French products (PEA, assurance-vie, funds), ask a US tax specialist: a product that saves tax in France may not save tax in the US.",
                    "fr": "Avant de proposer des produits français (PEA, assurance-vie, fonds), consulter un fiscaliste américain : un produit avantageux en France peut ne pas l'être aux États-Unis.",
                    "de": "Vor französischen Produkten (PEA, Assurance-vie, Fonds) einen US-Steuerexperten fragen: Was in Frankreich Steuern spart, spart in den USA möglicherweise keine.",
                },
                "source": "Advisor caution (our policy)",
                "url": "",
            },
        ],
        "questions": {
            "en": ["Are you a US citizen or green card holder?", "Do you file a US tax return every year?"],
            "fr": ["Êtes-vous citoyen américain ou titulaire d'une green card ?", "Déposez-vous une déclaration fiscale américaine chaque année ?"],
            "de": ["Sind Sie US-Bürger oder Green-Card-Inhaber?", "Geben Sie jedes Jahr eine US-Steuererklärung ab?"],
        },
    },
    # Phase 2: countries we will research and fill in one by one.
    "CH": {"name": "Switzerland", "status": "to_research"},
    "BE": {"name": "Belgium", "status": "to_research"},
    "DE": {"name": "Germany", "status": "to_research"},
    "IT": {"name": "Italy", "status": "to_research"},
    "ES": {"name": "Spain", "status": "to_research"},
    "NL": {"name": "Netherlands", "status": "to_research"},
    "LI": {"name": "Liechtenstein", "status": "to_research"},
    "CA": {"name": "Canada", "status": "to_research"},
}

# Country codes shown in the client form (France first).
COUNTRY_CHOICES = ["FR"] + sorted(COUNTRIES) + ["Other"]

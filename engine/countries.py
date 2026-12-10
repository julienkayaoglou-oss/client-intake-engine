"""
THE COUNTRY TABLE: what an advisor must know when a client is linked to another country.

A client is "linked" to a country if they are a citizen of it, live there, or work there.
The "international client" rule (rules.py) looks up each linked country here.

To add a country: copy one block, fill in the points, and add a source for each point.
A country with status "to_research" is known but not filled yet: the engine
tells the advisor "check this manually" instead of inventing anything.
"""

COUNTRIES = {
    "LU": {
        "name": "Luxembourg",
        "status": "ready",
        "points": [
            {
                "text": "Salary for work done in Luxembourg is taxed in Luxembourg under the France-Luxembourg "
                        "tax treaty. It is still declared in France, with a tax credit so it is not taxed twice.",
                "source": "France-Luxembourg tax treaty (impots.gouv.fr)",
                "url": "https://www.impots.gouv.fr/luxembourg",
            },
            {
                "text": "Cross-border workers may work a limited number of days outside Luxembourg "
                        "(34-day threshold agreement) before part of the salary becomes taxable in France. "
                        "Ask how many days they work from home.",
                "source": "Accord France-Luxembourg on the 34-day threshold (impots.gouv.fr)",
                "url": "https://www.impots.gouv.fr/luxembourg",
            },
            {
                "text": "If taxed in Luxembourg: private pension savings (art. 111bis LIR) are deductible "
                        "up to €4,500 per person per year from tax year 2026 (was €3,200).",
                "source": "Administration des contributions directes (Luxembourg)",
                "url": "https://impotsdirects.public.lu/fr/az/p/prevoyance_vieillesse.html",
            },
            {
                "text": "Context: about 131,300 French residents work in Luxembourg (2026).",
                "source": "Observatoire territorial transfrontalier, via lesfrontaliers.lu (30 Sep 2026)",
                "url": "https://www.lesfrontaliers.lu/emploi/le-nombre-de-frontaliers-francais-en-hausse-de-3-7-par-rapport-a-2025/",
            },
        ],
        "questions": [
            "How many days per year do you work outside Luxembourg?",
            "Do you have pension savings in Luxembourg?",
        ],
    },
    "US": {
        "name": "United States",
        "status": "ready",
        "points": [
            {
                "text": "US citizens are taxed by the US on their worldwide income, even when they live in France, "
                        "and must file a US tax return every year.",
                "source": "IRS: U.S. citizens and resident aliens abroad",
                "url": "https://www.irs.gov/individuals/international-taxpayers/us-citizens-and-resident-aliens-abroad",
            },
            {
                "text": "Foreign bank accounts above a threshold must be reported to the US (FBAR, FinCEN Form 114). "
                        "European banks also report accounts of US persons to the US (FATCA). "
                        "Check the bank's internal policy for US clients before opening accounts.",
                "source": "IRS: U.S. citizens and resident aliens abroad (FBAR, FATCA)",
                "url": "https://www.irs.gov/individuals/international-taxpayers/us-citizens-and-resident-aliens-abroad",
            },
            {
                "text": "Before suggesting French products (PEA, assurance-vie, funds), ask a US tax specialist: "
                        "a product that saves tax in France may not save tax in the US.",
                "source": "Advisor caution (our policy)",
                "url": "",
            },
        ],
        "questions": [
            "Are you a US citizen or green card holder?",
            "Do you file a US tax return every year?",
        ],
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

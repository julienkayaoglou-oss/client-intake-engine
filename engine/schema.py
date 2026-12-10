"""
THE FIXED FORMS (schemas).

A schema is like a paper form with labeled boxes. The AI must fill in exactly these
boxes, nothing else. If a box is not on the document, the AI leaves it empty (None).
It never guesses.

There are 3 forms:
  1. AvisImpot  -> filled by the AI from the French tax notice
  2. Statement  -> filled by the AI from the bank / portfolio statement
  3. ClientProfile -> filled by the ADVISOR in the dashboard (age, nationality...),
                      because these facts are not on the documents.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. French tax notice (avis d'impôt sur le revenu)
# ---------------------------------------------------------------------------
class AvisImpot(BaseModel):
    declarants: str = Field(description="Names on the notice")
    annee_revenus: int = Field(description="Income year, e.g. 2025 for the notice received in 2026")
    situation_famille: Literal["marie_pacse", "celibataire", "divorce", "veuf"]
    nombre_parts: float = Field(description="Nombre de parts (e.g. 2, 2.5, 3)")
    salaires: Optional[float] = Field(None, description="Total salaries declared in France (before the 10% deduction)")
    revenus_source_etrangere: Optional[float] = Field(
        None, description="Foreign-source income declared with a right to a tax credit (e.g. Luxembourg salary)")
    pays_revenus_etrangers: Optional[str] = Field(None, description="Country of the foreign income, if shown")
    pensions_retraites: Optional[float] = Field(None, description="Pensions and retirement income (before the 10% deduction)")
    revenus_capitaux_mobiliers: Optional[float] = Field(
        None, description="Dividends + interest (revenus de capitaux mobiliers)")
    plus_values_mobilieres: Optional[float] = Field(None, description="Capital gains on securities")
    revenus_fonciers: Optional[float] = Field(None, description="Net rental income")
    revenu_brut_global: Optional[float] = None
    charges_deductibles: Optional[float] = Field(None, description="Total deductible charges, including PER payments")
    revenu_imposable: Optional[float] = Field(None, description="Revenu net imposable")
    revenu_fiscal_reference: Optional[float] = None
    impot_net: Optional[float] = Field(None, description="Impôt sur le revenu net")
    prelevements_sociaux: Optional[float] = None
    plafond_per_declarant1: Optional[float] = Field(
        None, description="Plafond épargne retraite available for declarant 1 (next year)")
    plafond_per_declarant2: Optional[float] = Field(
        None, description="Plafond épargne retraite available for declarant 2 (next year)")


# ---------------------------------------------------------------------------
# 2. Bank / portfolio statement
# ---------------------------------------------------------------------------
AccountType = Literal["compte_courant", "livret", "compte_titres", "pea", "assurance_vie", "per", "other"]
AssetClass = Literal["equity", "fund", "bond", "fonds_euros", "cash", "other"]


class Position(BaseModel):
    name: str
    isin: Optional[str] = None
    asset_class: AssetClass = Field(
        description="equity = one company's shares; fund = ETF or mutual fund; bond; "
                    "fonds_euros = assurance-vie euro fund; cash; other")
    market_value: float
    cost_basis: Optional[float] = Field(None, description="Purchase cost (prix de revient), if shown")
    quantity: Optional[float] = Field(None, description="Number of shares or fund units, if shown")
    sector: Optional[str] = Field(None, description="Only if written on the statement. One of: energy, materials, "
                                  "industrials, consumer, staples, health, financials, tech, telecom, utilities, "
                                  "real_estate, diversified")
    market: Optional[str] = Field(None, description="Only if written on the statement. One of: FR, EU, US, WORLD, EM, OTHER")
    exchange: Optional[str] = Field(None, description="Stock exchange, only if written (e.g. Euronext Paris, Nasdaq)")


class Account(BaseModel):
    account_name: str
    account_type: AccountType
    owner: str
    opening_date: Optional[str] = Field(None, description="YYYY-MM-DD, if shown")
    total_value: float = Field(description="Account total as shown on the statement")
    cash_value: float = Field(0, description="Cash inside the account, NOT included in positions")
    positions: list[Position] = Field(default_factory=list)


class Statement(BaseModel):
    bank_name: str
    client_names: str
    statement_date: str = Field(description="YYYY-MM-DD")
    accounts: list[Account]
    grand_total: float = Field(description="Total of all accounts as shown on the statement")


# ---------------------------------------------------------------------------
# 3. Client profile (filled by the advisor in the dashboard)
# ---------------------------------------------------------------------------
class Person(BaseModel):
    name: str
    age: int
    nationalities: list[str] = Field(description="Country codes, e.g. ['FR', 'US']")
    country_of_residence: str = "FR"
    country_of_work: Optional[str] = None


class Property(BaseModel):
    """A real estate asset (not on the bank statement: typed by the advisor)."""
    name: str
    kind: Literal["main_home", "second_home", "rental", "scpi", "land", "other"] = "other"
    value: float
    owner: str = Field("joint", description="'joint', or the name of one person")
    via_sci: bool = Field(False, description="Held through a company (SCI): no 30% IFI allowance on a main home")
    rent_year: Optional[float] = Field(None, description="Rent received per year, before costs")


class Debt(BaseModel):
    name: str
    kind: Literal["mortgage", "consumer", "other"] = "mortgage"
    remaining: float = Field(description="Capital still owed")
    monthly: float = Field(0, description="Monthly payment, insurance included")
    end_year: Optional[int] = None
    rate: Optional[float] = Field(None, description="Interest rate, e.g. 0.032 for 3.2%")
    property: Optional[str] = Field(None, description="Name of the property it paid for (for IFI)")
    owner: str = "joint"


class Budget(BaseModel):
    income_month: float = Field(description="Household net income per month, after tax")
    spending_month: float = Field(description="Spending per month, WITHOUT loan payments")


class RiskAnswers(BaseModel):
    """Answers to the investor questionnaire (MiFID II). Each answer = index of the choice (0 = most prudent)."""
    horizon: int = 0
    knowledge: int = 0
    experience: int = 0
    reaction: int = 0
    loss: int = 0
    objective: int = 0
    esg: int = 0
    date: Optional[str] = None


class Action(BaseModel):
    """A follow-up task typed by the advisor."""
    text: str
    due: str = Field(description="YYYY-MM-DD")
    done: bool = False


class ClientProfile(BaseModel):
    people: list[Person]
    children: int = 0
    # Family and wealth facts that are not on the two documents (typed by the advisor)
    union: Optional[Literal["marriage", "pacs", "cohabiting", "single"]] = None
    regime: Optional[Literal["communaute", "separation"]] = Field(None, description="Marriage contract")
    has_will: bool = False
    av_beneficiary: Literal["spouse", "children", "other"] = "spouse"
    real_estate: list[Property] = Field(default_factory=list)
    debts: list[Debt] = Field(default_factory=list)
    budget: Optional[Budget] = None
    risk: Optional[RiskAnswers] = None
    retirement_age: Optional[int] = None
    pension_month: Optional[float] = Field(None, description="Expected pension per month (info-retraite.fr)")
    target_month: Optional[float] = Field(None, description="Income wanted per month in retirement")
    actions: list[Action] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Everything about one client
# ---------------------------------------------------------------------------
class ClientFile(BaseModel):
    profile: ClientProfile
    avis: Optional[AvisImpot] = None
    statement: Optional[Statement] = None

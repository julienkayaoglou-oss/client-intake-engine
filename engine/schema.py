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
class PersonKYC(BaseModel):
    """Know your client (KYC) facts for one person. None = not asked yet."""
    profession: Optional[str] = None
    job_status: Optional[Literal["cdi", "cdd", "interim", "civil_servant", "independent", "liberal", "company_owner",
                                 "retired", "student", "unemployed", "other"]] = Field(None, description="Type of work contract")
    employer: Optional[str] = None
    job_since: Optional[int] = Field(None, description="Year the current job started")
    id_doc: Optional[Literal["id_card", "passport", "residence_permit"]] = None
    id_expiry: Optional[str] = Field(None, description="YYYY-MM-DD")
    address_proof: bool = False
    tax_residence: list[str] = Field(default_factory=list, description="Countries of tax residence (CRS)")
    tin: Optional[str] = Field(None, description="Tax number abroad (needed when a tax residence is not France)")
    us_person: Optional[bool] = Field(None, description="US citizen, green card or US tax resident (FATCA)")
    pep: Optional[Literal["no", "pep", "family", "associate"]] = Field(
        None, description="Politically exposed person, or family member or close associate of one")
    sanctions_checked: bool = False


class Person(BaseModel):
    name: str
    age: int
    nationalities: list[str] = Field(description="Country codes, e.g. ['FR', 'US']")
    country_of_residence: str = "FR"
    country_of_work: Optional[str] = None
    kyc: Optional[PersonKYC] = None


class Property(BaseModel):
    """A real estate asset (not on the bank statement: typed by the advisor)."""
    name: str
    kind: Literal["main_home", "second_home", "rental", "scpi", "land", "other"] = "other"
    value: float
    owner: str = Field("joint", description="'joint', or the name of one person")
    via_sci: bool = Field(False, description="Held through a company (SCI): no 30% IFI allowance on a main home")
    rent_year: Optional[float] = Field(None, description="Rent received per year, before costs")


class Business(BaseModel):
    """Shares of a company owned by the household (not on the bank statement: typed by the advisor)."""
    name: str
    legal_form: str = "SAS"
    share: float = Field(1.0, description="Part of the company owned, 0.51 for 51%")
    value: float = Field(description="Value of the part owned")
    owner: str = "joint"
    runs_it: bool = Field(True, description="The owner works in the company (needed for professional asset rules)")
    dutreil: bool = Field(False, description="A Dutreil commitment is signed")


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


class ProductKnow(BaseModel):
    """One product family in the investor questionnaire."""
    family: str
    knows: bool = False
    invested: bool = False
    years: int = Field(0, description="0 never, 1 less than 2 years, 2 two to five years, 3 more than 5 years")
    trades: int = Field(0, description="Operations per year: 0 none, 1 one to five, 2 six to twenty, 3 more")


class Goal(BaseModel):
    kind: str = Field(description="protect, income, growth, retirement, home, transmit")
    horizon: int = Field(description="Years until the money is needed")
    amount: Optional[float] = None


class RiskAnswers(BaseModel):
    """Answers to the investor questionnaire (MiFID II). Each answer = index of the choice (0 = most prudent)."""
    # A. Who the client is
    education: int = 0
    finance_job: bool = False
    # B. Knowledge and experience, product by product
    products: list[ProductKnow] = Field(default_factory=list)
    # G. Financial situation (ESMA guideline 3, para 37)
    income_stability: int = Field(2, description="0 could fall a lot, 1 could fall a little, 2 stable, 3 should rise")
    dependents: int = 0
    big_expense: int = Field(0, description="Big expense within 5 years: 0 none, 1 home, 2 studies, 3 other")
    wealth_share: int = Field(3, description="This money as a share of all wealth: 0 >50%, 1 25-50%, 2 10-25%, 3 <10%")
    other_holdings: bool = False
    # C. Short test (so we do not rely only on what the client says)
    quiz: list[Optional[bool]] = Field(default_factory=list)
    # D. Goals and money needed soon
    goals: list[Goal] = Field(default_factory=list)
    liquidity: int = 0
    # E. Risk
    horizon: int = 0
    reaction: int = 0
    choice: int = 0
    loss: int = 0
    objective: int = 0
    # F. Sustainability preferences
    esg: int = 0
    esg_taxonomy: int = 0
    esg_sfdr: int = 0
    esg_pai: list[str] = Field(default_factory=list)
    # Old short version (kept so old client files still open)
    knowledge: int = 0
    experience: int = 0
    date: Optional[str] = None


class Gift(BaseModel):
    """A gift made in the past (counts for 15 years: rappel fiscal)."""
    year: int
    to: Literal["each_child", "partner", "other"] = "each_child"
    amount: float = Field(description="Amount for EACH receiver")
    giver: str = "joint"


class Onboarding(BaseModel):
    """Anti money laundering facts for the household (LCB-FT)."""
    purpose: list[str] = Field(default_factory=list, description="Why the client comes to the bank")
    wealth_origin: list[str] = Field(default_factory=list, description="How the wealth was built")
    funds_origin: Optional[str] = Field(None, description="Where the money brought to the bank comes from")
    funds_amount: Optional[float] = None
    funds_proof: bool = False
    documents: list[str] = Field(default_factory=list, description="Documents received")
    date: Optional[str] = None


class Action(BaseModel):
    """A follow-up task typed by the advisor."""
    text: str
    due: str = Field(description="YYYY-MM-DD")
    done: bool = False


class WorkCosts(BaseModel):
    """Real work costs of one person (frais réels), to compare with the automatic 10%."""
    salary: Optional[float] = Field(None, description="Net taxable salary of this person, per year")
    km: float = Field(0, description="Kilometres driven for work in the year (home to work counts)")
    cv: int = Field(5, description="Fiscal horsepower of the car (3 to 7)")
    electric: bool = False
    meals: float = Field(0, description="Meal costs above the normal price of a meal at home")
    other: float = Field(0, description="Other work costs with receipts (training, tools...)")


class AdultChild(BaseModel):
    age: int
    student: bool = True
    income: float = Field(0, description="The child's own taxable income per year")
    support: float = Field(0, description="Money the parents give per year")
    attached: Optional[bool] = Field(None, description="On the parents' return. Empty = yes if allowed and no allowance")


class TaxInputs(BaseModel):
    """Details the tax notice does not show, typed by the advisor (all optional)."""
    work: dict[str, WorkCosts] = Field(default_factory=dict, description="By person name")
    dependants: Optional[int] = Field(None, description="Minor children on the return. Empty = all the children")
    rent_gross: Optional[float] = Field(None, description="Rent received in the year, before costs (unfurnished)")
    rent_costs: float = Field(0, description="Costs paid: insurance, property tax, management, repairs")
    rent_interest: float = Field(0, description="Loan interest on the rented property")
    rent_works: float = Field(0, description="Renovation works paid in the year")
    rent_energy: bool = Field(False, description="Works take the home from class E, F or G to A, B, C or D")
    home_help: float = Field(0, description="Spent on help at home (cleaning, gardening, nanny at home)")
    childcare: float = Field(0, description="Spent on childcare outside the home (children under 6)")
    kids_under_6: int = 0
    school: dict[str, int] = Field(default_factory=dict, description="Children at college, lycee, sup")
    gifts_66: float = 0
    gifts_75: float = 0
    single_parent: bool = Field(False, description="Lives alone with the children (case T)")
    raised_alone: bool = Field(False, description="Lives alone and raised a child alone for 5 years (case L)")
    disabled: int = Field(0, description="People of the household with an invalidity card")
    adult_children: list[AdultChild] = Field(default_factory=list)


class Purchase(BaseModel):
    """A share bought in the past (track record). The app finds the price, the splits and the dividends."""
    symbol: str = Field(description="Yahoo ticker, e.g. NVDA, MC.PA")
    name: str = ""
    date: str = Field(description="Purchase date YYYY-MM-DD")
    quantity: float = Field(description="Number of shares bought that day")
    price: Optional[float] = Field(None, description="Price paid per share, if known (otherwise the close of that day)")
    fees: float = Field(0, description="Purchase fees in euros")
    wrapper: Literal["cto", "pea"] = "cto"
    current_price: Optional[float] = Field(None, description="Price today, typed by hand if the share is not found")
    currency: Optional[str] = Field(None, description="Currency, if typed by hand")


class ClientProfile(BaseModel):
    people: list[Person]
    children: int = 0
    # Family and wealth facts that are not on the two documents (typed by the advisor)
    union: Optional[Literal["marriage", "pacs", "cohabiting", "single"]] = None
    regime: Optional[Literal["communaute", "separation", "universelle"]] = Field(None, description="Marriage contract")
    has_will: bool = False
    av_beneficiary: Literal["spouse", "children", "other"] = "spouse"
    real_estate: list[Property] = Field(default_factory=list)
    businesses: list[Business] = Field(default_factory=list)
    av_after_70: dict[str, float] = Field(default_factory=dict, description="Assurance-vie paid in after 70, by person")
    debts: list[Debt] = Field(default_factory=list)
    budget: Optional[Budget] = None
    risk: Optional[RiskAnswers] = None
    retirement_age: Optional[int] = None
    pension_month: Optional[float] = Field(None, description="Expected pension per month (info-retraite.fr)")
    target_month: Optional[float] = Field(None, description="Income wanted per month in retirement")
    actions: list[Action] = Field(default_factory=list)
    # Family beyond the household (inheritance) and anti money laundering file
    children_other_union: int = Field(0, description="How many of the children are NOT common to the couple")
    parents_alive: Optional[int] = Field(None, description="Parents of the main person still alive (0, 1, 2)")
    siblings: Optional[int] = None
    disabled_child: bool = False
    dernier_vivant: bool = Field(False, description="Donation au dernier vivant signed between spouses")
    gifts: list[Gift] = Field(default_factory=list)
    onboarding: Optional[Onboarding] = None
    tax: TaxInputs = Field(default_factory=TaxInputs)
    purchases: list[Purchase] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Everything about one client
# ---------------------------------------------------------------------------
class ClientFile(BaseModel):
    profile: ClientProfile
    avis: Optional[AvisImpot] = None
    statement: Optional[Statement] = None

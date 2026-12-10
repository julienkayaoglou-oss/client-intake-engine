"""
THE FULL BALANCE SHEET (bilan patrimonial): what the client owns and owes, not only the bank accounts.

  financial assets  (bank statement)
+ real estate       (typed by the advisor: home, rental flat, SCPI...)
- debts             (loans still to pay)
= NET WEALTH

Also here:
  ifi()          -> real estate wealth tax (IFI): is it due, and about how much?
  budget_view()  -> income, spending, loan payments, what is left to save, debt ratio
  emergency()    -> how many months of spending the cash covers

All numbers from sources.py. Simplified on purpose: a first-meeting tool, not a tax return.
"""
from .schema import ClientFile
from .sources import N


def financial_total(c: ClientFile) -> float:
    return c.statement.grand_total if c.statement else 0.0


def real_estate_total(c: ClientFile) -> float:
    return sum(p.value for p in c.profile.real_estate)


def debts_total(c: ClientFile) -> float:
    return sum(d.remaining for d in c.profile.debts)


def business_total(c: ClientFile) -> float:
    return sum(b.value for b in c.profile.businesses)


def net_wealth(c: ClientFile) -> dict:
    fin, re_, debt, biz = financial_total(c), real_estate_total(c), debts_total(c), business_total(c)
    gross = fin + re_ + biz
    return {"financial": fin, "real_estate": re_, "business": biz, "debts": debt, "gross": gross, "net": gross - debt,
            "re_share": re_ / gross if gross else 0.0}


UNSTABLE = ("cdd", "interim", "independent", "liberal", "company_owner", "unemployed")


def unstable_income(c: ClientFile) -> list:
    """People whose income is not a permanent salary or a pension."""
    return [p.name for p in c.profile.people if p.kyc and p.kyc.job_status in UNSTABLE]


def cushion_months(c: ClientFile) -> int:
    return N("emergency_months_unstable") if unstable_income(c) else N("emergency_months")


def _scale(amount: float, brackets: list) -> float:
    tax = 0.0
    for i, (start, rate) in enumerate(brackets):
        end = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        if amount > start:
            tax += (min(amount, end) - start) * rate
    return tax


def ifi(c: ClientFile) -> dict:
    """Real estate wealth tax on 1 January.
    Taxable = real estate (main home owned directly: -30%) - loans that paid for real estate.
    SCPI are counted at full value here (in reality only their real estate part, usually almost all)."""
    lines, gross = [], 0.0
    for p in c.profile.real_estate:
        v = p.value
        cut = 0.0
        if p.kind == "main_home" and not p.via_sci:
            cut = v * N("ifi_main_home_allowance")
        gross += v - cut
        lines.append({"name": p.name, "value": v, "allowance": cut, "taxable": v - cut})
    names = {p.name for p in c.profile.real_estate}
    linked = sum(d.remaining for d in c.profile.debts if d.property in names or d.kind == "mortgage")
    net = max(gross - linked, 0.0)
    due = net > N("ifi_threshold")
    tax = _scale(net, N("ifi_brackets")) if due else 0.0
    limit, base, rate = N("ifi_decote")
    if due and net < limit:
        tax = max(tax - (base - rate * net), 0.0)
    return {"lines": lines, "gross": gross, "debts": linked, "net": net, "due": due, "tax": round(tax),
            "gap": N("ifi_threshold") - net}


def loan_payments(c: ClientFile) -> float:
    return sum(d.monthly for d in c.profile.debts)


def budget_view(c: ClientFile) -> dict | None:
    b = c.profile.budget
    if not b:
        return None
    loans = loan_payments(c)
    rent = sum(p.rent_year or 0 for p in c.profile.real_estate) / 12
    income = b.income_month
    saving = income - b.spending_month - loans
    # Simple debt ratio: loan payments / net income. Rents are not added (each bank has its own method).
    ratio = loans / income if income else 0.0
    return {"income": income, "spending": b.spending_month, "loans": loans, "saving": saving,
            "saving_rate": saving / income if income else 0.0, "ratio": ratio, "rent": rent,
            "ratio_ok": ratio <= N("debt_ratio_max")}


def emergency(c: ClientFile, cash: float) -> dict | None:
    b = c.profile.budget
    if not b:
        return None
    monthly = b.spending_month + loan_payments(c)
    months = cash / monthly if monthly else 0.0
    goal = cushion_months(c)
    return {"months": months, "target": goal * monthly, "ok": months >= goal, "goal": goal,
            "unstable": unstable_income(c)}

"""
RETIREMENT PROJECTION: will the money be enough?

Story of the calculation, year by year, in today's euros (inflation removed, so numbers are easy to read):
  1. Until retirement: capital grows with the yearly return, plus what the client saves each year.
  2. From retirement: each year the client takes what is missing (income wanted - pension).
  3. We look at the age when the capital runs out (if it does before 95).

Return used: the yearly return of the client's profile (sources.py, our prudent choice) minus inflation
(ECB target 2%). It is a projection, not a promise.
"""
from .sources import N

LAST_AGE = 95


def project(age: int, retire_age: int, capital: float, saving_year: float, pension_month: float,
            target_month: float, level: int = 3) -> dict:
    real = (1 + N("projection_returns")[level]) / (1 + N("inflation_target")) - 1
    gap_year = max(target_month - pension_month, 0) * 12
    path, cap, runs_out = [], capital, None
    for a in range(age, LAST_AGE + 1):
        path.append({"age": a, "capital": max(cap, 0)})
        if a < retire_age:
            cap = cap * (1 + real) + saving_year
        else:
            cap = cap * (1 + real) - gap_year
            if cap < 0 and runs_out is None:
                runs_out = a + 1
    at_retirement = next((p["capital"] for p in path if p["age"] == retire_age), capital)
    # Income the capital could pay each month from retirement to 95 (same real return): an annuity.
    n = max(LAST_AGE - retire_age, 1)
    annuity = at_retirement * real / (1 - (1 + real) ** -n) if real else at_retirement / n
    return {"path": path, "real_return": real, "gap_year": gap_year, "at_retirement": at_retirement,
            "runs_out": runs_out, "monthly_from_capital": annuity / 12, "ok": runs_out is None}

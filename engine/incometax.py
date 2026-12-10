"""
INCOME TAX STEP BY STEP (impôt sur le revenu), the method of a French tax course:

  0. the household (foyer fiscal) and its parts
  1. income by category: salaries (10% or real costs), pensions (10%), rent (micro or real), foreign salary
  2. revenu brut global (RBG) - deductible charges = revenu net imposable (RNI)
  3. quotient familial QF = RNI / parts -> marginal rate -> gross tax with the course formula (R x t) - (K x N)
  4. cap on the family quotient, then the décote for small bills
  5. foreign salary credit (Luxembourg, Switzerland), reductions and credits (with the 10,000 € cap)
  6. + flat tax on dividends, interest and gains (12.8%), + social charges (18.6% or 17.2%)
  7. withholding tax rate (prélèvement à la source): household, individual, neutral

Every number comes from sources.py (2026 return, 2025 income). It is a first-meeting estimate, not a tax return.
"""
from copy import deepcopy

from .schema import ClientFile, TaxInputs
from .sources import N


# ---------------------------------------------------------------------------
# The tax scale
# ---------------------------------------------------------------------------
def scale(per_part: float) -> float:
    b = N("tax_brackets_2026")
    tax = 0.0
    for i, (start, rate) in enumerate(b):
        end = b[i + 1][0] if i + 1 < len(b) else float("inf")
        if per_part > start:
            tax += (min(per_part, end) - start) * rate
    return tax


def tax_for(rni: float, parts: float) -> float:
    return scale(max(rni, 0) / parts) * parts


def formula(rni: float, parts: float) -> dict:
    """The course formula: tax = (R x t) - (K x N), where t is the marginal rate and K a constant of the bracket."""
    b = N("tax_brackets_2026")
    qf = max(rni, 0) / parts
    k, prev, t = 0.0, 0.0, 0.0
    for start, rate in b:
        if qf > start:
            k += (rate - prev) * start
            prev, t = rate, rate
    return {"qf": qf, "rate": t, "k": k, "tax": max(rni * t - k * parts, 0)}


def marginal(rni: float, parts: float) -> float:
    return formula(rni, parts)["rate"]


# ---------------------------------------------------------------------------
# 0. Parts
# ---------------------------------------------------------------------------
def couple(c: ClientFile) -> bool:
    if c.avis:
        return c.avis.situation_famille == "marie_pacse"
    return c.profile.union in ("marriage", "pacs")


def can_attach(k) -> bool:
    a = N("attach_age")
    return k.age < a["any"] or (k.student and k.age < a["student"])


def is_attached(k) -> bool:
    if k.attached is not None:
        return k.attached and can_attach(k)
    return k.support == 0 and can_attach(k)


def attached_adults(t: TaxInputs) -> int:
    return sum(1 for k in t.adult_children if is_attached(k))


def parts_detail(c: ClientFile, t: TaxInputs = None) -> dict:
    """Parts from the family facts, line by line (the table of the course)."""
    t = t or c.profile.tax
    pr = c.profile
    base = 2.0 if couple(c) else 1.0
    minors = t.dependants if t.dependants is not None else max(pr.children - len(t.adult_children), 0)
    kids = minors + attached_adults(t)
    lines = [("base", base)]
    if kids:
        lines.append(("kids", 0.5 * min(kids, 2) + 1.0 * max(kids - 2, 0)))
    if not couple(c) and kids and t.single_parent:
        lines.append(("single_parent", 0.5))
    if not couple(c) and not kids and t.raised_alone:
        lines.append(("raised_alone", 0.5))
    if t.disabled:
        lines.append(("disabled", 0.5 * t.disabled))
    total = sum(v for _, v in lines)
    return {"lines": lines, "total": total, "base": base, "kids": kids,
            "avis": c.avis.nombre_parts if c.avis else None}


# ---------------------------------------------------------------------------
# 1. Income by category
# ---------------------------------------------------------------------------
def km_costs(km: float, cv: int, electric: bool) -> float:
    s = N("km_scale")
    cv = min(max(int(cv or 3), 3), 7)
    bands = s["bands"]
    rows = s["thermal"][cv]
    i = 0 if km <= bands[0] else (1 if km <= bands[1] else 2)
    rate, fixed = rows[i]
    v = km * rate + fixed
    return v * (1 + s["electric_bonus"]) if electric else v


def salary_split(c: ClientFile, t: TaxInputs) -> dict:
    """French salary of each person. Typed per person if known, otherwise the notice total shared
    between the people who work."""
    total = (c.avis.salaires or 0) if c.avis else 0
    people = c.profile.people
    typed = {p.name: t.work[p.name].salary for p in people if p.name in t.work and t.work[p.name].salary is not None}
    if typed:
        return {p.name: typed.get(p.name, 0) for p in people}
    working = [p for p in people if p.country_of_work in (None, "", "FR")
               and not (p.kyc and p.kyc.job_status in ("retired", "student", "unemployed"))]
    working = working or people
    return {p.name: (total / len(working) if p in working else 0) for p in people}


def salary_net(gross: float, w=None) -> dict:
    """10% automatic deduction (with min and max) or real costs, whichever is higher."""
    d = N("salary_deduction")
    if gross <= 0:
        return {"gross": 0, "flat": 0, "real": 0, "used": "flat", "deduction": 0, "net": 0, "km": 0}
    flat = min(max(gross * d["rate"], d["min"]), d["max"], gross)
    km = km_costs(w.km, w.cv, w.electric) if w and w.km else 0
    real = (km + (w.meals or 0) + (w.other or 0)) if w else 0
    used = "real" if real > flat else "flat"
    ded = max(flat, real)
    return {"gross": gross, "flat": flat, "real": real, "km": km, "used": used, "deduction": ded, "net": max(gross - ded, 0)}


def pensions_net(total: float, pensioners: int) -> dict:
    d = N("pension_deduction")
    if total <= 0:
        return {"gross": 0, "deduction": 0, "net": 0}
    ded = min(max(total * d["rate"], d["min"] * max(pensioners, 1)), d["max"], total)
    return {"gross": total, "deduction": ded, "net": total - ded}


def rent_result(c: ClientFile, t: TaxInputs, regime: str = "auto") -> dict:
    """Unfurnished rent: micro-foncier (30% off) or real regime (costs, interest, works, loss)."""
    m, d = N("micro_foncier"), N("deficit_foncier")
    gross = t.rent_gross
    if gross is None:
        if c.avis and c.avis.revenus_fonciers:  # only the net amount is known: take it as it is
            net = c.avis.revenus_fonciers
            return {"known": "avis", "gross": None, "regime": "avis", "net": net, "global_cut": 0, "carry": 0,
                    "micro_ok": False, "micro": None, "real": None, "taxed_ps": max(net, 0)}
        gross = sum(p.rent_year or 0 for p in c.profile.real_estate if p.kind == "rental")
    if not gross and not t.rent_costs and not t.rent_interest and not t.rent_works:
        return {"known": "none", "gross": 0, "regime": "none", "net": 0, "global_cut": 0, "carry": 0,
                "micro_ok": False, "micro": None, "real": None, "taxed_ps": 0}
    micro_ok = gross <= m["limit"]
    micro = gross * (1 - m["allowance"])
    costs = t.rent_costs + t.rent_works
    real_before_interest = gross - costs
    real = real_before_interest - t.rent_interest
    global_cut, carry = 0.0, 0.0
    if real < 0:
        # The loss from interest only lowers rent; the rest lowers other income up to the limit.
        loss_wo_interest = min(-real, max(costs - max(gross - t.rent_interest, 0), 0))
        limit = d["energy"] if t.rent_energy else d["global"]
        global_cut = min(loss_wo_interest, limit)
        carry = -real - global_cut
    if regime == "auto":
        regime = "micro" if micro_ok and micro <= max(real, 0) else "real"
    if regime == "micro" and not micro_ok:
        regime = "real"
    if regime == "micro":
        return {"known": "typed", "gross": gross, "regime": "micro", "net": micro, "global_cut": 0, "carry": 0,
                "micro_ok": micro_ok, "micro": micro, "real": real, "taxed_ps": micro}
    return {"known": "typed", "gross": gross, "regime": "real", "net": max(real, 0) - global_cut,
            "global_cut": global_cut, "carry": carry, "micro_ok": micro_ok, "micro": micro, "real": real,
            "taxed_ps": max(real, 0)}


# ---------------------------------------------------------------------------
# 2 to 7. The whole calculation
# ---------------------------------------------------------------------------
def compute(c: ClientFile, t: TaxInputs = None, rent_regime: str = "auto", extra_charges: float = 0.0,
            parts: float = None, extra_income: float = 0.0) -> dict:
    t = t or c.profile.tax
    a = c.avis
    pr = c.profile
    steps = {}
    # 1. categories
    sal = {name: salary_net(g, t.work.get(name)) for name, g in salary_split(c, t).items()}
    foreign_gross = (a.revenus_source_etrangere or 0) if a else 0
    foreign = salary_net(foreign_gross, None)
    pensioners = sum(1 for p in pr.people if p.kyc and p.kyc.job_status == "retired") or 1
    pen = pensions_net((a.pensions_retraites or 0) if a else 0, pensioners)
    rent = rent_result(c, t, rent_regime)
    rcm = (a.revenus_capitaux_mobiliers or 0) if a else 0
    gains = (a.plus_values_mobilieres or 0) if a else 0
    kids_income = sum(salary_net(k.income)["net"] for k in t.adult_children if k.income and is_attached(k))
    cats = {"salaries": sum(s["net"] for s in sal.values()), "foreign": foreign["net"], "pensions": pen["net"],
            "rent": rent["net"], "other": extra_income + kids_income}
    rbg = sum(cats.values())
    # 2. deductible charges
    notice_charges = (a.charges_deductibles or 0) if a else 0
    alimony = sum(min(k.support, N("alimony_adult_child")) for k in t.adult_children if k.support and not is_attached(k))
    charges = notice_charges + alimony + extra_charges
    rni0 = max(rbg - charges, 0)
    elderly = 0
    for p in pr.people:
        if p.age > 65:
            for limit, amount in N("elderly_allowance"):
                if rni0 <= limit:
                    elderly += amount
                    break
    rni = max(rni0 - elderly, 0)
    # 3. parts and gross tax
    pdx = parts_detail(c, t)
    n = parts if parts is not None else (pdx["total"])
    f = formula(rni, n)
    gross = f["tax"]
    # 4. cap on the family quotient
    caps = N("qf_caps")
    base_parts = pdx["base"]
    without = tax_for(rni, base_parts)
    halves = round((n - base_parts) * 2)
    if t.single_parent and not couple(c) and halves >= 2:
        allowed = caps["single_parent_first"] + caps["half"] * (halves - 2)
    elif t.raised_alone and not couple(c) and halves >= 1:
        allowed = caps["raised_alone"] + caps["half"] * (halves - 1)
    else:
        allowed = caps["half"] * halves
    advantage = without - gross
    capped = advantage > allowed
    after_qf = without - allowed if capped else gross
    # décote
    dc = N("decote")
    lim, amount = dc["couple"] if couple(c) else dc["single"]
    decote = min(max(amount - dc["rate"] * after_qf, 0), after_qf) if after_qf < lim else 0
    after_decote = after_qf - decote
    # 5. foreign salary credit: the French tax on that salary is given back (treaties)
    foreign_credit = after_decote * (foreign["net"] / rbg) if rbg > 0 and foreign["net"] else 0
    tax_fr = after_decote - foreign_credit
    # reductions (cannot go below 0) and credits (paid back if more than the tax)
    sr = N("school_reduction")
    school = sum(sr.get(k, 0) * v for k, v in t.school.items())
    g_75 = min(t.gifts_75, N("gift_help_ceiling"))
    gift_base = min(t.gifts_66 + (t.gifts_75 - g_75), N("gift_charity_income_cap") * rni)
    gifts = g_75 * N("gift_help_rate") + gift_base * N("gift_charity_rate")
    hh = N("home_help_credit")
    kids_all = pr.children
    hh_ceiling = min(hh["ceiling"] + hh["per_child"] * kids_all, hh["max"])
    home = min(t.home_help, hh_ceiling) * hh["rate"]
    cc = N("childcare_credit")
    child = min(t.childcare, cc["ceiling"] * max(t.kids_under_6, 0)) * cc["rate"]
    cap = N("niches_cap")
    capped_credits = home + child
    niches_cut = max(capped_credits - cap, 0)
    reductions = min(school + gifts, max(tax_fr, 0))
    credits = capped_credits - niches_cut
    ir_scale = tax_fr - reductions - credits
    # 6. flat tax and social charges
    pfu_ir = (rcm + gains) * N("pfu_income_tax_part")
    ps_capital = (rcm + gains) * N("social_charges_capital")
    ps_rent = rent["taxed_ps"] * N("social_charges_property")
    total = ir_scale + pfu_ir
    # 7. withholding (prélèvement à la source)
    pas_base = cats["salaries"] + cats["pensions"] + max(cats["rent"], 0)
    # The rate uses the tax before reductions and credits (they are paid back each year separately).
    pas_rate = max(tax_fr, 0) / pas_base if pas_base > 0 else 0
    steps = {
        "salaries": sal, "foreign": foreign, "foreign_country": (a.pays_revenus_etrangers if a else None),
        "pensions": pen, "rent": rent, "rcm": rcm, "gains": gains, "cats": cats, "rbg": rbg,
        "notice_charges": notice_charges, "alimony": alimony, "extra_charges": extra_charges, "charges": charges,
        "elderly": elderly, "rni": rni, "parts": pdx, "n": n, "formula": f, "gross": gross,
        "without_qf": without, "advantage": advantage, "allowed": allowed, "capped": capped, "after_qf": after_qf,
        "decote_limit": lim, "decote": decote, "after_decote": after_decote, "foreign_credit": foreign_credit,
        "tax_fr": tax_fr, "school": school, "gifts": gifts, "home": home, "child": child,
        "niches_cut": niches_cut, "reductions": reductions, "credits": credits, "ir_scale": ir_scale,
        "pfu_ir": pfu_ir, "ps_capital": ps_capital, "ps_rent": ps_rent, "total": total,
        "all_in": total + ps_capital + ps_rent, "notice": (a.impot_net if a else None),
        "pas_base": pas_base, "pas_rate": pas_rate,
        "average": total / (rbg + rcm + gains) if (rbg + rcm + gains) > 0 else 0,
    }
    return steps


# ---------------------------------------------------------------------------
# Simulations built on compute()
# ---------------------------------------------------------------------------
def rent_compare(c: ClientFile, t: TaxInputs) -> dict:
    """Micro-foncier or real regime: total cost (income tax + 17.2% social charges) of each."""
    out = {}
    for regime in ("micro", "real"):
        r = compute(c, t, rent_regime=regime)
        out[regime] = {"rent": r["rent"], "ir": r["total"], "ps": r["ps_rent"], "cost": r["total"] + r["ps_rent"]}
    out["micro_ok"] = out["micro"]["rent"]["micro_ok"]
    if not out["micro_ok"]:
        out["best"] = "real"
    else:
        out["best"] = "micro" if out["micro"]["cost"] <= out["real"]["cost"] else "real"
    out["difference"] = abs(out["micro"]["cost"] - out["real"]["cost"])
    return out


def work_compare(c: ClientFile, t: TaxInputs) -> dict:
    """10% or real costs, for each person: tax with only the 10%, tax with the best choice."""
    flat_only = deepcopy(t)
    for w in flat_only.work.values():
        w.km, w.meals, w.other = 0, 0, 0
    a, b = compute(c, flat_only), compute(c, t)
    return {"flat_tax": a["total"], "best_tax": b["total"], "saving": a["total"] - b["total"], "people": b["salaries"]}


def adult_child_options(c: ClientFile, t: TaxInputs, i: int) -> dict:
    """An adult child: attach to the parents' return, give a deductible allowance, or neither.
    Compare the tax of the whole family (the parents' return + the child's own return)."""
    k = t.adult_children[i]
    own = salary_net(k.income)["net"] if k.income else 0
    res = {}

    def variant(attached, support):
        t2 = deepcopy(t)
        t2.adult_children[i].attached = attached
        t2.adult_children[i].support = support
        return t2

    if can_attach(k):  # 1. attached: more parts, and the child's income joins the parents'
        r = compute(c, variant(True, 0))
        res["attach"] = {"parents": r["total"], "child": 0, "total": r["total"]}
    gift = k.support or N("alimony_adult_child")  # 2. allowance: deductible, taxed for the child
    r = compute(c, variant(False, gift))
    ct = compute_simple(own + pensions_like(min(gift, N("alimony_adult_child"))), 1)
    res["allowance"] = {"parents": r["total"], "child": ct, "total": r["total"] + ct, "amount": gift}
    r = compute(c, variant(False, 0))  # 3. neither
    ct = compute_simple(own, 1)
    res["none"] = {"parents": r["total"], "child": ct, "total": r["total"] + ct}
    best = min(res, key=lambda x: res[x]["total"])
    return {"can_attach": can_attach(k), "options": res, "best": best}


def pensions_like(amount: float) -> float:
    """An allowance received is taxed like a pension (10% deduction)."""
    return pensions_net(amount, 1)["net"]


def compute_simple(rni: float, parts: float, single: bool = True) -> float:
    """Tax of a simple return (one person, no children), with the décote."""
    tax = tax_for(rni, parts)
    lim, amount = N("decote")["single" if single else "couple"]
    if tax < lim:
        tax -= min(max(amount - N("decote")["rate"] * tax, 0), tax)
    return max(tax, 0)


def withholding(c: ClientFile, t: TaxInputs = None) -> dict:
    """Withholding tax rates: household rate, individual rates for a couple, neutral rate on a salary."""
    t = t or c.profile.tax
    r = compute(c, t)
    out = {"household": r["pas_rate"], "people": [], "base": r["pas_base"]}
    sal = r["salaries"]
    names = [p.name for p in c.profile.people]
    incomes = {nm: sal.get(nm, {}).get("net", 0) for nm in names}
    if couple(c) and len(names) == 2 and r["pas_base"] > 0 and min(incomes.values()) > 0:
        low = min(names, key=lambda x: incomes[x])
        high = [x for x in names if x != low][0]
        low_tax = compute_simple(incomes[low], 1 + (r["n"] - 2) / 2)
        low_rate = min(low_tax / incomes[low], r["pas_rate"])
        rest = r["pas_rate"] * r["pas_base"] - low_rate * incomes[low]
        high_base = r["pas_base"] - incomes[low]
        out["people"] = [{"name": high, "income": high_base, "rate": rest / high_base if high_base > 0 else 0},
                         {"name": low, "income": incomes[low], "rate": low_rate}]
    for nm, s in sal.items():
        if s["gross"]:
            month = s["net"] / 12
            rate = 0
            for start, rt in N("pas_neutral"):
                if month >= start:
                    rate = rt
            out.setdefault("neutral", []).append({"name": nm, "month": month, "rate": rate,
                                                  "household": r["pas_rate"]})
    return out

"""
INHERITANCE MAP (carte de succession): if one person dies today, who receives what, and how much tax?

Simplified on purpose (a first-meeting tool; the notary does the real calculation):
  - The estate = what the person owns alone + half of what is owned together, minus half of joint debts.
  - Assurance-vie and PER are OUTSIDE the estate: they go to the beneficiaries named in the contract
    (art. 990 I). We assume the money was paid in before age 70.
  - Married with children, no will: the spouse chooses 1/4 in full ownership or the usufruct of everything,
    but ONLY 1/4 if a child is not common to both (blended family, art. 757).
  - Donation au dernier vivant (art. 1094-1): three choices for the spouse (free part, 1/4 + 3/4 usufruct, usufruct).
  - Communauté universelle with full attribution: everything goes to the spouse, nothing to the children yet.
  - PACS partner: inherits NOTHING without a will. With a will, we give the partner the part that is free
    (quotité disponible). Pays no inheritance tax.
  - Unmarried partner: same as PACS for the will, but pays 60% tax after a 1,594 € allowance.
  - No children: spouse and parents (art. 757-1), or parents and brothers and sisters (art. 738).
  - Children and parents: 100,000 € allowance each, then the scale from 5% to 45%.
    Gifts made less than 15 years ago use the allowance first (art. 784).
  - Main home: valued 20% lower for the tax if the spouse or PACS partner lives in it (art. 764 bis).
"""
from .schema import ClientFile
from .sources import N


def _scale(amount: float, brackets: list) -> float:
    tax = 0.0
    for i, (start, rate) in enumerate(brackets):
        end = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        if amount > start:
            tax += (min(amount, end) - start) * rate
    return tax


def _share(owner: str, name: str) -> float:
    o = (owner or "").strip().lower()
    if o in ("joint", "") or "&" in o or " et " in o or " and " in o:
        return 0.5
    return 1.0 if o == name.strip().lower() else 0.0


def usufruct_share(age: int) -> float:
    for limit, share in N("usufruct_scale"):
        if age < limit:
            return share
    return 0.1


def child_tax(amount: float) -> float:
    return _scale(max(amount - N("donation_child_allowance"), 0), N("donation_child_brackets"))


def av_tax_990i(amount: float) -> float:
    """Tax for ONE beneficiary (not husband, wife or PACS partner) on assurance-vie paid in before 70."""
    taxed = max(amount - N("av_allowance_before_70"), 0)
    limit, low, high = N("av_990i_rates")
    first = min(taxed, limit - N("av_allowance_before_70"))
    return first * low + max(taxed - first, 0) * high


def ligne_directe_tax(amount: float, prior: float = 0.0, extra_allowance: float = 0.0) -> float:
    """Tax for a child or a parent. prior = gifts received from the same person in the last 15 years."""
    allow = N("donation_child_allowance") + extra_allowance
    brackets = N("donation_child_brackets")
    return _scale(max(amount + prior - allow, 0), brackets) - _scale(max(prior - allow, 0), brackets)


def sibling_tax(amount: float) -> float:
    allow, brackets = N("siblings_rate")
    return _scale(max(amount - allow, 0), brackets)


def prior_gifts_per_child(c: ClientFile, name: str, year: int) -> float:
    """Gifts from this person to EACH child, made less than 15 years ago."""
    limit = year - N("gift_recall_years")
    return sum(g.amount * _share(g.giver, name) for g in c.profile.gifts if g.to == "each_child" and g.year > limit)


def estate_of(c: ClientFile, who: int) -> dict:
    person = c.profile.people[who]
    estate, av, home, liquid, biz, biz_dutreil = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    for a in c.statement.accounts if c.statement else []:
        part = _share(a.owner, person.name)
        if a.account_type in ("assurance_vie", "per"):
            av += a.total_value * part
        else:
            estate += a.total_value * part
            liquid += a.total_value * part
    for b in c.profile.businesses:
        v = b.value * _share(b.owner, person.name)
        estate += v
        biz += v
        if b.dutreil:
            biz_dutreil += v
    for p in c.profile.real_estate:
        estate += p.value * _share(p.owner, person.name)
        if p.kind == "main_home" and not p.via_sci:
            home += p.value * _share(p.owner, person.name)
    debts = sum(d.remaining * _share(d.owner, person.name) for d in c.profile.debts)
    after70 = min(c.profile.av_after_70.get(person.name, 0.0), av)
    return {"person": person, "estate": max(estate - debts, 0.0), "gross": estate, "debts": debts, "av": av,
            "home": home, "liquid": liquid, "business": biz, "business_dutreil": biz_dutreil, "av_after70": after70}


def options_for(c: ClientFile) -> list:
    """The choices the surviving spouse has (empty if there is no choice to make)."""
    prof = c.profile
    if prof.union != "marriage" or not prof.children or len(prof.people) < 2 or prof.regime == "universelle":
        return []
    if prof.dernier_vivant:
        return ["dv_free", "dv_mix", "dv_usufruct"]
    if prof.children_other_union:
        return []          # blended family: 1/4 only
    return ["quarter", "usufruct"]


def simulate(c: ClientFile, who: int = 0, option: str = "quarter", year: int = 2026, dutreil: bool = False) -> dict:
    """option: see options_for(). dutreil=True: as if a Dutreil commitment covered every company.
    Returns heirs with what they receive and the tax."""
    e = estate_of(c, who)
    if dutreil:
        e["business_dutreil"] = e["business"]
    prof = c.profile
    kids = prof.children
    partner = prof.people[1 - who] if len(prof.people) > 1 else None
    union = prof.union or ("single" if not partner else "marriage")
    married = bool(partner) and union == "marriage"
    with_will = bool(partner) and union in ("pacs", "cohabiting") and prof.has_will
    opts = options_for(c)
    if opts and option not in opts:
        option = opts[0]
    notes = []
    out = {**e, "union": union, "kids": kids, "heirs": [], "covered": True, "option": option, "options": opts,
           "partner_unprotected": bool(partner) and union in ("pacs", "cohabiting") and not prof.has_will,
           "notes": notes, "total_tax": 0, "received": 0.0, "tax_rate": 0.0}
    estate = e["estate"]
    # Main home 20% lower for the tax if the spouse or PACS partner keeps living in it
    home_cut = 0.0
    if e["home"] and partner and union in ("marriage", "pacs"):
        home_cut = N("main_home_succession_allowance") * e["home"]
        notes.append("home_cut")
    dutreil_cut = N("dutreil")["exempt"] * e["business_dutreil"]
    if dutreil_cut:
        notes.append("dutreil")
    ratio = max(estate - home_cut - dutreil_cut, 0) / estate if estate else 1.0

    shares = []          # (role, label, share of the estate, tax function)
    if married and prof.regime == "universelle":
        shares.append(("marriage", partner.name, 1.0))
        notes.append("universal")
    elif kids:
        reserve = N("reserve_children").get(min(kids, 3), 0)
        to_partner = 0.0
        if married:
            u = usufruct_share(partner.age)
            to_partner = {"quarter": N("spouse_legal_share"), "usufruct": u,
                          "dv_free": N("dernier_vivant_free").get(min(kids, 3), 0.25),
                          "dv_mix": 0.25 + 0.75 * u, "dv_usufruct": u}.get(option, N("spouse_legal_share"))
            if not opts:
                to_partner = N("blended_family_spouse")
            if prof.children_other_union and not prof.dernier_vivant:
                notes.append("blended")
        elif with_will:
            to_partner = 1 - reserve
        if to_partner:
            shares.append((union, partner.name, to_partner))
        for i in range(kids):
            shares.append(("child", i + 1, (1 - to_partner) / kids))
    else:
        parents = prof.parents_alive
        sibs = prof.siblings
        if married:
            p = parents or 0
            sp = {2: 0.5, 1: 0.75}.get(p, 1.0)
            shares.append(("marriage", partner.name, sp))
            for i in range(p):
                shares.append(("parent", i + 1, 0.25))
            if parents is None:
                notes.append("ask_parents")
        elif with_will:
            shares.append((union, partner.name, 1.0))
            notes.append("will_all")
        elif parents is None and sibs is None:
            out["covered"] = False
            out["missing_family"] = True
            return out
        else:
            p, s_ = parents or 0, sibs or 0
            if s_:
                for i in range(p):
                    shares.append(("parent", i + 1, 0.25))
                for i in range(s_):
                    shares.append(("sibling", i + 1, (1 - 0.25 * p) / s_))
                notes.append("siblings_exempt")
            elif p == 2:
                shares += [("parent", 1, 0.5), ("parent", 2, 0.5)]
            elif p == 1:
                shares += [("parent", 1, 0.5), ("other_family", "", 0.5)]
                notes.append("other_branch")
            else:
                out["covered"] = False
                out["nobody"] = True
                return out

    # Assurance-vie and PER: by the beneficiary clause
    av_to = {}
    if prof.av_beneficiary == "spouse" and partner:
        av_to[partner.name] = e["av"]
    elif prof.av_beneficiary == "children" and kids:
        for i in range(kids):
            av_to[i + 1] = e["av"] / kids
    elif e["av"]:
        notes.append("av_other")

    # Assurance-vie paid in after 70 (art. 757 B): one allowance shared by the beneficiaries who are taxed
    post_share = e["av_after70"] / e["av"] if e["av"] else 0.0
    taxed_benef = {k: v for k, v in av_to.items() if not (partner and k == partner.name and union in ("marriage", "pacs"))}
    post_total = sum(v * post_share for v in taxed_benef.values())
    allow70 = N("av_757b")
    if e["av_after70"]:
        notes.append("av70")

    def split_av(label, av):
        """(part taxed by 990 I, part added to the inheritance after the 757 B allowance)"""
        post = av * post_share
        if label not in taxed_benef:
            return av - post, 0.0
        my_allow = allow70 * post / post_total if post_total else 0.0
        return av - post, max(post - my_allow, 0.0)

    prior = prior_gifts_per_child(c, e["person"].name, year)
    if prior:
        notes.append("recall")
    if prof.disabled_child and kids:
        notes.append("disabled")
    heirs = []
    for role, label, share in shares:
        value = estate * share
        taxable = value * ratio
        av = av_to.get(label, 0.0)
        av_pre, av_post = split_av(label, av)
        if role in ("marriage", "pacs"):
            tax = 0.0
        elif role == "cohabiting":
            allow, rate = N("other_heir_rate")
            tax = max(taxable + av_post - allow, 0) * rate + av_tax_990i(av_pre)
        elif role == "child":
            extra = N("disabled_allowance") if (prof.disabled_child and label == 1) else 0.0
            tax = ligne_directe_tax(taxable + av_post, prior, extra) + av_tax_990i(av_pre)
        elif role == "parent":
            tax = ligne_directe_tax(taxable)
        elif role == "sibling":
            tax = sibling_tax(taxable)
        else:
            tax = None
        heirs.append({"who": label, "role": role, "estate": value, "av": av,
                      "tax": None if tax is None else round(tax)})
    # A beneficiary of the assurance-vie who gets nothing from the estate (e.g. partner without a will)
    named = {label for _, label, _ in shares}
    for label, av in av_to.items():
        if label not in named and av:
            role = union if partner and label == partner.name else "child"
            av_pre, av_post = split_av(label, av)
            if role in ("marriage", "pacs"):
                tax = 0.0
            elif role == "child":
                tax = av_tax_990i(av_pre) + ligne_directe_tax(av_post, prior)
            else:
                tax = av_tax_990i(av_pre) + max(av_post - N("other_heir_rate")[0], 0) * N("other_heir_rate")[1]
            heirs.insert(0, {"who": label, "role": role, "estate": 0.0, "av": av, "tax": round(tax)})
    out["heirs"] = heirs
    out["total_tax"] = sum(h["tax"] or 0 for h in heirs)
    out["received"] = sum(h["estate"] + h["av"] for h in heirs)
    out["tax_rate"] = out["total_tax"] / out["received"] if out["received"] else 0.0
    out["prior"] = prior
    out["home_cut"] = home_cut
    out["dutreil_cut"] = dutreil_cut
    # Can the heirs pay the tax? Cash and investments in the estate, plus assurance-vie received
    out["liquid"] = e["liquid"]
    out["cash_short"] = out["total_tax"] > e["liquid"] + sum(h["av"] for h in heirs if h["role"] != "marriage")
    return out


def two_deaths(c: ClientFile, who: int = 0, year: int = 2026) -> list:
    """Married couple with children: total tax of the two deaths, for each choice of the surviving spouse.
    Simplified: values do not change between the two deaths; usufruct ends at the second death without tax."""
    prof = c.profile
    if prof.union != "marriage" or not prof.children or len(prof.people) < 2:
        return []
    survivor = 1 - who
    own = estate_of(c, survivor)
    rows = []
    for opt in options_for(c) or ["quarter"]:
        first = simulate(c, who, opt, year)
        spouse = next((h for h in first["heirs"] if h["role"] == "marriage"), None)
        u = usufruct_share(prof.people[survivor].age)
        full = 0.0
        if spouse:
            full = {"usufruct": 0.0, "dv_usufruct": 0.0, "dv_mix": 0.25 * first["estate"]}.get(opt, spouse["estate"])
            full += spouse["av"]
        second_estate = own["estate"] + full
        kids = prof.children
        prior = prior_gifts_per_child(c, prof.people[survivor].name, year)
        per_child = second_estate / kids
        av_child = own["av"] / kids if prof.av_beneficiary == "children" else 0.0
        second = kids * (ligne_directe_tax(per_child, prior) + av_tax_990i(av_child))
        rows.append({"option": opt, "first": first["total_tax"], "second": round(second), "total": first["total_tax"] + round(second),
                     "usufruct_value": u})
    best = min(rows, key=lambda r: r["total"])
    for r in rows:
        r["best"] = r is best
    return rows


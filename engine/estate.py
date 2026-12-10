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
    estate, av, home = 0.0, 0.0, 0.0
    for a in c.statement.accounts if c.statement else []:
        part = _share(a.owner, person.name)
        if a.account_type in ("assurance_vie", "per"):
            av += a.total_value * part
        else:
            estate += a.total_value * part
    for p in c.profile.real_estate:
        estate += p.value * _share(p.owner, person.name)
        if p.kind == "main_home" and not p.via_sci:
            home += p.value * _share(p.owner, person.name)
    debts = sum(d.remaining * _share(d.owner, person.name) for d in c.profile.debts)
    return {"person": person, "estate": max(estate - debts, 0.0), "gross": estate, "debts": debts, "av": av,
            "home": home}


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


def simulate(c: ClientFile, who: int = 0, option: str = "quarter", year: int = 2026) -> dict:
    """option: see options_for(). Returns heirs with what they receive and the tax."""
    e = estate_of(c, who)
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
    ratio = (estate - home_cut) / estate if estate else 1.0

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
        if role in ("marriage", "pacs"):
            tax = 0.0
        elif role == "cohabiting":
            allow, rate = N("other_heir_rate")
            tax = max(taxable - allow, 0) * rate + av_tax_990i(av)
        elif role == "child":
            extra = N("disabled_allowance") if (prof.disabled_child and label == 1) else 0.0
            tax = ligne_directe_tax(taxable, prior, extra) + av_tax_990i(av)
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
            tax = 0.0 if role in ("marriage", "pacs") else av_tax_990i(av)
            heirs.insert(0, {"who": label, "role": role, "estate": 0.0, "av": av, "tax": round(tax)})
    out["heirs"] = heirs
    out["total_tax"] = sum(h["tax"] or 0 for h in heirs)
    out["received"] = sum(h["estate"] + h["av"] for h in heirs)
    out["tax_rate"] = out["total_tax"] / out["received"] if out["received"] else 0.0
    out["prior"] = prior
    out["home_cut"] = home_cut
    return out

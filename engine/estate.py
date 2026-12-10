"""
INHERITANCE MAP (carte de succession): if one person dies today, who receives what, and how much tax?

Simplified on purpose (a first-meeting tool; the notary does the real calculation):
  - The estate = what the person owns alone + half of what is owned together, minus half of joint debts.
  - Assurance-vie and PER are OUTSIDE the estate: they go to the beneficiaries named in the contract
    (art. 990 I). We assume the money was paid in before age 70.
  - Married, no will: the spouse chooses 1/4 in full ownership or the usufruct of everything
    (when all children are common). Children share the rest.
  - PACS partner: inherits NOTHING without a will. With a will, we give the partner the part that is free
    (quotité disponible). Pays no inheritance tax.
  - Unmarried partner: same as PACS for the will, but pays 60% tax after a 1,594 € allowance.
  - Children: 100,000 € allowance each, then the scale from 5% to 45%.
  - No children: not covered here (parents, brothers and sisters have their own rules): see a notary.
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


def estate_of(c: ClientFile, who: int) -> dict:
    person = c.profile.people[who]
    estate, av = 0.0, 0.0
    for a in c.statement.accounts if c.statement else []:
        part = _share(a.owner, person.name)
        if a.account_type in ("assurance_vie", "per"):
            av += a.total_value * part
        else:
            estate += a.total_value * part
    for p in c.profile.real_estate:
        estate += p.value * _share(p.owner, person.name)
    debts = sum(d.remaining * _share(d.owner, person.name) for d in c.profile.debts)
    return {"person": person, "estate": max(estate - debts, 0.0), "gross": estate, "debts": debts, "av": av}


def simulate(c: ClientFile, who: int = 0, option: str = "quarter") -> dict:
    """option for a married spouse without will: 'quarter' (1/4 full ownership) or 'usufruct' (usufruct of all)."""
    e = estate_of(c, who)
    prof = c.profile
    kids = prof.children
    partner = prof.people[1 - who] if len(prof.people) > 1 else None
    union = prof.union or ("single" if not partner else "marriage")
    out = {**e, "union": union, "kids": kids, "heirs": [], "covered": True, "option": option,
           "partner_unprotected": bool(partner) and union in ("pacs", "cohabiting") and not prof.has_will}
    if kids == 0 and not (partner and union == "marriage"):
        out["covered"] = False
        return out
    estate = e["estate"]
    heirs = []
    to_partner, partner_tax, kids_value = 0.0, 0.0, estate
    reserve = N("reserve_children").get(min(kids, 3), 0) if kids else 0
    free_part = 1 - reserve
    if partner and union == "marriage":
        if kids == 0:
            to_partner, kids_value = estate, 0.0
        elif option == "usufruct":
            to_partner = estate * usufruct_share(partner.age)     # value of the usufruct
            kids_value = estate - to_partner                      # children get the bare ownership
        else:
            to_partner = estate * N("spouse_legal_share")
            kids_value = estate - to_partner
    elif partner and union in ("pacs", "cohabiting") and prof.has_will:
        to_partner = estate * free_part
        kids_value = estate - to_partner
        if union == "cohabiting":
            allow, rate = N("other_heir_rate")
            partner_tax = max(to_partner - allow, 0) * rate
    # Assurance-vie: by the beneficiary clause
    av_partner, av_kids = 0.0, 0.0
    if prof.av_beneficiary == "spouse" and partner:
        av_partner = e["av"]
    elif kids:
        av_kids = e["av"]
    av_partner_tax = av_tax_990i(av_partner) if union == "cohabiting" else 0.0
    if partner and (to_partner or av_partner):
        heirs.append({"who": partner.name, "role": union, "estate": to_partner, "av": av_partner,
                      "tax": round(partner_tax + av_partner_tax)})
    for i in range(kids):
        share = kids_value / kids
        av_share = av_kids / kids
        heirs.append({"who": i + 1, "role": "child", "estate": share, "av": av_share,
                      "tax": round(child_tax(share) + av_tax_990i(av_share))})
    out["heirs"] = heirs
    out["total_tax"] = sum(h["tax"] for h in heirs)
    received = sum(h["estate"] + h["av"] for h in heirs)
    out["received"] = received
    out["tax_rate"] = out["total_tax"] / received if received else 0.0
    return out

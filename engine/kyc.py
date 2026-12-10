"""
KNOW YOUR CLIENT (KYC) AND ANTI MONEY LAUNDERING (LCB-FT): is the client file complete?

A private bank cannot open the relationship, or advise, before the file is complete:
  1. Identity       valid ID with a photo, proof of address, job          (CMF L561-5, R561-5)
  2. Tax residence  countries of tax residence, tax number abroad,
                    US person or not (FATCA)                             (CGI 1649 AC, FATCA agreement 2013)
  3. Origin         why the client comes, how the wealth was built,
                    where the money brought comes from, with a proof     (CMF L561-5-1)
  4. Exposure       politically exposed person (PEP), sanctions lists    (CMF L561-10, R561-18)
  5. Family         union, marriage contract, heirs                     (needed for advice and inheritance)
  6. Investor       MiFID II questionnaire, less than 2 years old         (ESMA guidelines 2022)

The app lists what is missing and gives a score. It does not decide alone: the compliance team does.
"""
from datetime import date

from .schema import ClientFile
from .sources import N

SECTIONS = ["identity", "tax", "origin", "exposure", "family", "investor"]


def _expired(iso, today):
    try:
        return date.fromisoformat(iso) < today
    except (TypeError, ValueError):
        return False


def check(c: ClientFile, today: date = None) -> dict:
    today = today or date.today()
    pr = c.profile
    ob = pr.onboarding
    items = {s: [] for s in SECTIONS}            # (key, ok, who)
    expired = []
    for p in pr.people:
        k = p.kyc
        first = p.name.split()[0]
        id_ok = bool(k and k.id_doc and k.id_expiry) and not _expired(k.id_expiry, today)
        if k and k.id_expiry and _expired(k.id_expiry, today):
            expired.append(p.name)
        items["identity"] += [("id", id_ok, first), ("address", bool(k and k.address_proof), first),
                              ("job", bool(k and k.profession), first), ("job_status", bool(k and k.job_status), first)]
        if k and k.job_status == "company_owner":
            mine = [b for b in pr.businesses if b.owner.lower() in ("joint", p.name.lower())]
            items["identity"].append(("company", bool(mine), first))
        abroad = bool(k and any(r != "FR" for r in k.tax_residence))
        items["tax"] += [("residence", bool(k and k.tax_residence), first),
                         ("us", bool(k and k.us_person is not None), first)]
        if abroad or (k and k.us_person):
            items["tax"].append(("tin", bool(k and k.tin), first))
        if "US" in p.nationalities:
            items["tax"].append(("us_match", bool(k and k.us_person), first))
        items["exposure"] += [("pep", bool(k and k.pep), first), ("sanctions", bool(k and k.sanctions_checked), first)]
    items["origin"] = [("purpose", bool(ob and ob.purpose), ""), ("wealth", bool(ob and ob.wealth_origin), ""),
                       ("funds", bool(ob and ob.funds_origin), ""), ("proof", bool(ob and ob.funds_proof), "")]
    items["family"] = [("union", pr.union is not None, "")]
    if pr.union == "marriage":
        items["family"].append(("regime", pr.regime is not None, ""))
    if not pr.children:
        items["family"].append(("parents", pr.parents_alive is not None and pr.siblings is not None, ""))
    items["family"].append(("budget", pr.budget is not None, ""))
    r = pr.risk
    fresh = False
    if r and r.date:
        try:
            age_m = (today - date.fromisoformat(r.date)).days / 30.4
            fresh = age_m <= N("kyc_review_months")
        except ValueError:
            pass
    items["investor"] = [("questionnaire", r is not None, ""), ("full", bool(r and r.products and r.quiz), ""),
                         ("fresh", fresh, "")]
    done = sum(ok for s in items.values() for _, ok, _ in s)
    total = sum(len(s) for s in items.values())
    reasons = []
    peps = [p.name for p in pr.people if p.kyc and p.kyc.pep in ("pep", "family", "associate")]
    if peps:
        reasons.append(("pep", ", ".join(peps)))
    if ob and ob.funds_amount and not ob.funds_proof:
        reasons.append(("no_proof", ""))
    us = [p.name for p in pr.people if (p.kyc and p.kyc.us_person) or "US" in p.nationalities]
    abroad = [p.name for p in pr.people if p.kyc and any(x != "FR" for x in p.kyc.tax_residence)]
    return {"items": items, "done": done, "total": total, "score": done / total if total else 0.0,
            "missing": [(s, k, w) for s in SECTIONS for k, ok, w in items[s] if not ok],
            "expired": expired, "enhanced": bool(peps), "reasons": reasons, "us": us, "abroad": abroad}

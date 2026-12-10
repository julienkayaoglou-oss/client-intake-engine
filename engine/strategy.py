"""
STRUCTURING IDEAS (pistes patrimoniales): what a private banker would suggest to study, given THIS client.

Each idea is checked against the client's facts (family, real estate, company, assurance-vie, ages, estimated tax).
It returns the numbers that make it relevant. The texts are in ui_text (key "strat").
The app never says "do it": every idea is "to study with the notary or a tax lawyer".
"""
from .estate import prior_gifts_per_child, simulate, two_deaths, usufruct_share
from .schema import ClientFile
from .sources import N


def ideas(c: ClientFile, year: int = 2026) -> list:
    pr = c.profile
    out = []
    kids = pr.children
    married = pr.union == "marriage" and len(pr.people) == 2
    ages = [p.age for p in pr.people]
    base = simulate(c, 0)
    tax = base.get("total_tax", 0)

    def add(key, sources, **values):
        out.append({"key": key, "values": values, "sources": sources})

    if married and kids and not pr.dernier_vivant and pr.regime != "universelle":
        add("dernier_vivant", ["dernier_vivant_free", "blended_family_spouse"],
            blended=bool(pr.children_other_union))
    if len(pr.people) == 2 and pr.union in ("pacs", "cohabiting") and not pr.has_will:
        add("will", ["spouse_legal_share", "other_heir_rate"])
    if base.get("cash_short"):
        add("cash_for_tax", ["av_allowance_before_70"], tax=tax, liquid=base["liquid"])
    if kids and tax > 0 and min(ages) < 80:
        left = [max(N("donation_child_allowance") - prior_gifts_per_child(c, p.name, year), 0) for p in pr.people]
        if sum(left):
            add("gifts_now", ["donation_child_allowance", "gift_recall_years"],
                per=sum(left) / len(left), n=kids, g=len(pr.people), total=sum(left) * kids,
                used=any(x < N("donation_child_allowance") for x in left))
    if not kids and pr.union not in ("marriage",):
        add("single_av", ["av_allowance_before_70", "siblings_rate"])
    if kids and max(ages) >= 50 and (pr.real_estate or tax > 0):
        age = max(ages)
        bare = 1 - usufruct_share(age)
        add("bare_ownership", ["usufruct_scale", "donation_child_allowance"],
            age=age, bare=bare, value=N("donation_child_allowance") / bare)
    rentals = [p for p in pr.real_estate if p.kind in ("rental", "second_home") and not p.via_sci]
    if kids and rentals and sum(p.value for p in rentals) >= 200_000:
        add("sci", ["sci_family", "ifi_main_home_allowance"],
            props=", ".join(p.name for p in rentals), value=sum(p.value for p in rentals))
    if kids >= 2:
        add("donation_partage", ["donation_partage"], n=kids)
    for b in pr.businesses:
        owner = next((i for i, p in enumerate(pr.people) if p.name.lower() == b.owner.lower()), 0)
        if kids and not b.dutreil:
            saving = simulate(c, owner).get("total_tax", 0) - simulate(c, owner, dutreil=True).get("total_tax", 0)
            add("dutreil", ["dutreil"], name=b.name, value=b.value, who=pr.people[owner].name, saving=saving)
        add("holding", ["apport_cession"], name=b.name)
    if married and kids and pr.av_beneficiary == "spouse" and base.get("av", 0) >= N("av_allowance_before_70"):
        add("av_clause", ["av_990i_rates"], av=base["av"])
    if any(a >= 70 for a in ages):
        add("av_after_70", ["av_757b"])
    if married and kids and pr.regime == "universelle":
        add("universal", ["donation_child_allowance"])
    deaths = two_deaths(c, 0, year)
    if len(deaths) > 1:
        best = next(r for r in deaths if r["best"])
        worst = max(deaths, key=lambda r: r["total"])
        if worst["total"] > best["total"]:
            add("two_deaths", ["usufruct_scale"], best=best["option"], total=best["total"], worst=worst["total"])
    return out

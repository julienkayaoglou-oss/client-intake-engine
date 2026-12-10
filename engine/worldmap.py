"""
PERSONAL MAP (cartographie de la sphère personnelle): the client's world on one picture.

People (the couple, children, parents, brothers and sisters), what each one owns (alone or together),
the loans on each asset, and who receives each assurance-vie at death.
Drawn with Graphviz (the DOT language): we only describe boxes and links, the browser draws them.
"""
from .i18n import money
from .schema import ClientFile

INK, BAND, SOFT, LAV, SKY, LOAN, MUTED = "#232d78", "#2f3c96", "#e6e9fc", "#ece7fb", "#e3eefb", "#b5651d", "#6b7280"
FONT = "Plus Jakarta Sans, Helvetica, Arial, sans-serif"


def _q(text: str) -> str:
    return '"' + str(text).replace("\\", "\\\\").replace('"', "'").replace("\n", "\\n") + '"'


def _owner_ids(owner: str, people: list) -> list:
    o = (owner or "").strip().lower()
    if o in ("joint", "") or "&" in o or " et " in o or " and " in o:
        return [f"p{i}" for i in range(len(people))]
    ids = [f"p{i}" for i, p in enumerate(people) if p.name.strip().lower() == o]
    return ids or [f"p{i}" for i in range(len(people))]


def dot(c: ClientFile, lang: str, ui: dict, kinds: dict, accounts: dict) -> str:
    """ui: texts (map_* UI entries and union and regime options, already in the right language);
    kinds: real estate labels; accounts: account type labels.
    Layout from left to right: family (parents, children) | the couple | what they own | loans."""
    pr = c.profile
    n_people = len(pr.people)
    L = ['digraph G { rankdir=LR; bgcolor="transparent"; nodesep=0.22; ranksep=0.75; pad=0.15; newrank=true;',
         f'node [shape=box, style="rounded,filled", fontname={_q(FONT)}, fontsize=14, color="#c9cff3", '
         f'fillcolor="white", fontcolor="#1f2433", penwidth=1, margin="0.18,0.08"];',
         f'edge [fontname={_q(FONT)}, fontsize=12, color="#aab2e3", fontcolor={_q(MUTED)}, arrowsize=0.55];',
         f'graph [fontname={_q(FONT)}, fontsize=13, fontcolor={_q(MUTED)}, labeljust=l, style="rounded", color="#e2e5f5"];']
    # Column 1: family (parents, brothers and sisters, children). Edges point to the people, drawn without arrows.
    L.append('subgraph cluster_family { label=' + _q(ui["map_family"]) + '; ')
    fam = []
    if pr.parents_alive is not None:
        fam.append(ui["map_parents"].format(n=pr.parents_alive))
    if pr.siblings is not None:
        fam.append(ui["map_siblings"].format(n=pr.siblings))
    if fam:
        L.append(f'fam [label={_q(chr(10).join(fam))}, fillcolor="#f6f7fc", color="#e2e5f5", fontcolor={_q(MUTED)}];')
    for n in range(1, pr.children + 1):
        other = n > pr.children - pr.children_other_union
        label = (ui["map_child_other"] if other else ui["map_child"]).format(n=n)
        L.append(f'k{n} [label={_q(label)}, fillcolor={_q(SOFT)}, color={_q(SOFT)}];')
    if not fam and not pr.children:
        L.append(f'none [label={_q(ui["map_no_family"])}, fillcolor="#f6f7fc", color="#e2e5f5", fontcolor={_q(MUTED)}];')
    L.append('}')
    if fam:
        L.append('fam -> p0 [arrowhead=none, style=dotted];')
    for n in range(1, pr.children + 1):
        other = n > pr.children - pr.children_other_union
        for i in ([0] if other else range(n_people)):
            L.append(f'k{n} -> p{i} [arrowhead=none, color="#c9cff3"];')
    # Column 2: the people of the household
    L.append('subgraph cluster_people { label=' + _q(ui["map_household"]) + '; ')
    for i, p in enumerate(pr.people):
        tags = []
        k = p.kyc
        if (k and k.us_person) or "US" in p.nationalities:
            tags.append(ui["map_us"])
        if k and k.pep in ("pep", "family", "associate"):
            tags.append(ui["map_pep"])
        sub = ui["map_years"].format(n=p.age) + (" · " + " · ".join(tags) if tags else "")
        L.append(f'p{i} [label={_q(p.name + chr(10) + sub)}, fillcolor={_q(BAND)}, color={_q(BAND)}, fontcolor="white", fontsize=15];')
    if n_people == 2:
        u = ui["union_opts"].get(pr.union or "", "")
        if pr.union == "marriage" and pr.regime:
            u += chr(10) + ui["regime_opts"][pr.regime].split(",")[0].split("(")[0].strip()
        extra = [x for x, on in ((ui["map_will"], pr.has_will), (ui["map_dv"], pr.dernier_vivant)) if on]
        if extra:
            u += chr(10) + " · ".join(extra)
        L.append(f'joint [label={_q(u)}, shape=ellipse, style="filled", fillcolor="white", color={_q(INK)}, fontsize=13];')
    L.append('}')
    if n_people == 2:
        L.append(f'p0 -> joint [arrowhead=none, color={_q(INK)}]; p1 -> joint [arrowhead=none, color={_q(INK)}];')

    def owner_edges(node, owner):
        ids = _owner_ids(owner, pr.people)
        if len(ids) > 1:
            return [f'joint -> {node};']
        return [f'{ids[0]} -> {node};']

    def beneficiary(owner):
        ids = _owner_ids(owner, pr.people)
        if pr.av_beneficiary == "spouse" and n_people == 2 and len(ids) == 1:
            return pr.people[1 - int(ids[0][1:])].name.split()[0]
        if pr.av_beneficiary == "children" and pr.children:
            return ui["map_children"]
        return ui["map_other"] if pr.av_beneficiary == "other" else ""

    # Column 3: what they own
    L.append('subgraph cluster_fin { label=' + _q(ui["map_fin"]) + '; ')
    edges = []
    for j, a in enumerate(c.statement.accounts if c.statement else []):
        node = f"a{j}"
        kind = accounts.get(a.account_type, "")
        show_kind = kind and kind.lower().split()[0] not in a.account_name.lower()
        label = a.account_name + chr(10) + (kind + " · " if show_kind else "") + money(a.total_value, lang)
        wrapper = a.account_type in ("assurance_vie", "per")
        if wrapper and beneficiary(a.owner):
            label += chr(10) + ui["map_benef"].format(b=beneficiary(a.owner))
        L.append(f'{node} [label={_q(label)}, fillcolor={_q("white" if wrapper else LAV)}, '
                 f'color={_q(INK if wrapper else LAV)}];')
        edges += owner_edges(node, a.owner)
    L.append('}')
    if pr.real_estate:
        L.append('subgraph cluster_re { label=' + _q(ui["map_re"]) + '; ')
        for j, prop in enumerate(pr.real_estate):
            sub = kinds.get(prop.kind, "") + " · " + money(prop.value, lang)
            if prop.rent_year:
                sub += chr(10) + ui["map_rent"].format(r=money(prop.rent_year, lang))
            L.append(f'r{j} [label={_q(prop.name + chr(10) + sub)}, fillcolor={_q(SKY)}, color={_q(SKY)}];')
            edges += owner_edges(f"r{j}", prop.owner)
        L.append('}')
    L += edges
    # Column 4: loans
    for j, d in enumerate(pr.debts):
        node = f"d{j}"
        L.append(f'{node} [label={_q(d.name + chr(10) + "-" + money(d.remaining, lang))}, fillcolor="#fbf1e6", color="#f0d9bf"];')
        target = next((f"r{i}" for i, p in enumerate(pr.real_estate) if p.name == d.property), None)
        if target:
            L.append(f'{target} -> {node} [color={_q(LOAN)}, arrowhead=none, penwidth=1.3];')
        else:
            L += [e.replace(";", f' [color={_q(LOAN)}, arrowhead=none];') for e in owner_edges(node, d.owner)]
    L.append("}")
    return "\n".join(L)

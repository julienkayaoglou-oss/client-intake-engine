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


# ---------------------------------------------------------------------------------------------
# INTERACTIVE MAP. Same facts as dot(), but drawn in the browser with plain SVG and JavaScript
# (no outside library): hover an element to light up its links, click it to read its details,
# and switch groups on or off with the buttons on top.
# ---------------------------------------------------------------------------------------------
import json as _json

COLS = ["family", "people", "assets", "loans"]


def graph(c: ClientFile, lang: str, ui: dict, kinds: dict, accounts: dict, jobs: dict) -> dict:
    """The map as plain data: nodes (with column, group, style, text, details) and links."""
    pr = c.profile
    n_people = len(pr.people)
    nodes, links = [], []

    def node(id_, col, group, style, title, sub="", details=(), value=None):
        nodes.append({"id": id_, "col": col, "group": group, "style": style, "title": title, "sub": sub,
                      "details": [d for d in details if d], "value": value})

    def owners(owner):
        ids = _owner_ids(owner, pr.people)
        return ["joint"] if len(ids) > 1 and n_people == 2 else ids

    def owner_name(owner):
        ids = owners(owner)
        return ui["map_joint"] if ids == ["joint"] else pr.people[int(ids[0][1:])].name

    alone = {f"p{i}": 0.0 for i in range(n_people)}
    together = 0.0

    def count(owner, v):
        nonlocal together
        ids = owners(owner)
        if ids == ["joint"]:
            together += v
        else:
            alone[ids[0]] += v

    # Family column
    if pr.parents_alive is not None or pr.siblings is not None:
        fam = [ui["map_parents"].format(n=pr.parents_alive)] if pr.parents_alive is not None else []
        if pr.siblings is not None:
            fam.append(ui["map_siblings"].format(n=pr.siblings))
        node("fam", "family", "family", "quiet", ui["map_origin"], " · ".join(fam), fam)
        links.append({"a": "fam", "b": "p0", "kind": "family"})
    for n in range(1, pr.children + 1):
        other = n > pr.children - pr.children_other_union
        title = (ui["map_child_other"] if other else ui["map_child"]).format(n=n)
        det = [ui["map_d_other"] if other else ui["map_d_common"]]
        if pr.disabled_child and n == 1:
            det.append(ui["map_d_disabled"])
        node(f"k{n}", "family", "family", "child", title, "", det)
        for i in ([0] if other else range(n_people)):
            links.append({"a": f"k{n}", "b": f"p{i}", "kind": "family"})
    if not any(x["col"] == "family" for x in nodes):
        node("none", "family", "family", "quiet", ui["map_no_family"])

    # Assets column: accounts, real estate, companies
    def benef(owner):
        ids = _owner_ids(owner, pr.people)
        if pr.av_beneficiary == "spouse" and n_people == 2 and len(ids) == 1:
            return pr.people[1 - int(ids[0][1:])].name.split()[0]
        if pr.av_beneficiary == "children" and pr.children:
            return ui["map_children"]
        return ui["map_other"] if pr.av_beneficiary == "other" else ""

    for j, a in enumerate(c.statement.accounts if c.statement else []):
        wrapper = a.account_type in ("assurance_vie", "per")
        kind = accounts.get(a.account_type, "")
        b = benef(a.owner) if wrapper else ""
        node(f"a{j}", "assets", "fin", "wrapper" if wrapper else "account", a.account_name,
             money(a.total_value, lang), [kind, ui["map_d_owner"].format(o=owner_name(a.owner)),
                                         ui["map_d_lines"].format(n=len(a.positions)) if a.positions else "",
                                         ui["map_benef"].format(b=b).capitalize() if b else ""], a.total_value)
        for o in owners(a.owner):
            links.append({"a": o, "b": f"a{j}", "kind": "own"})
        count(a.owner, a.total_value)
    for j, p in enumerate(pr.real_estate):
        node(f"r{j}", "assets", "re", "estate", p.name, money(p.value, lang),
             [kinds.get(p.kind, ""), ui["map_d_owner"].format(o=owner_name(p.owner)),
              ui["map_rent"].format(r=money(p.rent_year, lang)).capitalize() if p.rent_year else "",
              ui["map_d_sci"] if getattr(p, "via_sci", False) else ""], p.value)
        for o in owners(p.owner):
            links.append({"a": o, "b": f"r{j}", "kind": "own"})
        count(p.owner, p.value)
    for j, bz in enumerate(pr.businesses):
        node(f"b{j}", "assets", "biz", "company", bz.name, money(bz.value, lang),
             [f"{bz.legal_form} · {ui['map_d_share'].format(s=round(bz.share * 100))}",
              ui["map_d_owner"].format(o=owner_name(bz.owner)),
              ui["map_d_runs"] if bz.runs_it else ui["map_d_not_runs"],
              ui["map_d_dutreil"] if bz.dutreil else ""], bz.value)
        for o in owners(bz.owner):
            links.append({"a": o, "b": f"b{j}", "kind": "own"})
        count(bz.owner, bz.value)

    # Loans column
    for j, d in enumerate(pr.debts):
        target = next((f"r{i}" for i, p in enumerate(pr.real_estate) if p.name == d.property), None)
        node(f"d{j}", "loans", "loan", "loan", d.name, "-" + money(d.remaining, lang),
             [ui["map_d_monthly"].format(m=money(d.monthly, lang)) if d.monthly else "",
              ui["map_d_end"].format(y=d.end_year) if d.end_year else "",
              ui["map_d_for"].format(p=d.property) if target else ui["map_d_owner"].format(o=owner_name(d.owner))],
             -d.remaining)
        if target:
            links.append({"a": target, "b": f"d{j}", "kind": "loan"})
        else:
            for o in owners(d.owner):
                links.append({"a": o, "b": f"d{j}", "kind": "loan"})

    # People column (built last: it shows what each one owns)
    for i, p in enumerate(pr.people):
        k = p.kyc
        tags = []
        if (k and k.us_person) or "US" in p.nationalities:
            tags.append(ui["map_us"])
        if k and k.pep in ("pep", "family", "associate"):
            tags.append(ui["map_pep"])
        job = jobs.get(k.job_status) if k and k.job_status else ""
        sub = ui["map_years"].format(n=p.age) + (" · " + job if job else "")
        det = [ui["map_d_nat"].format(n=", ".join(p.nationalities)),
               (f"{job} · {k.employer}" + (f" ({k.job_since})" if k.job_since else "")) if job and k.employer else "",
               ui["map_alone"].format(v=money(alone[f"p{i}"], lang)), " · ".join(tags)]
        node(f"p{i}", "people", "people", "person", p.name, sub, det)
        nodes[-1]["tags"] = tags
    if n_people == 2:
        u = ui["union_opts"].get(pr.union or "", "")
        det = [u]
        if pr.union == "marriage" and pr.regime:
            det.append(ui["regime_opts"][pr.regime])
        det += [ui["map_will"] if pr.has_will else "", ui["map_dv"] if pr.dernier_vivant else "",
                ui["map_together"].format(v=money(together, lang))]
        node("joint", "people", "people", "joint", u, money(together, lang), det)
        _j = nodes.pop()
        nodes.insert(len(nodes) - 1, _j)  # the couple sits between the two people
        links += [{"a": "p0", "b": "joint", "kind": "couple"}, {"a": "p1", "b": "joint", "kind": "couple"}]
    return {"cols": COLS, "nodes": nodes, "links": links}


NODE_H, GAP, HEAD, SUB = 56, 10, 30, 24


def height(g: dict) -> int:
    """Height of the drawing in pixels, so Streamlit can size the frame."""
    def col_h(col):
        ns = [n for n in g["nodes"] if n["col"] == col]
        groups = len({n["group"] for n in ns}) if col == "assets" else 0
        return len(ns) * (NODE_H + GAP) + groups * SUB
    return HEAD + max(col_h(c) for c in COLS) + 16


TEMPLATE = r"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600&display=swap">
<style>
*{box-sizing:border-box} body{margin:0;font-family:"Plus Jakarta Sans",Helvetica,Arial,sans-serif;color:#1f2433;background:white}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin:2px 0 10px 0}
.chip{border:1px solid #c9cff3;background:#f6f7fc;color:#2f3c96;border-radius:999px;padding:5px 12px;font-size:13px;cursor:pointer;font-family:inherit}
.chip.off{background:white;color:#9aa1b5;border-color:#e2e5f5;text-decoration:line-through}
.chip .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;vertical-align:0}
svg{display:block;width:100%;overflow:visible}
.head{font-size:12px;fill:#6b7280;font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.n{cursor:pointer;transition:opacity .15s}
.n rect{transition:stroke-width .15s}
.n .t{font-size:13.5px;font-weight:600}
.n .s{font-size:12px}
.l{fill:none;transition:opacity .15s}
.dim{opacity:.18}
.sel rect{stroke-width:2.5px}
.panel{margin-top:10px;border:1px solid #e2e5f5;border-radius:12px;padding:12px 16px;min-height:74px;background:#fbfbfe;font-size:13.5px}
.panel b{font-size:15px;color:#232d78} .panel .hint{color:#6b7280}
.panel ul{margin:6px 0 0 0;padding-left:18px} .panel li{margin:2px 0}
</style></head><body>
<div class="bar" id="bar"></div>
<svg id="map"></svg>
<div class="panel" id="panel"><span class="hint">__HINT__</span></div>
<script>
const G = __DATA__, T = __TEXT__;
const H = __NODEH__, GAP = __GAP__, HEAD = __HEAD__, SUB = __SUB__;
const STY = {
  person:{f:"#2f3c96",s:"#2f3c96",t:"#ffffff",u:"#dfe3ff"}, joint:{f:"#ffffff",s:"#232d78",t:"#232d78",u:"#4a5578"},
  quiet:{f:"#f6f7fc",s:"#e2e5f5",t:"#4a5578",u:"#6b7280"}, child:{f:"#e6e9fc",s:"#e6e9fc",t:"#1f2433",u:"#4a5578"},
  account:{f:"#ece7fb",s:"#ece7fb",t:"#1f2433",u:"#4a5578"}, wrapper:{f:"#ffffff",s:"#3d4fb8",t:"#1f2433",u:"#4a5578"},
  estate:{f:"#e3eefb",s:"#e3eefb",t:"#1f2433",u:"#4a5578"}, company:{f:"#eef0f6",s:"#b9c0dc",t:"#1f2433",u:"#4a5578"},
  loan:{f:"#fbf1e6",s:"#f0d9bf",t:"#7a4512",u:"#9a5a1c"}};
const LINK = {family:"#c9cff3", own:"#aab2e3", couple:"#232d78", loan:"#b5651d"};
const GROUPS = [["family",T.family,"#9aa6e6"],["fin",T.fin,"#b3a4ec"],["re",T.re,"#93bbe9"],["biz",T.biz,"#8f98c4"],["loan",T.loans,"#e0a971"]]
  .filter(g => G.nodes.some(n => n.group === g[0]));
const off = new Set(); let selected = null;
const bar = document.getElementById("bar");
GROUPS.forEach(([k, label, col]) => {
  const b = document.createElement("button"); b.className = "chip";
  b.innerHTML = '<span class="dot" style="background:' + col + '"></span>' + label;
  b.onclick = () => { off.has(k) ? off.delete(k) : off.add(k); b.classList.toggle("off"); draw(); };
  bar.appendChild(b);
});
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent){ const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function fit(text, max){ return text.length > max ? text.slice(0, max - 1) + "…" : text; }
function draw(){
  const svg = document.getElementById("map"); svg.innerHTML = "";
  const W = svg.clientWidth || 900;
  const vis = G.nodes.filter(n => !off.has(n.group));
  const WEIGHT = {family: .85, people: 1.05, assets: 1.15, loans: .95};
  const used = G.cols.filter(c => vis.some(n => n.col === c) || c === "people");
  const unit = W / used.reduce((a, c) => a + WEIGHT[c], 0), X = {}, NW = {};
  let acc = 0; used.forEach(c => { X[c] = acc; NW[c] = unit * WEIGHT[c] - 40; acc += unit * WEIGHT[c]; });
  const ids = new Set(vis.map(n => n.id)), pos = {};
  let maxY = HEAD + H;
  const subs = [];
  used.forEach(c => {
    let y = HEAD, last = null;
    vis.filter(n => n.col === c).forEach(n => {
      if (c === "assets" && n.group !== last) { subs.push([X[c] + 6, y + 14, T[n.group]]); y += SUB; last = n.group; }
      pos[n.id] = {x: X[c] + 4, y, w: NW[c], n}; y += H + GAP;
    });
    maxY = Math.max(maxY, y);
  });
  svg.setAttribute("height", maxY + 4);
  used.forEach(c => el("text", {x: X[c] + 6, y: 16, class: "head"}, svg).textContent = T.cols[c]);
  subs.forEach(([x, y, t]) => el("text", {x, y, "font-size": 12, fill: "#3d4fb8", "font-weight": 600}, svg).textContent = t);
  const lg = el("g", {}, svg), ng = el("g", {}, svg);
  const lines = [];
  G.links.forEach(l => {
    if (!ids.has(l.a) || !ids.has(l.b)) return;
    const A = pos[l.a], B = pos[l.b]; let x1, y1, x2, y2;
    if (A.n.col === B.n.col) { x1 = A.x + 28; y1 = A.y + (A.y < B.y ? H : 0); x2 = B.x + 28; y2 = B.y + (A.y < B.y ? 0 : H);
      const p = el("path", {d: `M${x1},${y1} L${x2},${y2}`, class: "l", stroke: LINK[l.kind], "stroke-width": 2}, lg); lines.push([p, l]); return; }
    const L = A.x < B.x ? A : B, R = A.x < B.x ? B : A;
    x1 = L.x + L.w; y1 = L.y + H / 2; x2 = R.x; y2 = R.y + H / 2; const m = (x2 - x1) / 2;
    const p = el("path", {d: `M${x1},${y1} C${x1 + m},${y1} ${x2 - m},${y2} ${x2},${y2}`, class: "l", stroke: LINK[l.kind],
      "stroke-width": l.kind === "loan" ? 2 : 1.6, "stroke-dasharray": l.kind === "family" ? "4 4" : ""}, lg);
    lines.push([p, l]);
  });
  const boxes = {};
  vis.forEach(n => {
    const P = pos[n.id], s = STY[n.style] || STY.quiet, nw = P.w;
    const g = el("g", {class: "n", transform: `translate(${P.x},${P.y})`}, ng);
    el("rect", {width: nw, height: H, rx: n.style === "joint" ? H / 2 : 10, fill: s.f, stroke: s.s, "stroke-width": 1.2}, g);
    const pad = n.style === "joint" ? 18 : 12, chars = Math.floor((nw - pad * 2) / 7.4);
    el("text", {x: pad, y: 23, class: "t", fill: s.t}, g).textContent = fit(n.title, chars);
    el("text", {x: pad, y: 42, class: "s", fill: s.u}, g).textContent = fit(n.sub || "", chars + 3);
    (n.tags || []).forEach((tg, i) => {
      const w = tg.length * 7 + 12, x = nw - 8 - (i + 1) * (w + 4);
      el("rect", {x, y: 7, width: w, height: 18, rx: 9, fill: "#ffffff", opacity: .92}, g);
      el("text", {x: x + 6, y: 20, "font-size": 11, "font-weight": 600, fill: "#2f3c96"}, g).textContent = tg;
    });
    g.onmouseenter = () => focus(n.id); g.onmouseleave = () => focus(selected);
    g.onclick = () => { selected = selected === n.id ? null : n.id; show(selected); focus(selected); };
    boxes[n.id] = g;
  });
  function near(id){ const s = new Set([id]); G.links.forEach(l => { if (l.a === id) s.add(l.b); if (l.b === id) s.add(l.a); });
    // the couple passes its links on: hovering a person also lights what the couple owns
    if (id.startsWith("p") && s.has("joint")) G.links.forEach(l => { if (l.a === "joint") s.add(l.b); });
    // an asset lights its loan, a loan lights its asset's owners
    [...s].forEach(x => G.links.forEach(l => { if (l.kind === "loan" && l.a === x) s.add(l.b); }));
    return s; }
  function focus(id){
    if (!id || !ids.has(id)) { Object.values(boxes).forEach(b => b.classList.remove("dim", "sel")); lines.forEach(([p]) => p.classList.remove("dim")); return; }
    const s = near(id);
    Object.entries(boxes).forEach(([k, b]) => { b.classList.toggle("dim", !s.has(k)); b.classList.toggle("sel", k === id); });
    lines.forEach(([p, l]) => p.classList.toggle("dim", !(s.has(l.a) && s.has(l.b))));
  }
  window._focus = focus; focus(selected);
}
function show(id){
  const panel = document.getElementById("panel"), n = G.nodes.find(x => x.id === id);
  if (!n) { panel.innerHTML = '<span class="hint">' + T.hint + '</span>'; return; }
  const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  panel.innerHTML = "<b>" + esc(n.title) + "</b>" + (n.sub ? " &nbsp;·&nbsp; " + esc(n.sub) : "") +
    (n.details.length ? "<ul>" + n.details.map(d => "<li>" + esc(d) + "</li>").join("") + "</ul>" : "");
}
draw(); window.addEventListener("resize", draw);
</script></body></html>"""


def html(g: dict, texts: dict) -> str:
    """texts: hint, family, fin, re, biz, loans, cols {family, people, assets, loans}."""
    def js(x):
        return _json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    return (TEMPLATE.replace("__DATA__", js(g)).replace("__TEXT__", js(texts))
            .replace("__HINT__", texts["hint"]).replace("__NODEH__", str(NODE_H))
            .replace("__GAP__", str(GAP)).replace("__HEAD__", str(HEAD)).replace("__SUB__", str(SUB)))

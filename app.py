"""
THE DASHBOARD (Streamlit). Start it with:  streamlit run app.py

What the advisor does:
  1. Choose the language (English, French, German)
  2. Search and pick a client, or add a new one (upload PDFs with AI, type the numbers, or open a saved file)
  3. Check the small client form on the left (age, nationality, work country...)
  4. Read the results: overview, flags, brief, checks, data, sources
"""
import hmac
import json
import os
import unicodedata
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from engine.brief import quick_brief
from engine.countries import COUNTRIES, COUNTRY_CHOICES
from engine.i18n import LANGS, country, money, pct, t
from engine.portfolio import MARKETS, SECTORS, positions_table
from engine import simulate as sim
from engine.report import brief_to_pdf
from engine.rules import marginal_rate, run_rules, total_cash
from engine.schema import Account, AvisImpot, ClientFile, ClientProfile, Person, Position, Statement
from engine.sources import N, SOURCES
from engine.ui_text import (ACCOUNT_LABELS, AVIS_FIELDS, CLASS_LABELS, FACTS, HOME_TITLE, HOW, ILLU, RULES_TABLE, SAMPLE_LABELS,
                            SITUATIONS, STEPS, UI)
from engine.validator import run_checks

load_dotenv()  # reads ANTHROPIC_API_KEY (and APP_PASSWORD) from the .env file on your computer
st.set_page_config(page_title="Client Intake Engine", page_icon=":material/account_balance:", layout="wide")

ROOT = Path(__file__).parent
CLIENT_DIR = ROOT / "sample_data" / "clients"
GITHUB = "https://github.com/julienkayaoglou-oss/client-intake-engine"
SAMPLE_ORDER = ["mercier", "durand", "martin"]
FIRST_NO = 100241  # client numbers start here (fictional)

# Chart colours: one fixed colour per category (validated palette, colour-blind safe in this order).
PALETTE = ["#0f7f5c", "#c9822b", "#2f6db3", "#b8462f", "#1d93a6", "#7656a8", "#7a9a2e", "#c45f86"]  # validated
ACCOUNT_ORDER = ["compte_courant", "livret", "compte_titres", "pea", "assurance_vie", "per", "other"]
CLASS_ORDER = ["cash", "fonds_euros", "bond", "fund", "equity", "other"]

# THE AI SWITCH
# - No API key (the public demo): the AI is never called, so it costs nothing.
# - Key + APP_PASSWORD: the AI works only after the owner types the password in the sidebar.
# - Key without password (your own computer): the AI is on.
HAS_KEY = bool(os.getenv("ANTHROPIC_API_KEY"))
PASSWORD = os.getenv("APP_PASSWORD", "")

st.markdown("""
<style>
:root {--ink:#17201c; --muted:#69716c; --line:#e6e2d8; --card:#ffffff; --green:#0f6b54; --mint:#e2f3ec;
       --coral:#ef6f4f; --peach:#fde9e1; --sun:#f5b83d; --sand:#fbf1da; --sky:#e4eefb; --lilac:#eee8f8;
       --red:#c2412b; --amber:#b86e00; --okgreen:#2e7d46; --display:"Bricolage Grotesque",sans-serif;}
.block-container {padding-top: 3rem; max-width: 1220px;}
h1, h2, h3, h4 {font-weight: 700; letter-spacing: -0.02em; color: var(--ink);}
.cc {font-family:"IBM Plex Mono",monospace; font-size:.7rem; background:var(--mint); color:var(--green);
     border-radius:5px; padding:.05rem .3rem; margin-left:.2rem;}
.red {color: var(--red); font-weight:500;}
/* sidebar brand */
.brand {display:flex; align-items:center; gap:.55rem; margin:-.8rem 0 1rem 0;}
.brand .mark {width:34px; height:34px; border-radius:10px; background:var(--green); position:relative; flex-shrink:0;}
.brand .mark:after {content:""; position:absolute; width:12px; height:12px; border-radius:50%; background:var(--sun);
                    right:-3px; top:-3px; border:2px solid #f3f1eb;}
.brand .name {font-family:var(--display); font-size:1.3rem; font-weight:700; color:var(--ink); line-height:1;}
.brand small {display:block; color:var(--muted); font-size:.76rem; font-family:"DM Sans",sans-serif; font-weight:400;
              margin-top:.2rem;}
/* home hero */
.hero {display:grid; grid-template-columns: 1.25fr 1fr; gap:2rem; align-items:center; background:var(--mint);
       border-radius:24px; padding:2.4rem 2.4rem; margin-bottom:1.8rem; position:relative; overflow:hidden;}
.hero:before {content:""; position:absolute; width:260px; height:260px; border-radius:50%; background:var(--sun);
              opacity:.25; right:-70px; bottom:-90px;}
.hero .kicker {display:inline-block; background:#fff; color:var(--green); font-weight:500; font-size:.82rem;
               border-radius:999px; padding:.25rem .75rem;}
.hero h1 {font-family:var(--display); font-size:2.6rem; line-height:1.05; margin:.8rem 0 .8rem 0; padding:0;}
.hero h1 em {font-style:normal; color:var(--green); background:linear-gradient(transparent 62%, rgba(245,184,61,.55) 62%);}
.hero p {color:#36403b; font-size:1.06rem; margin:0; max-width:560px;}
.facts {display:flex; gap:.5rem; margin-top:1.2rem; flex-wrap:wrap;}
.facts div {background:#fff; border-radius:999px; padding:.35rem .8rem; font-size:.86rem; color:#36403b;}
.facts b {color:var(--green);}
/* illustration: documents -> note */
.illu {position:relative; height:230px;}
.doc {position:absolute; background:#fff; border-radius:14px; box-shadow:0 10px 30px rgba(15,107,84,.12);
      padding:.8rem .9rem; width:170px; font-size:.78rem; color:var(--muted);}
.doc b {display:block; font-family:var(--display); color:var(--ink); font-size:.95rem; margin-bottom:.45rem;}
.doc i {display:block; height:7px; border-radius:4px; background:#eeeae1; margin:.35rem 0;}
.doc.d1 {left:0; top:10px; transform:rotate(-5deg);}
.doc.d2 {left:60px; top:95px; transform:rotate(3deg);}
.doc.note {right:0; top:35px; width:190px; border:2px solid var(--green);}
.doc.note .chip {display:inline-block; border-radius:6px; padding:.05rem .4rem; font-size:.72rem; margin:.15rem .2rem 0 0;}
.arrow {position:absolute; left:235px; top:100px; font-family:var(--display); font-size:2rem; color:var(--coral);}
/* client header */
.chead {display:flex; justify-content:space-between; align-items:center; background:var(--card); border:1px solid var(--line);
        border-radius:20px; padding:1.2rem 1.5rem; margin-bottom:.5rem; position:relative; overflow:hidden;}
.chead:before {content:""; position:absolute; left:0; top:0; bottom:0; width:8px; background:var(--accent, var(--green));}
.chead h2 {font-family:var(--display); font-size:1.9rem; margin:0; padding:0;}
.chead .sub {color:var(--muted); margin-top:.1rem;}
.chead .no {text-align:right; background:var(--sand); border-radius:14px; padding:.5rem .9rem; color:var(--muted); font-size:.78rem;}
.chead .no b {display:block; font-family:"IBM Plex Mono",monospace; font-size:1.1rem; color:var(--ink); font-weight:500;}
.tags {margin-top:.6rem; display:flex; gap:.4rem; flex-wrap:wrap;}
.tags > span {background:#f4f2ec; border-radius:999px; padding:.2rem .7rem; font-size:.86rem; color:#36403b;}
/* number cards */
.kpis {display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:.75rem; margin:.7rem 0 1.4rem 0;}
.kpi {border-radius:18px; padding:1rem 1.05rem; background:var(--card); border:1px solid var(--line);}
.kpi:nth-child(1) {background:var(--mint); border-color:transparent;}
.kpi:nth-child(2) {background:var(--sky); border-color:transparent;}
.kpi:nth-child(3) {background:var(--lilac); border-color:transparent;}
.kpi:nth-child(4) {background:var(--sand); border-color:transparent;}
.kpi .l {color:#4d5651; font-size:.84rem; font-weight:500;}
.kpi .v {font-family:var(--display); color:var(--ink); font-size:1.55rem; font-weight:700; margin:.2rem 0 .1rem 0;
         white-space:nowrap; letter-spacing:-.02em;}
.kpi .s {color:var(--muted); font-size:.8rem;}
.kpi.warn {background:var(--peach); border-color:transparent;}
.kpi.warn .v {color:var(--red);}
/* client cards on the home page */
[class*="st-key-card_"] {background:var(--card); border:1px solid var(--line); border-radius:20px;
                          padding:1.1rem 1.15rem 1rem 1.15rem; height:100%; transition:transform .18s, box-shadow .18s;}
[class*="st-key-card_"]:hover {transform:translateY(-3px); box-shadow:0 14px 30px rgba(23,32,28,.08);}
[class*="st-key-card___new__"] {background:transparent; border:2px dashed #d5d0c3;}
.cno {display:inline-block; font-family:"IBM Plex Mono",monospace; font-size:.74rem; color:var(--green);
      background:var(--mint); border-radius:6px; padding:.1rem .45rem;}
.cname {font-family:var(--display); font-size:1.28rem; font-weight:700; color:var(--ink); margin:.55rem 0 .1rem 0;
        letter-spacing:-.01em;}
.cdesc {color:var(--muted); font-size:.88rem; min-height:2.7em;}
.cnum {font-family:var(--display); font-size:1.55rem; font-weight:700; color:var(--ink); margin:.7rem 0 0 0;}
.cmeta {color:var(--muted); font-size:.85rem; margin-bottom:.7rem;}
.dot {display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:.3rem;}
/* flag cards */
[class*="st-key-flag_"] {background:var(--card); border:1px solid var(--line); border-radius:18px; padding:1rem 1.2rem;}
.prio {display:inline-block; font-size:.74rem; font-weight:700; border-radius:999px; padding:.15rem .6rem;}
.prio.high {background:var(--peach); color:var(--red);} .prio.medium {background:var(--sand); color:var(--amber);}
.prio.low {background:var(--mint); color:var(--okgreen);}
.ftitle {font-family:var(--display); font-size:1.15rem; font-weight:700; color:var(--ink); margin:.45rem 0 .3rem 0;
         letter-spacing:-.01em;}
/* steps */
.step {background:var(--card); border:1px solid var(--line); border-radius:18px; padding:1rem; height:100%;}
.step .n {width:34px; height:34px; border-radius:10px; display:flex; align-items:center; justify-content:center;
          font-family:var(--display); font-weight:700; background:var(--mint); color:var(--green);}
.step:nth-child(even) .n {background:var(--sand); color:var(--amber);}
.step b {display:block; margin:.6rem 0 .2rem 0; font-family:var(--display); font-size:1.05rem;}
.badge {display:inline-block; padding:.05rem .45rem; font-size:.68rem; font-weight:700; border-radius:6px; margin-left:.35rem;
        vertical-align:2px; font-family:"DM Sans",sans-serif;}
.badge-ai {background:var(--peach); color:var(--red);} .badge-py {background:var(--sky); color:#2a5ea8;}
/* donut legend */
.legend {width:100%; border-collapse:collapse; font-size:.9rem;}
.legend td {padding:6px 4px; border-bottom:1px solid #efece4;}
.legend td.num {text-align:right; white-space:nowrap; color:#333; font-variant-numeric:tabular-nums;}
.legend .sw {display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:7px; vertical-align:-1px;}
/* tabs as soft pills */
.stTabs [data-baseweb="tab-list"] {gap:.35rem; border-bottom:none; background:#f2f0ea; border-radius:14px; padding:.3rem;
                                   width:fit-content;}
.stTabs [data-baseweb="tab"] {padding:.45rem .95rem; border-radius:10px; font-size:.95rem; height:auto;}
.stTabs [aria-selected="true"] {background:#fff; box-shadow:0 1px 3px rgba(0,0,0,.08);}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display:none;}
.ctitle2 {font-family:var(--display); font-size:1.1rem; font-weight:700; color:var(--ink);}
.section {font-family:var(--display); font-size:1.4rem; font-weight:700; color:var(--ink); margin:1.4rem 0 .7rem 0;
          letter-spacing:-.015em;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def flag(code):
    """Country code as a small badge (FR, LU, US...) for the HTML parts of the page."""
    if not code or len(code) != 2:
        return ""
    return f'<span class="cc">{code.upper()}</span>'


def plain(text):
    """Lower case, no accents: so 'lea' finds 'Léa'."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def asset_split(s: Statement):
    """Two tables: money per type of account, and money per asset class."""
    by_account, by_class = {}, {}
    for a in s.accounts:
        by_account[a.account_type] = by_account.get(a.account_type, 0) + a.total_value
        if a.account_type in ("compte_courant", "livret"):
            by_class["cash"] = by_class.get("cash", 0) + a.total_value
            continue
        if a.cash_value:
            by_class["cash"] = by_class.get("cash", 0) + a.cash_value
        for p in a.positions:
            by_class[p.asset_class] = by_class.get(p.asset_class, 0) + p.market_value
    return by_account, by_class


def donut(data: dict, order: list, labels: dict, total: float, title: str, lang: str, center=None):
    """A ring chart (donut) + a legend with name, € and %. Each category always keeps the same colour."""
    rows = []
    for i, key in enumerate(order):
        v = data.get(key, 0)
        if v > 0:
            rows.append({"key": key, "name": labels[key][lang], "value": v, "share": v / total, "idx": i,
                         "color": PALETTE[i], "pct": pct(v / total, lang)})
    df = pd.DataFrame(rows)
    base = alt.Chart(df).encode(
        theta=alt.Theta("value:Q", stack=True),
        order=alt.Order("idx:Q"),
        color=alt.Color("key:N", scale=alt.Scale(domain=order, range=PALETTE[:len(order)]), legend=None),
        tooltip=[alt.Tooltip("name:N", title=UI["slice"][lang]),
                 alt.Tooltip("value:Q", format=",.0f", title="€"), alt.Tooltip("pct:N", title="%")],
    )
    ring = base.mark_arc(innerRadius=72, outerRadius=118, stroke="#ffffff", strokeWidth=2)
    labels_ = base.mark_text(radius=136, fontSize=12, color="#333").encode(
        text=alt.condition("datum.share >= 0.05", "pct:N", alt.value("")), color=alt.value("#333333"))
    center = alt.Chart(pd.DataFrame([{"a": money(total, lang), "b": center or UI["total"][lang]}]))
    c1 = center.mark_text(fontSize=19, fontWeight="bold", color="#1c2321", dy=-6, font="Bricolage Grotesque").encode(text="a:N")
    c2 = center.mark_text(fontSize=12, color="#666", dy=14).encode(text="b:N")
    st.markdown(f'<div class="ctitle2">{title}</div>', unsafe_allow_html=True)
    chart = (ring + labels_ + c1 + c2).properties(height=300)
    st.altair_chart(chart.configure_view(stroke=None), width="stretch")
    legend = "".join(
        f'<tr><td><span class="sw" style="background:{r["color"]}"></span>{r["name"]}</td>'
        f'<td class="num">{money(r["value"], lang)}</td><td class="num"><b>{r["pct"]}</b></td></tr>'
        for r in rows)
    st.markdown(f'<table class="legend">{legend}</table>', unsafe_allow_html=True)


def initials(text):
    words = [w for w in text.replace("&", " ").split() if w[:1].isalpha()]
    return "".join(w[0] for w in words[:2]).upper() or "?"


def kpi_cards(items):
    """items: (label, value, small text, warn?) -> a row of number cards."""
    html = "".join(f'<div class="kpi{" warn" if w else ""}"><div class="l">{lbl}</div><div class="v">{v}</div>'
                   f'<div class="s">{sub}</div></div>' for lbl, v, sub, w in items)
    st.markdown(f'<div class="kpis">{html}</div>', unsafe_allow_html=True)


def set_mode(mode, pick=None):
    """Navigation: which page to show (home, view, add, compare, about) and which client."""
    st.session_state.mode = mode
    st.session_state.pick = pick


def load_samples():
    out = {}
    for cid in SAMPLE_ORDER:
        d = json.loads((CLIENT_DIR / cid / "client.json").read_text())
        d.pop("label", None)
        out[cid] = {"data": d, "added": False, "no": FIRST_NO + len(out)}
    return out


def add_client(data: dict, label: str, no: int = None):
    """Store a new client in this browser session, give it a client number, and select it."""
    ClientFile.model_validate(data)  # refuses incomplete or wrong data
    n = len([k for k in st.session_state.clients if k.startswith("added_")]) + 1
    cid = f"added_{n}"
    used = {c["no"] for c in st.session_state.clients.values()}
    if not no or no in used:  # a new number: the next free one
        no = max(used) + 1
    st.session_state.clients[cid] = {"data": data, "added": True, "label": label, "no": int(no)}
    st.session_state.next_pick = cid  # selected on the next run (a widget value can't change mid-run)
    st.session_state.mode = "view"


def no_of(cid):
    """Client number, shown as 100241."""
    return str(st.session_state.clients[cid]["no"])


def label_of(cid, lang):
    c = st.session_state.clients[cid]
    if not c["added"]:
        return SAMPLE_LABELS[cid][lang]
    return f"{c['label']} ({UI['added'][lang]})"


def country_fmt(lang):
    return lambda c: "Other" if c == "Other" else country(c, lang)


def people_inputs(prefix, lang):
    """Simple boxes for 1 or 2 people: name, age, nationalities, residence, work country."""
    n = st.radio(UI["household"][lang], [1, 2], horizontal=True, key=f"{prefix}_n",
                 format_func=lambda k: {"en": ["One person", "Two people"], "fr": ["Une personne", "Deux personnes"],
                                       "de": ["Eine Person", "Zwei Personen"]}[lang][k - 1])
    fmt = country_fmt(lang)
    people = []
    for i in range(n):
        c = st.columns([3, 1, 3, 2, 2])
        name = c[0].text_input(f"{UI['name'][lang]} {i + 1}", key=f"{prefix}_name{i}")
        age = c[1].number_input(UI["age"][lang], 18, 110, 45, key=f"{prefix}_age{i}")
        nats = c[2].multiselect(UI["nationalities"][lang], COUNTRY_CHOICES, ["FR"], key=f"{prefix}_nat{i}",
                                format_func=fmt)
        res = c[3].selectbox(UI["residence"][lang], COUNTRY_CHOICES, key=f"{prefix}_res{i}", format_func=fmt)
        work = c[4].selectbox(UI["work"][lang], ["None"] + COUNTRY_CHOICES, 1, key=f"{prefix}_work{i}",
                              format_func=lambda x: UI["no_work"][lang] if x == "None" else fmt(x))
        if name.strip():
            people.append({"name": name.strip(), "age": int(age), "nationalities": nats or ["FR"],
                           "country_of_residence": res, "country_of_work": None if work == "None" else work})
    return people


def avis_form(prefix, lang, d=None):
    """The tax notice as a form. d = current values (to edit an existing client). Returns a builder."""
    d = d or {}
    h1, h2, h3 = st.columns(3)
    sits = list(SITUATIONS)
    situation = h1.selectbox(UI["fam_situation"][lang], sits, sits.index(d.get("situation_famille", "celibataire")),
                             format_func=lambda x: SITUATIONS[x][lang], key=f"{prefix}_sit")
    parts = h2.number_input(UI["parts"][lang], 1.0, 10.0, float(d.get("nombre_parts", 1.0)), 0.5, key=f"{prefix}_parts")
    year = h3.number_input(UI["year"][lang], 2020, 2030, int(d.get("annee_revenus", 2025)), key=f"{prefix}_year")
    st.markdown(f"**{UI['avis_section'][lang]}**")
    vals = {}
    cols = st.columns(4)
    for i, (field, lbl) in enumerate(AVIS_FIELDS.items()):
        vals[field] = cols[i % 4].number_input(lbl[lang], min_value=0.0, value=None if d.get(field) is None else float(d[field]), step=100.0,
                                               format="%.0f", key=f"{prefix}_{field}")
    fc = st.text_input(UI["foreign_country"][lang], d.get("pays_revenus_etrangers") or "", max_chars=2,
                       key=f"{prefix}_fc") if vals["revenus_source_etrangere"] else ""

    def build(names):
        return AvisImpot(declarants=d.get("declarants") or names, annee_revenus=int(year),
                         situation_famille=situation, nombre_parts=parts,
                         pays_revenus_etrangers=(fc.upper() or None), **vals)
    return build


def statement_form(prefix, lang, d=None):
    """The bank statement as two tables (accounts, then positions). Returns a builder."""
    d = d or {}
    st.markdown(f"**{UI['stmt_section'][lang]}**")
    b1, b2 = st.columns(2)
    bank = b1.text_input(UI["bank"][lang], d.get("bank_name", "Banque Exemple"), key=f"{prefix}_bank")
    sdate = b2.text_input(UI["stmt_date"][lang], d.get("statement_date", str(pd.Timestamp.today().date())),
                          key=f"{prefix}_date")
    accounts = d.get("accounts") or [{"account_name": "Compte courant", "account_type": "compte_courant",
                                      "owner": "", "opening_date": "", "total_value": 10000.0, "cash_value": 0.0}]
    acc_df = st.data_editor(
        pd.DataFrame([{"account": a["account_name"], "type": a["account_type"], "owner": a.get("owner") or "",
                       "opened": a.get("opening_date") or "", "total": float(a["total_value"]),
                       "cash": float(a.get("cash_value") or 0)} for a in accounts]),
        key=f"{prefix}_accounts", num_rows="dynamic", width="stretch", column_config={
            "account": st.column_config.TextColumn(UI["col_account"][lang], required=True),
            "type": st.column_config.SelectboxColumn(UI["col_type"][lang], options=list(ACCOUNT_LABELS), required=True),
            "owner": st.column_config.TextColumn(UI["col_owner"][lang]),
            "opened": st.column_config.TextColumn(UI["col_open"][lang]),
            "total": st.column_config.NumberColumn(UI["col_total"][lang], min_value=0, format="%.0f"),
            "cash": st.column_config.NumberColumn(UI["col_cash"][lang], min_value=0, format="%.0f")})
    st.caption(" · ".join(f"`{k}` = {v[lang]}" for k, v in ACCOUNT_LABELS.items()))
    st.caption(UI["positions_help"][lang])
    pos = [{"account": a["account_name"], "name": p["name"], "isin": p.get("isin") or "",
            "asset_class": p["asset_class"], "value": float(p["market_value"]),
            "cost": None if p.get("cost_basis") is None else float(p["cost_basis"]),
            "sector": p.get("sector"), "market": p.get("market"), "exchange": p.get("exchange") or ""}
           for a in accounts for p in a.get("positions", [])]
    cols = ["account", "name", "isin", "asset_class", "value", "cost", "sector", "market", "exchange"]
    pos_df = st.data_editor(
        pd.DataFrame(pos, columns=cols).astype({"account": str, "name": str, "isin": str, "value": float,
                                                "cost": float, "exchange": str}),
        key=f"{prefix}_positions", num_rows="dynamic", width="stretch", column_config={
            "account": st.column_config.TextColumn(UI["col_account"][lang]),
            "name": st.column_config.TextColumn(UI["col_position"][lang]),
            "isin": st.column_config.TextColumn("ISIN"),
            "asset_class": st.column_config.SelectboxColumn(UI["col_class"][lang], options=list(CLASS_LABELS)),
            "value": st.column_config.NumberColumn(UI["col_value"][lang], min_value=0, format="%.0f"),
            "cost": st.column_config.NumberColumn(UI["col_cost"][lang], min_value=0, format="%.0f"),
            "sector": st.column_config.SelectboxColumn(UI["col_sector"][lang], options=list(SECTORS)),
            "market": st.column_config.SelectboxColumn(UI["col_market"][lang], options=list(MARKETS)),
            "exchange": st.column_config.TextColumn(UI["col_exchange"][lang])})
    st.caption(" · ".join(f"`{k}` = {v[lang]}" for k, v in CLASS_LABELS.items()))
    acc_rows = [r for _, r in acc_df.iterrows() if str(r.get("account") or "").strip()]
    grand_total = sum(float(r["total"] or 0) for r in acc_rows)
    st.info(UI["computed_total"][lang].format(total=money(grand_total, lang)))

    def clean(x):
        return None if x is None or (isinstance(x, float) and pd.isna(x)) or str(x).strip() in ("", "None", "nan") \
            else x

    def build(names):
        out = []
        for r in acc_rows:
            positions = [Position(name=str(p["name"]), isin=clean(p["isin"]), asset_class=clean(p["asset_class"]) or "other",
                                  market_value=float(p["value"] or 0), cost_basis=clean(p["cost"]),
                                  sector=clean(p["sector"]), market=clean(p["market"]), exchange=clean(p["exchange"]))
                         for _, p in pos_df.iterrows()
                         if str(p.get("account") or "").strip() == str(r["account"]).strip() and clean(p.get("name"))]
            out.append(Account(account_name=str(r["account"]), account_type=r["type"],
                               owner=str(clean(r["owner"]) or names), opening_date=clean(r["opened"]),
                               total_value=float(r["total"] or 0), cash_value=float(r["cash"] or 0),
                               positions=positions))
        return Statement(bank_name=bank, client_names=d.get("client_names") or names, statement_date=sdate,
                         accounts=out, grand_total=grand_total)
    return build


# ---------------------------------------------------------------------------
# Session state: the list of clients lives here (samples + the ones you add)
# ---------------------------------------------------------------------------
if "clients" not in st.session_state:
    st.session_state.clients = load_samples()
    st.session_state.mode = "home"

# ---------------------------------------------------------------------------
# SIDEBAR: language, AI lock, search, client list
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><div class="mark"></div><div><div class="name">Client Intake</div>'
                '<small>France · Luxembourg</small></div></div>', unsafe_allow_html=True)
    lang = st.segmented_control("Language", list(LANGS), format_func=str.upper, default="en", key="lang",
                                label_visibility="collapsed") or "en"
    mode = st.session_state.mode
    st.button(UI["nav_home"][lang], icon=":material/home:", on_click=set_mode, args=("home",), width="stretch",
              type="primary" if mode == "home" else "tertiary")

    st.markdown(f"**{UI['clients'][lang]}**")
    query = st.text_input(UI["search"][lang], placeholder=UI["search"][lang] + " (nom, n°)", label_visibility="collapsed")
    ids = [c for c in st.session_state.clients if plain(query) in plain(label_of(c, lang) + " " + no_of(c))]
    if not ids:
        st.caption(UI["no_match"][lang])
    if "next_pick" in st.session_state:
        st.session_state.pick = st.session_state.pop("next_pick")
    if st.session_state.get("pick") not in ids:
        st.session_state.pick = None
    cid = st.radio(UI["clients"][lang], ids, key="pick", index=None, label_visibility="collapsed",
                   format_func=lambda c: f"{label_of(c, lang).split(':')[0]}  ·  {no_of(c)}",
                   on_change=lambda: st.session_state.update(mode="view")) if ids else None
    st.button(UI["add_client"][lang], icon=":material/person_add:", on_click=set_mode, args=("add",), width="stretch",
              type="primary" if mode == "add" else "secondary")
    st.button(UI["compare"][lang], icon=":material/compare_arrows:", on_click=set_mode, args=("compare",), width="stretch",
              type="primary" if mode == "compare" else "secondary")
    st.button(UI["nav_about"][lang], icon=":material/lightbulb:", on_click=set_mode, args=("about",), width="stretch",
              type="primary" if mode == "about" else "tertiary")

    st.divider()
    ai_unlocked = HAS_KEY and not PASSWORD
    if HAS_KEY and PASSWORD:
        typed = st.text_input(UI["unlock"][lang], type="password")
        ai_unlocked = bool(typed) and hmac.compare_digest(typed, PASSWORD)
    if ai_unlocked:
        st.success(UI["ai_on"][lang], icon=":material/check:")
    else:
        st.caption(UI["demo_note"][lang])
    st.caption(f"[{UI['code'][lang]}]({GITHUB})")

if st.session_state.mode == "view" and cid is None:
    st.session_state.mode = "home"

# ===========================================================================
# PAGE D: HOW IT WORKS (and the sources of every number)
# ===========================================================================
def render_steps():
    cols = st.columns(5)
    for col, (title, kind, text) in zip(cols, STEPS[lang]):
        b = '<span class="badge badge-ai">AI</span>' if kind == "ai" else '<span class="badge badge-py">Python</span>'
        num, name = title.split(". ", 1)
        text = text.split(". ")[0].rstrip(".") + "."
        col.markdown(f'<div class="step"><div class="n">{num}</div><br><b>{name}</b>{b}<br>'
                     f'<span style="color:#5b6477;font-size:.9rem">{text}</span></div>', unsafe_allow_html=True)


if st.session_state.mode == "about":
    st.title(UI["about_title"][lang])
    a_how, a_src = st.tabs([UI["t_how"][lang], UI["t_sources"][lang]])
    with a_how:
        h = HOW[lang]
        st.subheader(h["problem_t"])
        st.markdown(h["problem"])
        st.subheader(h["steps_t"])
        render_steps()
        st.subheader(h["why_t"])
        st.markdown(h["why"])
        st.subheader(h["add_t"])
        st.markdown(h["add"])
        st.subheader(UI["rules_t"][lang])
        st.dataframe(pd.DataFrame([(t(k, lang), when[lang], based) for k, when, based in RULES_TABLE],
                                  columns=[UI["r_flag"][lang], UI["r_when"][lang], UI["r_based"][lang]]),
                     hide_index=True, width="stretch")
        st.subheader(h["limits_t"])
        st.markdown(h["limits"])
        st.subheader(h["built_t"])
        st.markdown(f"Python · Claude API (Anthropic) · pdfplumber · Pydantic · Streamlit · Altair · ReportLab · "
                    f"pytest. [{UI['code'][lang]}]({GITHUB}).")

    with a_src:
        st.caption(UI["sources_caption"][lang])
        st.dataframe(pd.DataFrame([{"Value": str(n.value) if not isinstance(n.value, list) else "see brackets",
                                    "Kind": n.kind, "Meaning": n.meaning, "Source": n.source, "Link": n.url or None,
                                    "Checked": n.checked} for n in SOURCES.values()]),
                     hide_index=True, width="stretch", column_config={"Link": st.column_config.LinkColumn()})
        st.markdown(f"**{UI['brackets'][lang]}**")
        brackets = SOURCES["tax_brackets_2026"].value
        st.dataframe(pd.DataFrame([{UI["from"][lang]: money(s, lang),
                                    UI["to"][lang]: money(brackets[i + 1][0], lang) if i + 1 < len(brackets)
                                    else UI["above"][lang], UI["rate"][lang]: pct(r, lang)}
                                   for i, (s, r) in enumerate(brackets)]), hide_index=True)
        st.markdown(f"**{UI['country_table'][lang]}**")
        st.dataframe(pd.DataFrame([{UI["country_col"][lang]: f"{c} · {country(c, lang)}",
                                    UI["status"][lang]: UI["ready"][lang] if v["status"] == "ready"
                                    else UI["to_research"][lang],
                                    UI["points"][lang]: len(v.get("points", []))} for c, v in COUNTRIES.items()]),
                     hide_index=True)

    st.stop()

# ===========================================================================
# PAGE 0: HOME
# ===========================================================================
if st.session_state.mode == "home":
    d1, d2, d3 = ILLU[lang]
    facts = "".join(f"<div>{x}</div>" for x in FACTS[lang])
    st.markdown(f'''<div class="hero"><div><div class="kicker">{UI["home_kicker"][lang]}</div>
<h1>{HOME_TITLE[lang]}</h1><p>{UI["home_sub"][lang]}</p><div class="facts">{facts}</div></div>
<div class="illu">
<div class="doc d1"><b>{d1}</b><i></i><i style="width:70%"></i><i style="width:85%"></i></div>
<div class="doc d2"><b>{d2}</b><i></i><i style="width:60%"></i><i style="width:80%"></i></div>
<div class="arrow">→</div>
<div class="doc note"><b>{d3}</b><span class="chip" style="background:#fde9e1;color:#c2412b">PER</span>
<span class="chip" style="background:#fbf1da;color:#b86e00">PEA</span><span class="chip" style="background:#e2f3ec;color:#0f6b54">LU</span>
<i></i><i style="width:75%"></i><i style="width:55%"></i></div>
</div></div>''', unsafe_allow_html=True)
    st.markdown(f'<div class="section">{UI["home_pick"][lang]}</div>', unsafe_allow_html=True)
    keys = list(st.session_state.clients)
    per_row = 4
    for start in range(0, len(keys) + 1, per_row):
        cols = st.columns(per_row)
        for col, k in zip(cols, (keys + ["__new__"])[start:start + per_row]):
            with col:
                with st.container(key=f"card_{k}"):
                    if k == "__new__":
                        st.markdown(f'<div class="cno">{UI["client_no"][lang]} {max(c["no"] for c in st.session_state.clients.values()) + 1}</div>'
                                    f'<div class="cname">{UI["add_client"][lang]}</div>'
                                    f'<div class="cdesc">{UI["new_card"][lang]}</div>',
                                    unsafe_allow_html=True)
                        st.button(UI["add_client"][lang], icon=":material/add:", key="home_add", on_click=set_mode, args=("add",),
                                  width="stretch")
                        continue
                    c = ClientFile(**st.session_state.clients[k]["data"])
                    fl = run_rules(c, lang)
                    full = label_of(k, lang)
                    title, _, desc = full.partition(":")
                    urgent = sum(f.priority == "high" for f in fl)
                    urgent_txt = (f' &nbsp;<span class="red"><span class="dot" style="background:#c2412b"></span>{urgent} '
                                  f'{UI["urgent"][lang]}</span>') if urgent else ""
                    st.markdown(f'<div class="cno">{UI["client_no"][lang]} {no_of(k)}</div>'
                                f'<div class="cname">{title}</div><div class="cdesc">{desc.strip()}</div>'
                                f'<div class="cnum">{money(c.statement.grand_total, lang)}</div>'
                                f'<div class="cmeta">{UI["n_flags_txt"][lang].format(n=len(fl))}'
                                f'{urgent_txt}</div>',
                                unsafe_allow_html=True)
                    st.button(UI["open"][lang], icon=":material/arrow_forward:", icon_position="right", key=f"open_{k}", on_click=set_mode, args=("view", k),
                              type="primary", width="stretch")
    st.markdown(f'<div class="section">{UI["home_steps"][lang]}</div>', unsafe_allow_html=True)
    render_steps()
    st.stop()

# ===========================================================================
# PAGE A: ADD A CLIENT (3 ways)
# ===========================================================================
if st.session_state.mode == "add":
    st.subheader(UI["add_title"][lang])
    st.caption(UI["add_intro"][lang])
    m_upload, m_type, m_file = st.tabs([UI["m_upload"][lang], UI["m_type"][lang], UI["m_file"][lang]])

    # ---- Way 1: upload the PDFs, the AI reads them -------------------------
    with m_upload:
        if not ai_unlocked:
            st.warning(UI["ai_locked"][lang], icon=":material/lock:")
        u1, u2 = st.columns(2)
        avis_pdf = u1.file_uploader(UI["upload_avis"][lang], type="pdf", disabled=not ai_unlocked)
        stmt_pdf = u2.file_uploader(UI["upload_stmt"][lang], type="pdf", disabled=not ai_unlocked)
        st.markdown(UI["upload_people"][lang])
        up_people = people_inputs("up", lang)
        if st.button(UI["read_ai"][lang], type="primary", disabled=not ai_unlocked):
            if not (avis_pdf and stmt_pdf):
                st.error(UI["not_both"][lang])
            else:
                from engine.extractor import extract_avis, extract_statement
                from engine.pdf_reader import read_pdf_text
                with st.spinner(UI["reading"][lang]):
                    try:
                        avis = extract_avis(read_pdf_text(avis_pdf))
                        stmt = extract_statement(read_pdf_text(stmt_pdf))
                        people = up_people
                        data = {"profile": {"people": people, "children": 0},
                                "avis": avis.model_dump(), "statement": stmt.model_dump()}
                        add_client(data, " & ".join(p["name"] for p in people) or stmt.client_names)
                        st.rerun()
                    except Exception as e:  # show the problem in simple words, do not crash
                        st.error(UI["error"][lang].format(e=e))

    # ---- Way 2: type the numbers (free, no AI) ------------------------------
    with m_type:
        name = st.text_input(UI["household_name"][lang], placeholder="Famille Dupont")
        ty_people = people_inputs("ty", lang)
        kids = st.number_input(UI["children"][lang], 0, 15, 0)
        build_avis = avis_form("ty", lang)
        build_stmt = statement_form("ty", lang)
        if st.button(UI["save_client"][lang], type="primary"):
            try:
                if not ty_people:
                    raise ValueError(UI["col_name"][lang] + "?")
                names = " & ".join(p["name"] for p in ty_people)
                data = {"profile": {"people": ty_people, "children": int(kids)},
                        "avis": build_avis(names).model_dump(), "statement": build_stmt(names).model_dump()}
                add_client(data, name.strip() or names)
                st.rerun()
            except Exception as e:
                st.error(UI["error"][lang].format(e=e))

    # ---- Way 3: open a client file saved before -----------------------------
    with m_file:
        up = st.file_uploader(UI["file_help"][lang], type="json")
        if up and st.button(UI["open_btn"][lang], type="primary"):
            try:
                data = json.loads(up.getvalue())
                lbl = data.pop("label", None)
                no = data.pop("client_no", None)
                names = " & ".join(p["name"] for p in data["profile"]["people"])
                add_client(data, lbl or names, no)
                st.rerun()
            except Exception as e:
                st.error(UI["error"][lang].format(e=e))

    st.button(UI["back"][lang], on_click=set_mode, args=("home",))
    st.stop()

# ===========================================================================
# PAGE C: COMPARE CLIENTS
# ===========================================================================
if st.session_state.mode == "compare":
    st.subheader(UI["compare"][lang])
    st.caption(UI["compare_caption"][lang])
    rows, mix = [], []
    for k in st.session_state.clients:
        c = ClientFile(**st.session_state.clients[k]["data"])
        fl = run_rules(c, lang)
        tot = c.statement.grand_total or 1
        stocks_ = [p.market_value for a in c.statement.accounts for p in a.positions if p.asset_class == "equity"]
        invested = sum(p.market_value for a in c.statement.accounts for p in a.positions
                       if p.asset_class in ("equity", "fund"))
        rate = marginal_rate(c.avis.revenu_imposable, c.avis.nombre_parts) if c.avis.revenu_imposable else 0
        rows.append({UI["client_no"][lang]: no_of(k), UI["client"][lang]: label_of(k, lang).split(":")[0],
                     UI["k_assets"][lang]: c.statement.grand_total,
                     UI["k_income"][lang]: c.avis.revenu_imposable,
                     UI["k_tmi"][lang]: rate * 100,
                     UI["k_cash"][lang]: total_cash(c) / tot * 100,
                     UI["equity_share"][lang]: invested / tot * 100,
                     UI["k_stock"][lang]: (max(stocks_) / tot * 100) if stocks_ else 0,
                     UI["n_flags"][lang]: len(fl),
                     UI["n_high"][lang]: sum(f.priority == "high" for f in fl)})
        _, by_cls = asset_split(c.statement)
        for i, key in enumerate(CLASS_ORDER):
            if by_cls.get(key):
                mix.append({"client": label_of(k, lang).split(":")[0], "key": key, "idx": i,
                            "name": CLASS_LABELS[key][lang], "value": by_cls[key], "pct": pct(by_cls[key] / tot, lang)})
    pcol = lambda lbl: st.column_config.ProgressColumn(lbl, format="%.0f%%", min_value=0, max_value=100)  # noqa: E731
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config={
        UI["k_assets"][lang]: st.column_config.NumberColumn(format="euro"),
        UI["k_income"][lang]: st.column_config.NumberColumn(format="euro"),
        UI["k_tmi"][lang]: st.column_config.NumberColumn(format="%.0f%%"),
        UI["k_cash"][lang]: pcol(UI["k_cash"][lang]),
        UI["equity_share"][lang]: pcol(UI["equity_share"][lang]),
        UI["k_stock"][lang]: pcol(UI["k_stock"][lang])})
    st.markdown(f"**{UI['compare_mix'][lang]}**")
    dfm = pd.DataFrame(mix)
    bars = alt.Chart(dfm).mark_bar(stroke="#ffffff", strokeWidth=2, height=26).encode(
        y=alt.Y("client:N", title=None, axis=alt.Axis(labelLimit=260, ticks=False, domain=False)),
        x=alt.X("value:Q", stack="normalize", title=None, axis=alt.Axis(format="%", grid=False, tickCount=4)),
        color=alt.Color("key:N", scale=alt.Scale(domain=CLASS_ORDER, range=PALETTE[:len(CLASS_ORDER)]),
                        legend=None),
        order=alt.Order("idx:Q"),
        tooltip=[alt.Tooltip("client:N", title=UI["client"][lang]), alt.Tooltip("name:N", title=UI["slice"][lang]),
                 alt.Tooltip("value:Q", format=",.0f", title="€"), alt.Tooltip("pct:N", title="%")])
    st.altair_chart(bars.properties(height=60 * len(rows) + 20).configure_view(stroke=None), width="stretch")
    st.markdown(" &nbsp; ".join(f'<span class="sw" style="background:{PALETTE[i]};display:inline-block;width:11px;'
                                f'height:11px;border-radius:3px"></span> {CLASS_LABELS[k][lang]}'
                                for i, k in enumerate(CLASS_ORDER) if k in set(dfm["key"])), unsafe_allow_html=True)
    st.stop()

if cid is None:
    st.stop()

# ===========================================================================
# PAGE B: ONE CLIENT
# ===========================================================================
record = st.session_state.clients[cid]
base = record["data"]
avis = AvisImpot(**base["avis"])
statement = Statement(**base["statement"])

# ---- Client banner + profile form (facts that are not on the documents) -----
title, _, desc = label_of(cid, lang).partition(":")
banner_slot = st.empty()
_, pop_col = st.columns([5, 1])
with pop_col.popover(UI["edit_profile"][lang], width="stretch"):
    st.caption(UI["form_help"][lang])
    people = []
    fmt = country_fmt(lang)
    for i, d in enumerate(base["profile"]["people"]):
        with st.container(border=True):
            name = st.text_input(UI["name"][lang], d["name"], key=f"{cid}n{i}")
            age = st.number_input(UI["age"][lang], 18, 110, d["age"], key=f"{cid}a{i}")
            choices = COUNTRY_CHOICES + [c for c in d["nationalities"] if c not in COUNTRY_CHOICES]
            nats = st.multiselect(UI["nationalities"][lang], choices, d["nationalities"], key=f"{cid}nat{i}{lang}",
                                  format_func=fmt)
            res_choices = choices + ([d["country_of_residence"]] if d["country_of_residence"] not in choices else [])
            res = st.selectbox(UI["residence"][lang], res_choices, res_choices.index(d["country_of_residence"]),
                               key=f"{cid}r{i}{lang}", format_func=fmt)
            work_choices = ["None"] + res_choices
            if d["country_of_work"] and d["country_of_work"] not in work_choices:
                work_choices.append(d["country_of_work"])
            work = st.selectbox(UI["work"][lang], work_choices, work_choices.index(d["country_of_work"] or "None"),
                                key=f"{cid}w{i}{lang}",
                                format_func=lambda c: UI["no_work"][lang] if c == "None" else fmt(c))
            people.append(Person(name=name, age=age, nationalities=nats, country_of_residence=res,
                                 country_of_work=None if work == "None" else work))
    children = st.number_input(UI["children"][lang], 0, 15, base["profile"]["children"], key=f"{cid}kids")

profile = ClientProfile(people=people, children=children)
client = ClientFile(profile=profile, avis=avis, statement=statement)
checks = run_checks(client, lang)
flags = run_rules(client, lang)
tmi = marginal_rate(avis.revenu_imposable, avis.nombre_parts) if avis.revenu_imposable else None
total = statement.grand_total or 1
cash = total_cash(client)
stocks = [(p.name, p.market_value) for a in statement.accounts for p in a.positions if p.asset_class == "equity"]
top_stock = max(stocks, key=lambda x: x[1]) if stocks else None
per_room = (avis.plafond_per_declarant1 or 0) + (avis.plafond_per_declarant2 or 0)
n_ok = sum(c.passed for c in checks)

tags = []
for p in people:
    tags.append(f'{p.name.split()[0]}, {p.age} {UI["years"][lang]} {" ".join(flag(c) for c in p.nationalities)}')
    if p.country_of_work and p.country_of_work != p.country_of_residence:
        tags.append(f'{UI["works_in"][lang]} {country(p.country_of_work, lang)}')
family = UI["couple"][lang] if avis.situation_famille == "marie_pacse" else SITUATIONS[avis.situation_famille][lang]
tags.append(f'{family} · {children} {UI["children"][lang].lower()} · {avis.nombre_parts:g} {UI["tax_parts"][lang]}')
accent = ["#0f6b54", "#ef6f4f", "#2f6db3", "#f5b83d", "#7656a8"][list(st.session_state.clients).index(cid) % 5]
banner_slot.markdown(f'''<div class="chead" style="--accent:{accent}"><div><h2>{title}</h2><div class="sub">{desc.strip()}</div>
<div class="tags">{"".join(f'<span>{x}</span>' for x in tags)}</div></div>
<div class="no">{UI["client_no"][lang]}<b>{no_of(cid)}</b></div></div>''', unsafe_allow_html=True)

tabs = st.tabs([UI["t_overview"][lang], f"{UI['t_flags'][lang]} ({len(flags)})", UI["t_portfolio"][lang],
                UI["t_sim"][lang], UI["t_brief"][lang], UI["t_file"][lang]])
T_OVERVIEW, T_FLAGS, T_PORTFOLIO, T_SIM, T_BRIEF, T_FILE = tabs
with T_FILE:
    T_DATA, T_CHECKS, T_UPDATE = st.tabs([UI["t_docs"][lang], f"{UI['t_checks'][lang]} ({n_ok}/{len(checks)})",
                                          UI["t_update"][lang]])

# ---- 1. OVERVIEW ----------------------------------------------------------
with T_OVERVIEW:
    cash_share = cash / total
    stock_share = top_stock[1] / total if top_stock else 0
    kpi_cards([
        (UI["k_assets"][lang], money(statement.grand_total, lang), UI["kpi_assets_sub"][lang], False),
        (f"{UI['k_income'][lang]} {avis.annee_revenus}", money(avis.revenu_imposable, lang), UI["kpi_income_sub"][lang], False),
        (UI["k_tmi"][lang], pct(tmi, lang) if tmi is not None else "-", UI["kpi_tmi_sub"][lang], False),
        (UI["k_per"][lang], money(per_room, lang), UI["kpi_per_sub"][lang], False),
        (UI["k_cash"][lang], pct(cash_share, lang), UI["kpi_cash_sub"][lang], cash_share > N("cash_limit")),
        (UI["k_stock"][lang], pct(stock_share, lang) if top_stock else "-",
         top_stock[0] if top_stock else UI["no_stock"][lang], stock_share > N("single_stock_limit")),
    ])

    st.markdown(f'<div class="section">{UI["top_topics"][lang]}</div>', unsafe_allow_html=True)
    if not flags:
        st.caption(UI["no_flags"][lang])
    tcols = st.columns(3)
    for col, (i, f) in zip(tcols, enumerate(flags[:3])):
        with col:
            with st.container(key=f"flag_{f.priority}_top{i}", height="stretch"):
                st.markdown(f'<span class="prio {f.priority}">{UI[f.priority.upper()][lang]}</span>'
                            f'<div class="ftitle">{f.title}</div>', unsafe_allow_html=True)
                st.caption(f.reason)
    if len(flags) > 3:
        st.caption(UI["more_flags"][lang].format(n=len(flags) - 3))

    by_account, by_class = asset_split(statement)
    st.write("")
    c1, _, c2 = st.columns([10, 1, 10])
    with c1:
        donut(by_account, ACCOUNT_ORDER, ACCOUNT_LABELS, statement.grand_total, UI["chart_accounts"][lang], lang)
    with c2:
        donut(by_class, CLASS_ORDER, CLASS_LABELS, statement.grand_total, UI["chart_classes"][lang], lang)

    st.write("")
    save = {"client_no": record["no"], "label": record.get("label") or SAMPLE_LABELS.get(cid, {}).get("en"),
            **client.model_dump()}
    st.download_button(UI["save_file"][lang], json.dumps(save, ensure_ascii=False, indent=2),
                       f"client_{cid}.json", "application/json")

# ---- 2. FLAGS ---------------------------------------------------------------
with T_FLAGS:
    st.caption(UI["flags_caption"][lang])
    if not flags:
        st.info(UI["no_flags"][lang])
    for i, f in enumerate(flags):
        with st.container(key=f"flag_{f.priority}_{i}"):
            st.markdown(f'<span class="prio {f.priority}">{UI[f.priority.upper()][lang]}</span>'
                        f'<div class="ftitle">{f.title}</div>', unsafe_allow_html=True)
            w1, w2 = st.columns([2, 3], gap="large")
            w1.markdown(f"**{UI['why'][lang]}**  \n{f.reason}")
            w2.markdown(f"**{UI['discuss'][lang]}**  \n{f.talking_point}")
            refs = []
            for src in f.sources:
                if src in SOURCES:
                    n = SOURCES[src]
                    refs.append(f"[{n.source}]({n.url})" if n.url else f"{n.source} *({n.kind})*")
                else:
                    refs.append(f"[{src.split('/')[2]}]({src})")
            st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(dict.fromkeys(refs)))
    st.caption(UI["not_shown"][lang])

# ---- 3. BRIEF ---------------------------------------------------------------
with T_BRIEF:
    brief = None
    if ai_unlocked:
        if st.button(UI["brief_ai"][lang], type="primary"):
            from engine.brief import write_brief
            with st.spinner(UI["writing"][lang]):
                try:
                    language = {"en": "English", "fr": "French", "de": "German"}[lang]
                    st.session_state[f"brief_{cid}_{lang}"] = write_brief(client, checks, flags, language)
                except Exception as e:
                    st.error(UI["error"][lang].format(e=e))
        brief = st.session_state.get(f"brief_{cid}_{lang}")
    if brief is None and not record["added"]:
        st.info(UI["brief_example"][lang])
        brief = (CLIENT_DIR / cid / f"brief_{lang}.md").read_text()
    if brief is None:
        st.info(UI["brief_quick"][lang])
        brief = quick_brief(client, checks, flags, lang)
    d1, d2, _ = st.columns([1, 1, 3])
    d1.download_button(UI["pdf"][lang], brief_to_pdf(brief), f"brief_{cid}_{lang}.pdf", "application/pdf",
                       type="primary")
    d2.download_button(UI["text"][lang], brief, f"brief_{cid}_{lang}.md")
    with st.container(border=True):
        st.markdown(brief)

# ---- 4. CHECKS --------------------------------------------------------------
with T_CHECKS:
    st.caption(UI["checks_caption"][lang])
    for c in checks:
        (st.success if c.passed else st.error)(f"**{c.name}**  \n{c.detail}", icon=":material/check_circle:" if c.passed else ":material/error:")

# ---- 5. DOCUMENTS & DATA ----------------------------------------------------
with T_DATA:
    if not record["added"]:
        st.markdown(UI["originals"][lang])
        b1, b2, _ = st.columns([1, 1, 2])
        b1.download_button(UI["doc_avis"][lang], (CLIENT_DIR / cid / "avis_impot.pdf").read_bytes(),
                           f"avis_impot_{cid}.pdf", "application/pdf")
        b2.download_button(UI["doc_stmt"][lang], (CLIENT_DIR / cid / "statement.pdf").read_bytes(),
                           f"statement_{cid}.pdf", "application/pdf")
    st.markdown(UI["extracted"][lang])
    d1, d2 = st.columns(2)
    with d1:
        st.markdown(f"*{UI['tax_notice'][lang]}*")
        names_ = {**AVIS_FIELDS, "declarants": {"en": "Names", "fr": "Déclarants", "de": "Namen"},
                  "annee_revenus": UI["year"], "situation_famille": UI["fam_situation"], "nombre_parts": UI["parts"],
                  "pays_revenus_etrangers": UI["foreign_country"]}
        rows = [(names_.get(k, {}).get(lang, k.replace("_", " ")),
                 SITUATIONS[v][lang] if k == "situation_famille" else (f"{v:,.0f}" if isinstance(v, float) and k != "nombre_parts" else v))
                for k, v in avis.model_dump().items() if v is not None]
        st.dataframe(pd.DataFrame(rows, columns=[UI["field"][lang], UI["value"][lang]]).astype(str),
                     hide_index=True, width="stretch")
    with d2:
        st.markdown(f"*{UI['accounts'][lang]}*")
        rows = []
        for a in statement.accounts:
            for p in a.positions:
                rows.append({UI["col_account"][lang]: a.account_name, UI["col_position"][lang]: p.name,
                             UI["col_class"][lang]: CLASS_LABELS[p.asset_class][lang],
                             UI["col_value"][lang]: p.market_value, UI["col_cost"][lang]: p.cost_basis})
            if not a.positions or a.cash_value:
                rows.append({UI["col_account"][lang]: a.account_name, UI["col_position"][lang]: "(cash)",
                             UI["col_class"][lang]: CLASS_LABELS["cash"][lang],
                             UI["col_value"][lang]: a.total_value if not a.positions else a.cash_value,
                             UI["col_cost"][lang]: None})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

# ---- PORTFOLIO --------------------------------------------------------------
with T_PORTFOLIO:
    st.caption(UI["pf_caption"][lang])
    prow = positions_table(statement)
    if not prow:
        st.info(UI["no_positions"][lang])
    else:
        df = pd.DataFrame([{
            UI["col_position"][lang]: r["name"], UI["col_class"][lang]: CLASS_LABELS[r["asset_class"]][lang],
            UI["col_sector"][lang]: SECTORS[r["sector"]][lang], UI["col_market"][lang]: MARKETS[r["market"]][lang],
            UI["col_exchange"][lang]: r["exchange"], UI["col_account"][lang]: r["account"],
            UI["col_value"][lang]: r["value"], UI["col_weight"][lang]: r["weight"] * 100,
            UI["col_gain"][lang]: r["gain"], UI["col_gain_pct"][lang]: None if r["gain_pct"] is None else r["gain_pct"] * 100,
        } for r in sorted(prow, key=lambda r: -r["value"])])
        st.dataframe(df, hide_index=True, width="stretch", column_config={
            UI["col_value"][lang]: st.column_config.NumberColumn(format="euro"),
            UI["col_weight"][lang]: st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
            UI["col_gain"][lang]: st.column_config.NumberColumn(format="euro"),
            UI["col_gain_pct"][lang]: st.column_config.NumberColumn(format="%+.0f%%")})
        st.caption(UI["pf_how"][lang])
        invested_total = sum(r["value"] for r in prow)
        by_sector, by_market = {}, {}
        for r in prow:
            by_sector[r["sector"]] = by_sector.get(r["sector"], 0) + r["value"]
            by_market[r["market"]] = by_market.get(r["market"], 0) + r["value"]
        # Keep the 8 colours for the biggest sectors in a fixed order (the order of the SECTORS table)
        sector_order = [k for k in SECTORS if k in by_sector][:len(PALETTE)]
        market_order = [k for k in MARKETS if k in by_market]
        p1, _, p2 = st.columns([10, 1, 10])
        with p1:
            donut(by_sector, sector_order, SECTORS, invested_total, UI["chart_sector"][lang], lang,
                  center=UI["invested"][lang])
        with p2:
            donut(by_market, market_order, MARKETS, invested_total, UI["chart_market"][lang], lang,
                  center=UI["invested"][lang])

# ---- SIMULATIONS ------------------------------------------------------------
with T_SIM:
    st.caption(UI["sim_intro"][lang])

    # 1. PER
    with st.container(border=True):
        st.markdown(f"#### {UI['sim_per_t'][lang]}")
        room = sim.per_room(client)
        if not sim.per_eligible(client) or room <= 0:
            st.info(UI["sim_per_none"][lang])
        else:
            amount = st.slider(UI["sim_per_amount"][lang], 0, int(room), min(5000, int(room)), 500,
                               format="%d €", key=f"{cid}_per")
            r = sim.per_simulation(client, amount)
            m = st.columns(4)
            # Start from the real tax on the notice; the brackets only give the difference.
            real = avis.impot_net if avis.impot_net is not None else r["tax_before"]
            m[0].metric(UI["sim_tax_before"][lang], money(real, lang))
            m[1].metric(UI["sim_tax_after"][lang], money(max(real - r["saving"], 0), lang))
            m[2].metric(UI["sim_saving"][lang], money(r["saving"], lang))
            m[3].metric(UI["sim_real_cost"][lang], money(r["real_cost"], lang))
            if avis.revenus_source_etrangere:
                st.warning(UI["sim_foreign"][lang], icon=":material/info:")

    # 2. Flat tax or tax scale
    with st.container(border=True):
        st.markdown(f"#### {UI['sim_flat_t'][lang]}")
        st.caption(UI["sim_flat_help"][lang])
        i1, i2, i3 = st.columns(3)
        div = i1.number_input(UI["dividends"][lang], 0, 10_000_000, int(avis.revenus_capitaux_mobiliers or 0), 500,
                              key=f"{cid}_div")
        intr = i2.number_input(UI["interest"][lang], 0, 10_000_000, 0, 500, key=f"{cid}_int")
        gns = i3.number_input(UI["gains"][lang], 0, 10_000_000, int(avis.plus_values_mobilieres or 0), 500,
                              key=f"{cid}_gains")
        if div + intr + gns > 0:
            r = sim.flat_vs_scale(client, div, intr, gns)
            table = pd.DataFrame([
                {"": UI["income_tax"][lang], UI["flat_tax"][lang]: money(r["flat_ir"], lang),
                 UI["scale"][lang]: money(r["scale_ir"], lang)},
                {"": UI["social"][lang], UI["flat_tax"][lang]: money(r["social"], lang),
                 UI["scale"][lang]: money(r["social"], lang)},
                {"": UI["csg_back"][lang], UI["flat_tax"][lang]: money(0, lang),
                 UI["scale"][lang]: "−" + money(r["csg_saving"], lang)},
                {"": f"**{UI['total_cost'][lang]}**", UI["flat_tax"][lang]: money(r["flat"], lang),
                 UI["scale"][lang]: money(r["scale"], lang)}])
            st.table(table.set_index(""))
            key = "best_flat" if r["best"] == "flat" else "best_scale"
            st.success(UI[key][lang].format(d=money(r["difference"], lang)))
            st.caption(UI["rule_thumb"][lang])

    # 3. Portfolio
    with st.container(border=True):
        st.markdown(f"#### {UI['sim_pf_t'][lang]}")
        cash_now = sum(a.total_value for a in statement.accounts if a.account_type in ("compte_courant", "livret"))
        c1, c2 = st.columns([2, 1])
        invest = c1.slider(UI["sim_invest"][lang], 0, int(cash_now), 0, 1000, format="%d €", key=f"{cid}_inv")
        target = c2.selectbox(UI["sim_target"][lang], ["assurance_vie", "pea", "compte_titres"],
                              format_func=lambda k: ACCOUNT_LABELS[k][lang], key=f"{cid}_target")
        sell = 0.0
        if top_stock:
            sell = st.slider(UI["sim_sell"][lang].format(name=top_stock[0]), 0, 100, 0, 5, format="%d%%",
                             key=f"{cid}_sell") / 100
        new_client, info = sim.portfolio_what_if(client, invest, target, sell)
        new_total = new_client.statement.grand_total or 1
        new_stocks = [p.market_value for a in new_client.statement.accounts for p in a.positions
                      if p.asset_class == "equity"]
        m = st.columns(4)
        m[0].metric(UI["k_assets"][lang], money(new_client.statement.grand_total, lang),
                    delta=money(new_client.statement.grand_total - statement.grand_total, lang)
                    if info["tax"] else None, delta_color="inverse")
        d_cash = (total_cash(new_client) / new_total - cash / total) * 100
        d_stock = ((max(new_stocks) / new_total if new_stocks else 0) - (top_stock[1] / total if top_stock else 0)) * 100
        m[1].metric(UI["k_cash"][lang], pct(total_cash(new_client) / new_total, lang),
                    delta=f"{d_cash:+.0f} pts" if round(d_cash) else None, delta_color="off")
        m[2].metric(UI["k_stock"][lang], pct(max(new_stocks) / new_total, lang) if new_stocks else "-",
                    delta=f"{d_stock:+.0f} pts" if round(d_stock) else None, delta_color="off")
        m[3].metric(UI["sim_sale_tax"][lang], money(info["tax"], lang))
        new_flags = {f.rule_id: f for f in run_rules(new_client, lang)}
        old_flags = {f.rule_id: f for f in flags}
        st.markdown(f"**{UI['flags_after'][lang]}**")
        lines = []
        for rid, f in old_flags.items():
            lines.append(f"- {f.title}: "
                         f"**{UI['flag_gone'][lang] if rid not in new_flags else UI['flag_stays'][lang]}**")
        for rid, f in new_flags.items():
            if rid not in old_flags:
                lines.append(f"- {f.title}: **{UI['flag_new'][lang]}**")
        st.markdown("\n".join(lines) or "-")

# ---- UPDATE THE DOCUMENTS OF THIS CLIENT ------------------------------------
with T_UPDATE:
    st.markdown(f"#### {UI['update_t'][lang]}")
    st.caption(UI["update_help"][lang])

    def save_part(part, value):
        st.session_state.clients[cid]["data"][part] = value
        st.session_state[f"upd_ok_{cid}"] = True

    if st.session_state.pop(f"upd_ok_{cid}", False):
        st.success(UI["upd_done"][lang])
    names_now = " & ".join(p.name for p in people)
    with st.expander(UI["upd_avis"][lang]):
        pdf = st.file_uploader(UI["upd_pdf"][lang], type="pdf", disabled=not ai_unlocked, key=f"{cid}_upd_avis_pdf")
        if not ai_unlocked:
            st.caption(UI["ai_locked"][lang])
        elif pdf and st.button(UI["read_ai"][lang], key=f"{cid}_upd_avis_ai"):
            from engine.extractor import extract_avis
            from engine.pdf_reader import read_pdf_text
            with st.spinner(UI["reading"][lang]):
                save_part("avis", extract_avis(read_pdf_text(pdf)).model_dump())
                st.rerun()
        st.markdown(UI["upd_type"][lang])
        build = avis_form(f"{cid}_upd_avis_{record.get('v', 0)}", lang, base["avis"])
        if st.button(UI["upd_save"][lang], key=f"{cid}_upd_avis_save", type="primary"):
            try:
                save_part("avis", build(names_now).model_dump())
                st.rerun()
            except Exception as e:
                st.error(UI["error"][lang].format(e=e))
    with st.expander(UI["upd_stmt"][lang]):
        pdf = st.file_uploader(UI["upd_pdf"][lang], type="pdf", disabled=not ai_unlocked, key=f"{cid}_upd_stmt_pdf")
        if not ai_unlocked:
            st.caption(UI["ai_locked"][lang])
        elif pdf and st.button(UI["read_ai"][lang], key=f"{cid}_upd_stmt_ai"):
            from engine.extractor import extract_statement
            from engine.pdf_reader import read_pdf_text
            with st.spinner(UI["reading"][lang]):
                save_part("statement", extract_statement(read_pdf_text(pdf)).model_dump())
                st.rerun()
        st.markdown(UI["upd_type"][lang])
        build_s = statement_form(f"{cid}_upd_stmt_{record.get('v', 0)}", lang, base["statement"])
        if st.button(UI["upd_save"][lang], key=f"{cid}_upd_stmt_save", type="primary"):
            try:
                save_part("statement", build_s(names_now).model_dump())
                st.rerun()
            except Exception as e:
                st.error(UI["error"][lang].format(e=e))

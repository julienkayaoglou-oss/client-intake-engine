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
import streamlit.components.v1 as components
from dotenv import load_dotenv

from engine.brief import quick_brief
from engine.countries import COUNTRIES, COUNTRY_CHOICES
from engine.i18n import LANGS, country, money, pct, t
from engine import incometax as itx, livenews, market as mkt, strategy, track
from engine.presentation import build_pdf, build_pptx
from engine.portfolio import MARKETS, SECTORS, annual_income, apply_live, positions_table
from engine import simulate as sim
from engine.report import brief_to_pdf
from engine.rules import marginal_rate, run_rules, total_cash
from engine.schema import Account, AvisImpot, ClientFile, ClientProfile, Person, Position, Statement
from engine.sources import N, SOURCES
from engine.news import GROUPS as NEWS_GROUPS, NEWS, NEWS_CHECKED, STATUS as NEWS_STATUS, relevant as relevant_news, source_info
from engine.ui_text import (ACCOUNT_LABELS, AVIS_FIELDS, CLASS_LABELS, HOW, RULES_TABLE, SAMPLE_LABELS,
                            SITUATIONS, STEPS, UI)
from engine.validator import run_checks
from engine import estate as est, fees as feesmod, followup, kyc as kycmod, retirement, suitability as suit, wealth, worldmap

load_dotenv()  # reads ANTHROPIC_API_KEY (and APP_PASSWORD) from the .env file on your computer
st.set_page_config(page_title="Client Intake Engine", page_icon=":material/account_balance:", layout="wide")

ROOT = Path(__file__).parent
CLIENT_DIR = ROOT / "sample_data" / "clients"
GITHUB = "https://github.com/julienkayaoglou-oss/client-intake-engine"
SAMPLE_ORDER = ["mercier", "durand", "martin"]
FIRST_NO = 100241  # client numbers start here (fictional)

# Chart colours: one fixed colour per category (validated palette, colour-blind safe in this order).
PALETTE = ["#3d4fb8", "#d08a3c", "#1d93a6", "#c45f86", "#7656a8", "#7a9a2e", "#2f6db3", "#b8462f"]  # validated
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
/* One font, one accent colour, lots of white space. */
:root {--ink:#1d2320; --muted:#6b736f; --line:#e7e9e6; --soft:#f5f6f4; --green:#3d4fb8; --mint:#eaf4ef;
       --red:#c0392b; --redbg:#fbeceA; --amber:#a86400; --amberbg:#fbf3e3; --okgreen:#2e7d46;
       --font:"Plus Jakarta Sans",sans-serif;}
.block-container {padding-top: 2.6rem; max-width: 1180px;}
h1, h2, h3, h4 {font-family:var(--font); font-weight:600; letter-spacing:-0.015em; color:var(--ink);}
.cc {font-size:.68rem; font-weight:600; background:var(--soft); color:var(--muted); border:1px solid var(--line);
     border-radius:4px; padding:0 .28rem; margin-left:.2rem;}
.red {color: var(--red); font-weight:500;}
/* sidebar brand */
.brand {display:flex; align-items:center; gap:.6rem; margin:-.8rem 0 1.1rem 0;}
.brand .mark {width:30px; height:30px; border-radius:8px; background:var(--green); flex-shrink:0;}
.brand .name {font-size:1.05rem; font-weight:600; color:var(--ink); line-height:1.1;}
.brand small {display:block; color:var(--muted); font-size:.74rem; font-weight:400; margin-top:.1rem;}
/* home */
.hello {margin:0 0 1.4rem 0;}
.hello h1 {font-size:1.9rem; font-weight:600; margin:0; padding:0;}
.hello p {color:var(--muted); margin:.25rem 0 0 0;}
/* client header */
.chead {display:flex; justify-content:space-between; align-items:flex-start; padding:.2rem 0 1rem 0;
        border-bottom:1px solid var(--line); margin-bottom:.6rem;}
.chead h2 {font-size:1.75rem; font-weight:600; margin:0; padding:0;}
.chead .sub {color:var(--muted); margin-top:.15rem;}
.chead .no {text-align:right; color:var(--muted); font-size:.76rem;}
.chead .no b {display:block; font-size:1.05rem; color:var(--ink); font-weight:600; font-variant-numeric:tabular-nums;}
/* guided tour */
.tour {background:#eef0fc; border-left:4px solid #3d4fb8; border-radius:10px; padding:.75rem 1rem; margin:.2rem 0 .5rem 0;}
.tour .k {font-size:.76rem; color:#3d4fb8; font-weight:600; text-transform:uppercase; letter-spacing:.04em;}
.tour h4 {margin:.1rem 0 .2rem 0; padding:0; font-size:1.05rem; font-weight:600;}
.tour p {margin:0; color:#3d4541;}
.tags {margin-top:.7rem; display:flex; gap:.4rem; flex-wrap:wrap;}
.tags > span {background:var(--soft); border-radius:999px; padding:.15rem .65rem; font-size:.84rem; color:#3d4541;}
/* number cards */
.kpis {display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:.75rem; margin:.7rem 0 1.4rem 0;}
.kpi {border-radius:12px; padding:.95rem 1rem; background:#fff; border:1px solid var(--line);}
.kpi .l {color:var(--muted); font-size:.82rem; font-weight:500;}
.kpi .v {color:var(--ink); font-size:1.45rem; font-weight:600; margin:.25rem 0 .1rem 0; white-space:nowrap;
         letter-spacing:-.01em; font-variant-numeric:tabular-nums;}
.kpi .s {color:var(--muted); font-size:.78rem;}
.kpi .v.long {font-size:1.12rem; line-height:2.32rem; position:relative; top:.1rem;}
.kpi.warn .v {color:var(--ink);}
.att {display:inline-flex; align-items:center; margin-top:.45rem; background:#fff; border-radius:999px; padding:.1rem .55rem; font-size:.74rem; font-weight:600; color:#2f3c96;}
.att .dot {background:#e8875f; margin-right:.35rem;}
/* client cards on the home page */
[class*="st-key-card_"] {background:#fff; border:1px solid var(--line); border-radius:14px;
                          padding:1.1rem 1.1rem 1rem 1.1rem; height:100%; transition:border-color .15s, box-shadow .15s;}
[class*="st-key-card_"]:hover {border-color:#cfd6d2; box-shadow:0 6px 18px rgba(29,35,32,.06);}
[class*="st-key-card___new__"] {background:var(--soft); border:1px dashed #d3d8d4;}
.cno {font-size:.74rem; color:var(--muted); font-variant-numeric:tabular-nums;}
.cname {font-size:1.1rem; font-weight:600; color:var(--ink); margin:.35rem 0 .1rem 0;}
.cdesc {color:var(--muted); font-size:.86rem; min-height:2.7em;}
.cnum {font-size:1.35rem; font-weight:600; color:var(--ink); margin:.8rem 0 0 0; font-variant-numeric:tabular-nums;}
.cmeta {color:var(--muted); font-size:.84rem; margin-bottom:.8rem;}
.dot {display:inline-block; width:7px; height:7px; border-radius:50%; margin-right:.3rem; vertical-align:1px;}
/* flag cards */
[class*="st-key-flag_"] {background:#fff; border:1px solid var(--line); border-radius:12px; padding:1rem 1.2rem;}
.prio {display:inline-block; font-size:.72rem; font-weight:600; border-radius:999px; padding:.1rem .55rem;}
.prio.high {background:var(--redbg); color:var(--red);} .prio.medium {background:var(--amberbg); color:var(--amber);}
.prio.low {background:var(--mint); color:var(--okgreen);}
.ftitle {font-size:1.08rem; font-weight:600; color:var(--ink); margin:.45rem 0 .3rem 0;}
/* steps */
.step {border:1px solid var(--line); border-radius:12px; padding:1rem; height:100%;}
.step .n {width:26px; height:26px; border-radius:50%; display:flex; align-items:center; justify-content:center;
          font-size:.85rem; font-weight:600; background:var(--mint); color:var(--green);}
.step b {display:block; margin:.5rem 0 .2rem 0; font-size:1rem; font-weight:600;}
.badge {display:inline-block; padding:0 .4rem; font-size:.66rem; font-weight:600; border-radius:4px; margin-left:.35rem;
        vertical-align:2px; background:var(--soft); color:var(--muted); border:1px solid var(--line);}
/* donut legend */
.legend {width:100%; border-collapse:collapse; font-size:.88rem;}
.legend td {padding:6px 4px; border-bottom:1px solid #f0f1ef;}
.legend td.num {text-align:right; white-space:nowrap; color:#333; font-variant-numeric:tabular-nums;}
.legend .sw {display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:7px; vertical-align:0;}
.ctitle2 {font-size:1rem; font-weight:600; color:var(--ink);}
.ledger {width:100%; border-collapse:collapse; font-size:.92rem; margin:.2rem 0 .3rem 0;}
.ledger td {padding:.38rem .2rem; border-bottom:1px solid var(--line);}
.ledger td.a {text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; width:10.5rem;}
.ledger tr.sub td {color:var(--muted); font-size:.85rem;}
.ledger tr.sub td:first-child {padding-left:1.1rem;}
.ledger tr.tot td {font-weight:600; color:var(--ink); border-bottom:none; border-top:2px solid #c9cff3;}
.stepno {display:inline-flex; align-items:center; justify-content:center; width:1.7rem; height:1.7rem; border-radius:50%;
         background:#2f3c96; color:#fff; font-weight:600; font-size:.85rem; margin-right:.6rem;}
.steph {font-size:1.05rem; font-weight:600; color:var(--ink); display:flex; align-items:center; margin:.1rem 0 .2rem 0;}
.section {font-size:1.15rem; font-weight:600; color:var(--ink); margin:1.6rem 0 .7rem 0;}
</style>
""", unsafe_allow_html=True)


# Shared colour touches: avatars, flag borders, soft stats.
st.markdown("""
<style>
.av {width:42px; height:42px; border-radius:50%; display:flex; align-items:center; justify-content:center;
     font-weight:600; font-size:.95rem; background:var(--avbg,#eaf4ef); color:var(--avfg,#16775c);}
.ctop {display:flex; justify-content:space-between; align-items:center;}
.chead .who {display:flex; gap:1rem; align-items:center;}
.chead .av {width:56px; height:56px; font-size:1.2rem;}
.stats {display:flex; gap:.6rem; margin-top:1rem; flex-wrap:wrap;}
.stats div {border-radius:12px; padding:.55rem .9rem; font-size:.84rem; color:var(--muted); background:var(--soft);}
.stats b {display:block; font-size:1.15rem; color:var(--ink); font-weight:600; font-variant-numeric:tabular-nums;}
[class*="st-key-flag_high"] {border-left:4px solid #e0705f !important;}
[class*="st-key-flag_medium"] {border-left:4px solid #e3a93b !important;}
[class*="st-key-flag_low"] {border-left:4px solid #5fb489 !important;}
.kpi .ic {width:28px; height:28px; border-radius:8px; margin-bottom:.55rem; background:var(--icbg,#eaf4ef);}
</style>
""", unsafe_allow_html=True)

# The look of the app: white page, indigo frame and band, cool tints on number cards.
LOOK_CSS = """
.stApp, [data-testid="stHeader"] {background:#ffffff;}
.probox {background:#e6e9fc; border-radius:14px; padding:1.1rem 1.3rem; margin-bottom:.6rem;}
.probox .l {color:#4f5a8f; font-size:.85rem;} .probox .v {font-size:1.9rem; font-weight:700; color:#1d2320; line-height:1.3;}
.probox .s {color:#6b736f; font-size:.82rem; margin-bottom:.8rem;}
.segs {display:grid; grid-template-columns:repeat(5,1fr); gap:4px;}
.seg {background:#fff; border-radius:6px; height:30px; display:flex; align-items:center; justify-content:center;}
.seg span {font-size:.72rem; color:#6b736f;} .seg.on {background:#3d4fb8;} .seg.on span {color:#fff;}
.hello, .chead {background:#2f3c96; border:none; border-radius:18px; color:#fff;}
.hello {padding:1.5rem 1.8rem;}
.chead {padding:1.3rem 1.6rem;}
.hello h1, .chead h2, .chead .no b {color:#fff;}
.hello p, .chead .sub, .chead .no {color:#c9cff3;}
.stats div {background:rgba(255,255,255,.12); color:#c9cff3;} .stats b {color:#fff;}
.chead .tags > span {background:rgba(255,255,255,.14); color:#fff;}
.chead .cc {background:rgba(255,255,255,.2); color:#fff; border-color:transparent;}
.chead .av {background:#fff !important; color:#2f3c96 !important;}
/* number cards: one family of cool tints that sit well with indigo */
.kpi {border-color:transparent;}
.kpi:nth-child(3n+1) {background:#e6e9fc;}
.kpi:nth-child(3n+2) {background:#e3eefb;}
.kpi:nth-child(3n+3) {background:#ece7fb;}
.kpi .l {color:#4f5a8f;}
.kpi .ic {display:none;}
/* depth: soft shadows instead of grey borders */
[class*="st-key-card_"]:not([class*="st-key-card___new__"]) {border-color:#eceef6 !important;}
[class*="st-key-card_"]:not([class*="st-key-card___new__"]), [class*="st-key-flag_"] {border-top-color:#eceef6 !important; border-right-color:#eceef6 !important;
    border-bottom-color:#eceef6 !important;
    box-shadow:0 1px 2px rgba(31,41,99,.04), 0 8px 24px rgba(31,41,99,.06);}
[class*="st-key-card_"]:not([class*="st-key-card___new__"]):hover {transform:translateY(-2px);
    box-shadow:0 2px 4px rgba(31,41,99,.06), 0 14px 32px rgba(31,41,99,.10);}
[class*="st-key-card___new__"] {background:#f7f8fd; border-color:#c9cff3;}
.hello, .chead {box-shadow:0 12px 30px rgba(47,60,150,.18);}
/* sidebar on indigo */
.brand .mark {background:#fff;} .brand .name {color:#fff;} .brand small {color:#c9cff3;}
[data-testid="stSidebar"] a {color:#c9cff3 !important;}
/* simulation numbers: same size and weight as the number cards */
[data-testid="stMetricValue"] {font-size:1.45rem !important; font-weight:600; font-variant-numeric:tabular-nums;}
[data-testid="stMetricLabel"] p {color:#4f5a8f; font-size:.82rem;}
/* news cards */
[class*="st-key-news_"] {background:#fff; border:1px solid #eceef6; border-radius:12px; padding:1rem 1.2rem;
    box-shadow:0 1px 2px rgba(31,41,99,.04), 0 8px 24px rgba(31,41,99,.06);}
.nmeta {display:flex; gap:.45rem; align-items:center; flex-wrap:wrap;}
.ngroup {font-size:.72rem; font-weight:600; border-radius:999px; padding:.1rem .55rem; background:#e6e9fc; color:#2f3c96;}
.nstat {font-size:.72rem; font-weight:600; border-radius:999px; padding:.1rem .55rem; background:#f1f2f6; color:#555d75;}
.nstat.proposed, .nstat.upcoming {background:#fcf1dc; color:#8a5300;}
.nstat.decided {background:#e3f3ea; color:#1d6b45;}
.ndate {font-size:.78rem; color:var(--muted); margin-left:auto;}
.ntext {color:#3d4541; margin-bottom:.6rem;}
.nwhy {background:#f3f4fd; border-radius:10px; padding:.6rem .8rem; font-size:.9rem; color:#2c3352;}
.nwhy b, .ndisc b {display:block; font-size:.78rem; color:#4f5a8f; margin-bottom:.2rem; font-weight:600;}
.ndisc {padding:.6rem 0; font-size:.9rem;}
.hnews {display:grid; grid-template-columns:90px 1fr auto; gap:1rem; align-items:center; padding:.75rem 0; border-bottom:1px solid #eceef6;}
.hnews .t {font-weight:600; color:var(--ink);} .hnews .t a {color:var(--ink); text-decoration:none;} .hnews .t a:hover {color:#3d4fb8;} .hnews .d {color:var(--muted); font-size:.82rem;}
.hnews .who span {display:inline-block; font-size:.76rem; background:#e6e9fc; color:#2f3c96; border-radius:999px; padding:.1rem .55rem; margin-left:.25rem;}
.hnews .who em {font-size:.78rem; color:var(--muted); font-style:normal;}
/* alignment: same height for labels and texts so numbers line up */
.kpi {display:flex; flex-direction:column;}
.kpi .l {min-height:2.5em; line-height:1.25;}
.cdesc {min-height:4.35em; line-height:1.45;}
.att {align-self:flex-start;}
[class*="st-key-flag_"][class*="_top"] .ftitle {min-height:2.6em; line-height:1.3;}
"""
st.markdown(f"<style>{LOOK_CSS}</style>", unsafe_allow_html=True)
AV = [("#e6e9fc", "#3d4fb8"), ("#e3eefb", "#2a62a8"), ("#ece7fb", "#6a4fb0"), ("#e2f1f4", "#22708a"), ("#f3e6f3", "#8a4386")]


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
    c1 = center.mark_text(fontSize=18, fontWeight=600, color="#1c2321", dy=-6, font="Plus Jakarta Sans").encode(text="a:N")
    c2 = center.mark_text(fontSize=12, color="#666", dy=14).encode(text="b:N")
    st.markdown(f'<div class="ctitle2">{title}</div>', unsafe_allow_html=True)
    chart = (ring + labels_ + c1 + c2).properties(height=300)
    st.altair_chart(chart.configure(background="transparent").configure_view(stroke=None), width="stretch")
    legend = "".join(
        f'<tr><td><span class="sw" style="background:{r["color"]}"></span>{r["name"]}</td>'
        f'<td class="num">{money(r["value"], lang)}</td><td class="num"><b>{r["pct"]}</b></td></tr>'
        for r in rows)
    st.markdown(f'<table class="legend">{legend}</table>', unsafe_allow_html=True)


def initials(text):
    words = [w for w in text.replace("&", " ").split() if w[:1].isalpha()]
    return "".join(w[0] for w in words[:2]).upper() or "?"


def kpi_cards(items, cols=None):
    """items: (label, value, small text, warn?) -> a row of number cards. cols: fixed number of cards per row."""
    watch = {"en": "To watch", "fr": "À surveiller", "de": "Im Blick behalten"}[lang]
    html = "".join(f'<div class="kpi{" warn" if w else ""}"><div class="ic"></div><div class="l">{lbl}</div><div class="v{" long" if len(str(v)) > 13 else ""}">{v}</div>'
                   f'<div class="s">{sub}</div>'
                   + (f'<div class="att"><span class="dot"></span>{watch}</div>' if w else "") + '</div>'
                   for lbl, v, sub, w in items)
    style = f' style="grid-template-columns:repeat({cols},minmax(0,1fr))"' if cols else ""
    st.markdown(f'<div class="kpis"{style}>{html}</div>', unsafe_allow_html=True)


def set_mode(mode, pick=None):
    """Navigation: which page to show (home, view, add, compare, about) and which client."""
    st.session_state.mode = mode
    st.session_state.pick = pick


# Guided tour: (client, tab) for each step. Texts are in UI["tour"].
TOUR = [("mercier", "overview"), ("mercier", "flags"), ("mercier", "tax"), ("mercier", "track"),
        ("mercier", "map"), ("durand", "estate"), ("durand", "brief")]


def tour_go(i=None):
    """Start, move or end the guided tour. i = step index, None = end."""
    if i is None or not 0 <= i < len(TOUR):
        st.session_state.pop("tour", None)
        return
    who, tab = TOUR[i]
    st.session_state.tour = i
    st.session_state.next_pick = who
    st.session_state.mode = "view"
    st.session_state[f"tab_{who}"] = tab
    st.session_state.nav_n = st.session_state.get("nav_n", 0) + 1  # new tab keys: the browser opens the chosen tab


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
# LIVE MARKET DATA (cached: prices 15 min, dividends and splits 6 hours, history and search 1 hour)
# ---------------------------------------------------------------------------
@st.cache_data(ttl=900, show_spinner=False)
def cached_quote(sym):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return mkt.quote(sym), datetime.now(ZoneInfo("Europe/Paris")).strftime("%H:%M")


@st.cache_data(ttl=900, show_spinner=False)
def cached_rate(cur):
    return mkt.eur_rate(cur)


@st.cache_data(ttl=21600, show_spinner=False)
def cached_div_splits(sym):
    return mkt.dividends_12m(sym), mkt.splits_5y(sym)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_history(sym):
    return mkt.history(sym)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_search(text):
    return mkt.search(text)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_official_news():
    return livenews.official_news()


@st.cache_data(ttl=3600, show_spinner=False)
def cached_company_news(sym):
    return livenews.company_news(sym)


def live_market(c):
    """Live price, dividends and splits (in euros) for every share of the client we can find on Yahoo."""
    out = {"prices": {}, "div": {}, "splits": {}, "time": None}
    for a in c.statement.accounts:
        for p in a.positions:
            sym = mkt.YAHOO.get(p.isin)
            if p.asset_class != "equity" or not sym:
                continue
            q, t_ = cached_quote(sym)
            rate = cached_rate(q["currency"]) if q else None
            if q and rate:
                out["prices"][p.isin] = q["price"] * rate
                out["time"] = t_
            div, spl = cached_div_splits(sym)
            if div is not None and rate:
                out["div"][p.isin] = div * rate
            out["splits"][p.isin] = spl
    return out


# ---------------------------------------------------------------------------
# SIDEBAR: language, AI lock, search, client list
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><div class="mark"></div><div><div class="name">Client Intake</div>'
                '<small>France · Luxembourg</small></div></div>', unsafe_allow_html=True)
    lang = st.segmented_control("Language", list(LANGS), format_func=str.upper, default="en", key="lang",
                                label_visibility="collapsed") or "en"
    st.toggle(UI["live_toggle"][lang], value=True, key="live_prices", help=UI["live_help"][lang])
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
    st.button(UI["tour_btn"][lang], icon=":material/tour:", on_click=tour_go, args=(0,), width="stretch",
              help=UI["tour_help"][lang], key="tour_side",
              type="primary" if "tour" in st.session_state and mode == "view" else "tertiary")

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
                     f'<span style="color:#6b736f;font-size:.88rem">{text}</span></div>', unsafe_allow_html=True)


def num_fr(x, lang, dec=1):
    """12345.6 -> '12 345,6' in French and German, '12,345.6' in English."""
    txt = f"{x:,.{dec}f}"
    return txt if lang == "en" else txt.replace(",", " ").replace(".", ",")


def rate_txt(x, lang):
    """1.7 % with the right decimals: 0.017 -> '1,7 %', 0.0263 -> '2,63 %'."""
    txt = f"{x * 100:.2f}".rstrip("0").rstrip(".")
    return txt + "%" if lang == "en" else txt.replace(".", ",") + " %"


def date_txt(iso, lang):
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}" if lang != "en" else f"{y}-{m}-{d}"


def render_news(items, lang):
    """News cards: what happened, why it concerns this client, what to discuss, sources."""
    for i, n in enumerate(items):
        with st.container(key=f"news_{n['group']}_{i}"):
            st.markdown(f'<div class="nmeta"><span class="ngroup">{NEWS_GROUPS[n["group"]][lang]}</span>'
                        f'<span class="nstat {n["status"]}">{NEWS_STATUS[n["status"]][lang]}</span>'
                        f'<span class="ndate">{date_txt(n["date"], lang)}</span></div>'
                        f'<div class="ftitle">{n["title"][lang]}</div><div class="ntext">{n["text"][lang]}</div>',
                        unsafe_allow_html=True)
            w1, w2 = st.columns(2, gap="large")
            if n.get("why"):
                w1.markdown(f'<div class="nwhy"><b>{UI["news_why"][lang]}</b>'
                            + "".join(f"<div>{x}</div>" for x in n["why"]) + "</div>", unsafe_allow_html=True)
            w2.markdown(f'<div class="ndisc"><b>{UI["discuss"][lang]}</b><div>{n["discuss"][lang]}</div></div>',
                        unsafe_allow_html=True)
            st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(f"[{source_info(u)[0]}]({u})" for u in n["sources"]))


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
    _all = [ClientFile(**v["data"]) for v in st.session_state.clients.values()]
    _urg = sum(sum(f.priority == "high" for f in run_rules(c, lang)) for c in _all)
    _lbl = {"en": ("clients", "under advice", "urgent topics"), "fr": ("clients", "de patrimoine suivi", "sujets urgents"),
            "de": ("Kunden", "betreutes Vermögen", "dringende Themen")}[lang]
    st.markdown(f'<div class="hello"><h1>{UI["home_hello"][lang]}</h1><p>{UI["home_hint"][lang]}</p>'
                f'<div class="stats"><div><b>{len(_all)}</b>{_lbl[0]}</div>'
                f'<div><b>{money(sum(c.statement.grand_total for c in _all), lang)}</b>{_lbl[1]}</div>'
                f'<div><b>{_urg}</b>{_lbl[2]}</div></div></div>', unsafe_allow_html=True)
    _hc, _ = st.columns([1, 3])
    _hc.button(UI["tour_btn"][lang], icon=":material/tour:", on_click=tour_go, args=(0,), key="tour_home",
               help=UI["tour_help"][lang], type="primary", width="stretch")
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
                    _bg, _fg = AV[keys.index(k) % len(AV)]
                    st.markdown(f'<style>.st-key-card_{k} {{--avfg:{_fg};}}</style>'
                                f'<div class="ctop" style="--avbg:{_bg};--avfg:{_fg}"><div class="av">{initials(title)}</div>'
                                f'<div class="cno">{UI["client_no"][lang]} {no_of(k)}</div></div>'
                                f'<div class="cname">{title}</div><div class="cdesc">{desc.strip()}</div>'
                                f'<div class="cnum">{money(c.statement.grand_total, lang)}</div>'
                                f'<div class="cmeta">{UI["n_flags_txt"][lang].format(n=len(fl))}'
                                f'{urgent_txt}</div>',
                                unsafe_allow_html=True)
                    st.button(UI["open"][lang], icon=":material/arrow_forward:", icon_position="right", key=f"open_{k}", on_click=set_mode, args=("view", k),
                              width="stretch")
    # This week's news, with the clients each one concerns.
    st.markdown(f'<div class="section">{UI["home_news"][lang]}</div>', unsafe_allow_html=True)
    who = {}
    for k in keys:
        for n in relevant_news(ClientFile(**st.session_state.clients[k]["data"]), lang):
            who.setdefault(n["id"], []).append(label_of(k, lang).split(":")[0])
    rows = ""
    for n in sorted(NEWS, key=lambda x: x["date"], reverse=True)[:6]:
        names = "".join(f"<span>{x}</span>" for x in who.get(n["id"], [])) or f'<em>{UI["news_nobody"][lang]}</em>'
        rows += (f'<div class="hnews"><div class="d">{date_txt(n["date"], lang)}</div>'
                 f'<div><div class="t">{n["title"][lang]}</div><div class="d">{NEWS_GROUPS[n["group"]][lang]} · '
                 f'{source_info(n["sources"][0])[0]}</div></div><div class="who">{names}</div></div>')
    st.markdown(rows, unsafe_allow_html=True)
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
                     UI["k_net"][lang]: wealth.net_wealth(c)["net"],
                     UI["k_assets"][lang]: c.statement.grand_total,
                     UI["t_profile"][lang]: suit.PROFILES[suit.profile_for(c)["level"]][lang] if c.profile.risk else "–",
                     UI["kyc_score"][lang]: kycmod.check(c)["score"] * 100,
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
        UI["k_net"][lang]: st.column_config.NumberColumn(UI['k_net'][lang] + ' (€)', format="localized"),
        UI["k_assets"][lang]: st.column_config.NumberColumn(UI['k_assets'][lang] + ' (€)', format="localized"),
        UI["k_income"][lang]: st.column_config.NumberColumn(UI['k_income'][lang] + ' (€)', format="localized"),
        UI["k_tmi"][lang]: st.column_config.NumberColumn(format="%.0f%%"),
        UI["kyc_score"][lang]: pcol(UI["kyc_score"][lang]),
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
_, exp_col, pop_col = st.columns([4, 1, 1])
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
                                 country_of_work=None if work == "None" else work, kyc=d.get("kyc")))
    children = st.number_input(UI["children"][lang], 0, 15, base["profile"]["children"], key=f"{cid}kids")
    bp = base["profile"]
    u_opts = UI["union_opts"][lang]
    default_union = bp.get("union") or ("marriage" if avis.situation_famille == "marie_pacse"
                                        else "single" if len(people) < 2 else "cohabiting")
    union = st.selectbox(UI["union"][lang], list(u_opts), list(u_opts).index(default_union),
                         format_func=lambda k: u_opts[k], key=f"{cid}union{lang}")
    regime = bp.get("regime")
    if union == "marriage":
        r_opts = UI["regime_opts"][lang]
        regime = st.selectbox(UI["regime"][lang], list(r_opts), list(r_opts).index(regime or "communaute"),
                              format_func=lambda k: r_opts[k], key=f"{cid}regime{lang}")
    has_will = st.checkbox(UI["has_will"][lang], bp.get("has_will", False), key=f"{cid}will")
    b_opts = UI["av_benef_opts"][lang]
    av_benef = st.selectbox(UI["av_benef"][lang], list(b_opts), list(b_opts).index(bp.get("av_beneficiary", "spouse")),
                            format_func=lambda k: b_opts[k], key=f"{cid}avb{lang}")

profile = ClientProfile(**{**base["profile"], "people": [p.model_dump() for p in people], "children": children,
                           "union": union, "regime": regime, "has_will": has_will, "av_beneficiary": av_benef})
client = ClientFile(profile=profile, avis=avis, statement=statement)
statement_doc = statement  # the statement as written, for the Documents tab
# Live prices: each share = number of shares x live price. Every number below then uses live values.
live = live_market(client) if st.session_state.get("live_prices", True) else None
if live and live["prices"]:
    client, live_changed = apply_live(client, live["prices"])
    statement = client.statement
if not st.session_state.get("live_prices", True):
    live_txt = UI["live_off"][lang]
elif live and live["prices"]:
    live_txt = UI["live_fake"][lang] if mkt.FAKE else UI["live_ok"][lang].format(t=live["time"])
else:
    live_txt = UI["live_none"][lang]
income = annual_income(client, live["div"] if live else {})
checks = run_checks(client, lang)
flags = run_rules(client, lang)
tmi = marginal_rate(avis.revenu_imposable, avis.nombre_parts) if avis.revenu_imposable else None
total = statement.grand_total or 1
cash = total_cash(client)
stocks = [(p.name, p.market_value) for a in statement.accounts for p in a.positions if p.asset_class == "equity"]
top_stock = max(stocks, key=lambda x: x[1]) if stocks else None
per_room = (avis.plafond_per_declarant1 or 0) + (avis.plafond_per_declarant2 or 0)
# Full balance sheet, investor profile, fees (private banker tools)
nw = wealth.net_wealth(client)
ifi_r = wealth.ifi(client)
bud = wealth.budget_view(client)
emerg = wealth.emergency(client, cash)
risk_p = suit.profile_for(client)
kyc_r = kycmod.check(client)
ade = suit.adequacy(client, risk_p["max_sri"]) if risk_p else None
fee_r = feesmod.fees(client)


def save_many(updates: dict, tab=None):
    """Store several facts at once (keys of the profile; 'people' items are merged person by person)."""
    prof_ = st.session_state.clients[cid]["data"]["profile"]
    for k, v in updates.items():
        prof_[k] = v
    st.session_state[f"saved_{cid}"] = True
    if tab:
        st.session_state[f"tab_{cid}"] = tab
    st.rerun()


def save_profile(key, value, tab=None):
    """Store a fact typed by the advisor in the client file, then redraw the page on the same tab."""
    st.session_state.clients[cid]["data"]["profile"][key] = value
    st.session_state[f"saved_{cid}"] = True
    if tab:
        st.session_state[f"tab_{cid}"] = tab
    st.rerun()
n_ok = sum(c.passed for c in checks)

tags = []
for p in people:
    tags.append(f'{p.name.split()[0]}, {p.age} {UI["years"][lang]} {" ".join(flag(c) for c in p.nationalities)}')
    if p.country_of_work and p.country_of_work != p.country_of_residence:
        tags.append(f'{UI["works_in"][lang]} {country(p.country_of_work, lang)}')
family = UI["couple"][lang] if avis.situation_famille == "marie_pacse" else SITUATIONS[avis.situation_famille][lang]
tags.append(f'{family} · {children} {UI["children"][lang] if lang == "de" else UI["children"][lang].lower()} · {avis.nombre_parts:g} {UI["tax_parts"][lang]}')
_bg, _fg = AV[list(st.session_state.clients).index(cid) % len(AV)]
banner_slot.markdown(f'''<div class="chead" style="--avbg:{_bg};--avfg:{_fg}"><div class="who"><div class="av">{initials(title)}</div><div><h2>{title}</h2><div class="sub">{desc.strip()}</div>
<div class="tags">{"".join(f'<span>{x}</span>' for x in tags)}</div></div></div>
<div class="no">{UI["client_no"][lang]}<b>{no_of(cid)}</b></div></div>''', unsafe_allow_html=True)

# ---- Guided tour: one box under the banner, with Back / Next / End ---------
_ti = st.session_state.get("tour")
if _ti is not None and TOUR[_ti][0] == cid:
    _tt, _tx = UI["tour"][lang][_ti]
    st.markdown(f'<div class="tour"><div class="k">{UI["tour_btn"][lang]} · {UI["tour_step"][lang].format(i=_ti + 1, n=len(TOUR))}</div>'
                f'<h4>{_tt}</h4><p>{_tx}</p></div>', unsafe_allow_html=True)
    _b1, _b2, _, _b3 = st.columns([1, 1, 3, 1])
    _b1.button(UI["tour_prev"][lang], icon=":material/arrow_back:", on_click=tour_go, args=(_ti - 1,), key="tour_prev",
               disabled=_ti == 0, width="stretch")
    _last = _ti == len(TOUR) - 1
    _b2.button(UI["tour_done"][lang] if _last else UI["tour_next"][lang], type="primary", key="tour_next",
               icon=":material/check:" if _last else ":material/arrow_forward:",
               on_click=tour_go, args=(None if _last else _ti + 1,), width="stretch")
    _b3.button(UI["tour_end"][lang], icon=":material/close:", on_click=tour_go, key="tour_end", type="tertiary", width="stretch")

news_items = relevant_news(client, lang)

# ---- CLIENT PRESENTATION (PowerPoint and PDF) -------------------------------
@st.cache_data(ttl=6 * 3600, show_spinner=False)
def track_cached(purchases_json: str, bench: str, fake: bool):
    from engine.schema import Purchase as _P
    ps = [_P(**x) for x in json.loads(purchases_json)]
    b = track.basket(ps, bench)
    return b, track.curve(ps, b["rows"], bench)


def deck_track():
    """Slide 'track record' when the client has past purchases (prices from Yahoo, cached)."""
    if not profile.purchases:
        return None
    try:
        b_, _ = track_cached(json.dumps([x.model_dump() for x in profile.purchases], sort_keys=True), "world", mkt.FAKE)
    except Exception:
        return None
    ok = sorted([r for r in b_["rows"] if r.get("found")], key=lambda r: -r["value"])
    if not ok:
        return None
    t_ = b_["total"]
    kk = UI["tr_kpi"][lang]
    return {"title": UI["pf_tabs"][lang][1], "kicker": UI["tr_kpi_sub"][lang][0].format(d=date_txt(t_["first"], lang)),
            "hero": [(kk[0], money(t_["cost"], lang), ""), (kk[1], money(t_["value"], lang), ""),
                     (kk[2], money(t_["gain"], lang), UI["tr_kpi_sub"][lang][2].format(p=pct(t_["gain_pct"], lang)))],
            "rows": [(r["name"], date_txt(r["date"], lang), money(r["value"], lang), pct(r["gain_pct"], lang), r["value"]) for r in ok]}


def make_deck():
    from engine.presentation import short
    from datetime import date
    _, by_class_ = asset_split(statement)
    prow_ = sorted(positions_table(statement), key=lambda r: -r["value"])
    labels = {k: UI[f"deck_{k}"][lang] for k in ("cover_kicker", "client_no", "glance", "split", "top", "news", "sources")}
    labels["topics"] = UI["deck_topics3"][lang]
    return {
        "title": title, "subtitle": desc.strip(), "client_no": str(no_of(cid)),
        "date": date.today().strftime("%d/%m/%Y") if lang != "en" else date.today().isoformat(),
        "labels": labels,
        "hero": [(UI["k_net"][lang], money(nw["net"], lang), UI["k_net_sub"][lang]) if profile.real_estate else
                 (UI["k_assets"][lang], money(statement.grand_total, lang), UI["kpi_assets_sub"][lang]),
                 (UI["k_income_year"][lang], money(income["total"], lang), UI["k_income_year_sub"][lang]),
                 (UI["k_tmi"][lang], pct(tmi, lang) if tmi is not None else "-", UI["kpi_tmi_sub"][lang])],
        "glance_note": UI["deck_glance_note"][lang].format(n=len(flags), h=sum(f.priority == "high" for f in flags)),
        "donut": (UI["bil_chart"][lang], [(UI["bil_cat"][lang][k], money(v, lang), v) for k, v in
                                          {"cash": cash, "invest": statement.grand_total - cash,
                                           "main_home": sum(p.value for p in profile.real_estate if p.kind == "main_home"),
                                           "other_re": sum(p.value for p in profile.real_estate if p.kind != "main_home")}.items() if v > 0])
                 if profile.real_estate else
                 (UI["chart_classes"][lang], [(CLASS_LABELS[k][lang], money(by_class_[k], lang), by_class_[k])
                                              for k in CLASS_ORDER if by_class_.get(k)]),
        "top": [(r["name"], money(r["value"], lang), r["weight"]) for r in prow_[:6]],
        "top_note": live_txt,
        "topics": [((f.priority, UI[f.priority.upper()][lang]), f.title, short(f.reason, 115)) for f in flags[:3]],
        "news": [(date_txt(n["date"], lang), n["title"][lang], short(" ".join(n["why"]), 130)) for n in news_items[:3]],
        "track": deck_track(),
        "sources_lines": [UI["deck_src1"][lang], UI["deck_src2"][lang], UI["deck_src3"][lang], UI["news_rule"][lang],
                          UI["past_perf"][lang]],
    }


with exp_col.popover(UI["deck_btn"][lang], icon=":material/slideshow:", width="stretch"):
    st.caption(UI["deck_help"][lang])
    if st.button(UI["deck_make"][lang], key=f"deck_make_{cid}", type="primary", width="stretch"):
        deck = make_deck()
        st.session_state[f"deck_{cid}"] = (build_pptx(deck), build_pdf(deck))
    if f"deck_{cid}" in st.session_state:
        pptx_bytes, pdf_bytes = st.session_state[f"deck_{cid}"]
        fname = plain(title).replace(" ", "_")
        st.download_button("PowerPoint", pptx_bytes, f"{fname}.pptx", icon=":material/download:", width="stretch",
                           mime="application/vnd.openxmlformats-officedocument.presentationml.presentation")
        st.download_button("PDF", pdf_bytes, f"{fname}.pdf", icon=":material/download:", width="stretch",
                           mime="application/pdf")
# After a save, stay on the tab where the advisor was (labels with counts can change after a save).
_tab_labels = [UI["t_overview"][lang], f"{UI['t_flags'][lang]} ({len(flags)})", UI["t_bilan"][lang], UI["t_tax"][lang],
               UI["t_portfolio"][lang], UI["t_know"][lang], f"{UI['t_news'][lang]} ({len(news_items)})",
               UI["t_sim"][lang], UI["t_estate"][lang], UI["t_brief2"][lang], UI["t_file"][lang]]
_goto = st.session_state.get(f"tab_{cid}")
_tab_default = {"overview": _tab_labels[0], "flags": _tab_labels[1], "map": _tab_labels[5], "estate": _tab_labels[8],
                "brief": _tab_labels[9], "bilan": _tab_labels[2], "profile": _tab_labels[5], "kyc": _tab_labels[5], "track": _tab_labels[4],
                "follow": _tab_labels[9]}.get(_goto) or (_tab_labels[3] if str(_goto).startswith("tax") else None)
_nk = st.session_state.get("nav_n", 0)
tabs = st.tabs(_tab_labels, default=_tab_default, key=f"main_{cid}_{_nk}")
T_OVERVIEW, T_FLAGS, T_BILAN, T_TAX, T_PORTFOLIO, T_KNOW, T_NEWS, T_SIM, T_ESTATE, T_BRIEF, T_FILE = tabs
with T_PORTFOLIO:
    PF_NOW, PF_HIST = st.tabs(UI["pf_tabs"][lang], default=UI["pf_tabs"][lang][1] if _goto == "track" else None,
                               key=f"pf_{cid}_{_nk}")
with T_TAX:
    _txt = UI["tx_t"][lang]
    _txd = {"tax_rent": _txt[1], "tax_work": _txt[2], "tax_family": _txt[3], "tax_credits": _txt[4]}.get(_goto)
    TX_STEP, TX_RENT, TX_WORK, TX_FAM, TX_CRED, TX_PAS = st.tabs(_txt, default=_txd, key=f"tx_{cid}_{_nk}")
with T_KNOW:
    T_MAP, T_KYC, T_PRO = st.tabs([UI["t_map"][lang], f'{UI["t_kyc"][lang]} ({pct(kyc_r["score"], lang)})', UI["t_profile"][lang]],
                                  default={"profile": UI["t_profile"][lang],
                                           "kyc": f'{UI["t_kyc"][lang]} ({pct(kyc_r["score"], lang)})'}.get(_goto),
                                  key=f"know_{cid}_{_nk}")
if st.session_state.pop(f"saved_{cid}", False):
    st.toast(UI["saved"][lang], icon=":material/check:")
with T_BRIEF:
    T_NOTE, T_FOLLOW = st.tabs([UI["t_brief"][lang], UI["fu_t"][lang]],
                               default=UI["fu_t"][lang] if _goto == "follow" else None, key=f"brief_{cid}_{_nk}")
with T_FILE:
    T_DATA, T_CHECKS, T_UPDATE = st.tabs([UI["t_docs"][lang], f"{UI['t_checks'][lang]} ({n_ok}/{len(checks)})",
                                          UI["t_update"][lang]])

# ---- 1. OVERVIEW ----------------------------------------------------------
with T_OVERVIEW:
    cash_share = cash / total
    stock_share = top_stock[1] / total if top_stock else 0
    kpi_cards([
        (UI["k_net"][lang], money(nw["net"], lang), UI["k_net_sub"][lang], False),
        (UI["k_fin"][lang], money(statement.grand_total, lang), UI["kpi_assets_sub"][lang], False),
        (f"{UI['k_income'][lang]} {avis.annee_revenus}", money(avis.revenu_imposable, lang), UI["kpi_income_sub"][lang], False),
        (UI["k_tmi"][lang], pct(tmi, lang) if tmi is not None else "-", UI["kpi_tmi_sub"][lang], False),
        (UI["k_per"][lang], money(per_room, lang), UI["kpi_per_sub"][lang], False),
        (UI["k_cash"][lang], pct(cash_share, lang), UI["kpi_cash_sub"][lang], cash_share > N("cash_limit")),
        (UI["k_stock"][lang], pct(stock_share, lang) if top_stock else "-",
         top_stock[0] if top_stock else UI["no_stock"][lang], stock_share > N("single_stock_limit")),
        (UI["k_income_year"][lang], money(income["total"], lang), UI["k_income_year_sub"][lang], False),
    ], cols=4)
    st.caption(live_txt)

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

# ---- NEWS -------------------------------------------------------------------
with T_NEWS:
    st.caption(UI["news_intro"][lang].format(d=date_txt(NEWS_CHECKED, lang)))
    groups = ["all"] + [g for g in NEWS_GROUPS if any(n["group"] == g for n in news_items)]
    g = st.segmented_control(UI["t_news"][lang], groups, default="all", key=f"ngrp_{cid}_{lang}", label_visibility="collapsed",
                             format_func=lambda k: UI["news_all"][lang] if k == "all" else NEWS_GROUPS[k][lang]) or "all"
    shown = [n for n in news_items if g == "all" or n["group"] == g]
    if not shown:
        st.info(UI["news_none"][lang])
    render_news(shown, lang)

    # Live part, refreshed every hour: news on the client's shares (trusted publishers only) and official feeds.
    st.markdown(f'<div class="section">{UI["news_live"][lang]}</div>', unsafe_allow_html=True)
    st.caption(UI["news_live_help"][lang])
    rows = ""
    for a in statement.accounts:
        for p in a.positions:
            sym = mkt.YAHOO.get(p.isin)
            if p.asset_class == "equity" and sym:
                for n in cached_company_news(sym):
                    rows += (f'<div class="hnews"><div class="d">{date_txt(n["date"], lang) if n["date"][:4].isdigit() else n["date"]}</div>'
                             f'<div><div class="t"><a href="{n["link"]}" target="_blank">{n["title"]}</a></div>'
                             f'<div class="d">{n["source"]}</div></div><div class="who"><span>{p.name.rstrip(".")}</span></div></div>')
    for n in cached_official_news():
        rows += (f'<div class="hnews"><div class="d">{date_txt(n["date"], lang) if n["date"][:4].isdigit() else n["date"]}</div>'
                 f'<div><div class="t"><a href="{n["link"]}" target="_blank">{n["title"]}</a></div>'
                 f'<div class="d">{n["source"]}</div></div><div class="who"><span>{UI["news_official"][lang]}</span></div></div>')
    if rows:
        st.markdown(rows, unsafe_allow_html=True)
    else:
        st.caption(UI["news_live_none"][lang])
    st.caption(UI["news_rule"][lang])

# ---- 3. BRIEF ---------------------------------------------------------------
with T_NOTE:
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
        for a in statement_doc.accounts:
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
with PF_NOW:
    st.caption(UI["pf_caption"][lang])
    prow = positions_table(statement)
    if not prow:
        st.info(UI["no_positions"][lang])
    else:
        def num_txt(x, dec=0, sign=False):
            if x is None:
                return "–"
            txt = f"{x:+,.{dec}f}" if sign else f"{x:,.{dec}f}"
            return txt.replace(",", " ").replace(".", ",") if lang != "en" else txt
        df = pd.DataFrame([{
            UI["col_position"][lang]: r["name"],
            UI["col_sector"][lang]: SECTORS[r["sector"]][lang], UI["col_market"][lang]: MARKETS[r["market"]][lang],
            UI["col_exchange"][lang]: r["exchange"], UI["col_qty"][lang]: num_txt(r["quantity"]),
            UI["col_price"][lang]: num_txt(r["price"], 2),
            UI["col_value"][lang]: num_txt(r["value"]), UI["col_weight"][lang]: r["weight"] * 100,
            UI["col_gain_pct"][lang]: "–" if r["gain_pct"] is None else num_txt(r["gain_pct"] * 100, 0, True) + " %",
        } for r in sorted(prow, key=lambda r: -r["value"])])
        right = st.column_config.TextColumn(alignment="right")
        st.dataframe(df, hide_index=True, width="stretch", column_config={
            UI["col_qty"][lang]: right, UI["col_price"][lang]: right, UI["col_gain_pct"][lang]: right,
            UI["col_value"][lang]: right,
            UI["col_weight"][lang]: st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)})
        st.caption(live_txt)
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

    # Yearly income: dividends (live data), livrets and fonds euros (sourced rates)
    st.markdown(f'<div class="section">{UI["inc_title"][lang]}</div>', unsafe_allow_html=True)
    i1, _, i2 = st.columns([10, 1, 10])
    with i1:
        st.markdown('<table class="legend">' + "".join(
            f'<tr><td>{lbl}</td><td class="num">{money(v, lang)}</td></tr>' for lbl, v in [
                (UI["inc_div"][lang], income["dividends"]),
                (UI["inc_liv"][lang].format(r=rate_txt(N("livret_a_rate"), lang)), income["livrets"]),
                (UI["inc_fe"][lang].format(r=rate_txt(N("fonds_euros_avg"), lang)), income["fonds_euros"])])
            + f'<tr><td><b>{UI["inc_total"][lang]}</b></td><td class="num"><b>{money(income["total"], lang)}</b></td></tr></table>',
            unsafe_allow_html=True)
        notes = [UI["inc_note"][lang]]
        if income["unknown"]:
            notes.insert(0, UI["inc_unknown"][lang].format(n=", ".join(income["unknown"])))
        st.caption(" ".join(notes))
    with i2:
        drows, split_txt = [], []
        for a in statement.accounts:
            for p in a.positions:
                if p.asset_class == "equity":
                    dps = (live or {}).get("div", {}).get(p.isin)
                    for d, r in (live or {}).get("splits", {}).get(p.isin) or []:
                        split_txt.append(f"{p.name} {r:g}:1 ({date_txt(d, lang)})")
                    drows.append({UI["col_position"][lang]: p.name,
                                  UI["col_div"][lang]: "–" if dps is None else f"{dps:.2f}".replace(".", "," if lang != "en" else "."),
                                  UI["col_income"][lang]: money(dps * p.quantity, lang) if dps is not None and p.quantity else "–"})
        if drows:
            st.dataframe(pd.DataFrame(drows), hide_index=True, width="stretch", column_config={
                UI["col_div"][lang]: st.column_config.TextColumn(alignment="right"),
                UI["col_income"][lang]: st.column_config.TextColumn(alignment="right")})
            st.caption(f'{UI["col_splits"][lang]} : {", ".join(split_txt) if split_txt else UI["no_splits"][lang]}. '
                       + UI["splits_note"][lang])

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

    # 3. Portfolio: buy any share or fund, sell part of the biggest share, see what changes
    with st.container(border=True):
        st.markdown(f"#### {UI['sim_pf_t'][lang]}")
        st.caption(UI["buy_help"][lang])
        bkey = f"basket_{cid}"
        basket = st.session_state.setdefault(bkey, [])
        q = st.text_input(UI["buy_search"][lang], key=f"{cid}_q", placeholder=UI["buy_search_ph"][lang])
        results = cached_search(q) if q else []
        if q and not results:
            st.caption(UI["buy_no_result"][lang])
        if results:
            pick = st.selectbox(UI["buy_pick"][lang], range(len(results)), key=f"{cid}_pick",
                                format_func=lambda i: f'{results[i]["name"]} · {results[i]["symbol"]} · {results[i]["exchange"]}')
            r = results[pick]
            hist = cached_history(r["symbol"])
            qt, _ = cached_quote(r["symbol"])
            rate = cached_rate(qt["currency"]) if qt else None
            if not (qt and rate):
                st.warning(UI["buy_no_price"][lang])
            else:
                price_eur = qt["price"] * rate
                h1, h2 = st.columns([3, 2], gap="large")
                with h1:
                    if hist:
                        dfh = pd.DataFrame(hist, columns=["date", "close"])
                        dfh["date"] = pd.to_datetime(dfh["date"])
                        line = alt.Chart(dfh).mark_line(color="#3d4fb8", strokeWidth=2).encode(
                            x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %y", grid=False)),
                            y=alt.Y("close:Q", title=qt["currency"], scale=alt.Scale(zero=False)),
                            tooltip=[alt.Tooltip("date:T", title="Date", format="%d/%m/%Y"),
                                     alt.Tooltip("close:Q", title=qt["currency"], format=",.2f")])
                        st.altair_chart(line.properties(height=220).configure(background="transparent")
                                        .configure_view(stroke=None), width="stretch")
                        change = hist[-1][1] / hist[0][1] - 1 if hist[0][1] else 0
                        st.caption(UI["buy_chart_cap"][lang].format(c=f"{change * 100:+.0f} %"))
                with h2:
                    sector = mkt.YAHOO_SECTORS.get(r["sector"], "unknown") if r["type"] == "EQUITY" else "diversified"
                    kpi_cards([(UI["col_price"][lang], f"{price_eur:,.2f} €".replace(",", " ").replace(".", ",")
                                if lang != "en" else f"€{price_eur:,.2f}", r["exchange"], False)])
                    amount = st.number_input(UI["buy_amount"][lang], 0, 10_000_000, 10_000, 1000, key=f"{cid}_amt")
                    st.caption(UI["buy_shares"][lang].format(n=num_fr(amount / price_eur, lang)))
                    acct = st.selectbox(UI["sim_target"][lang], ["compte_titres", "pea", "assurance_vie"],
                                        format_func=lambda k: ACCOUNT_LABELS[k][lang], key=f"{cid}_acct")
                    if st.button(UI["buy_add"][lang], icon=":material/add_shopping_cart:", type="primary", width="stretch"):
                        basket.append({"symbol": r["symbol"], "name": r["name"], "amount": float(amount),
                                       "price_eur": price_eur, "account": acct,
                                       "asset_class": "equity" if r["type"] == "EQUITY" else "fund",
                                       "sector": sector, "market": mkt.market_of(r["symbol"]), "exchange": r["exchange"]})
                        st.rerun()
        # Not found by the search (for example a share listed only in Lagos): type it by hand
        with st.expander(UI["man_t"][lang], expanded=bool(q and not results), icon=":material/edit:"):
            st.caption(UI["man_help"][lang])
            if q:
                qq = q.replace(" ", "+")
                st.markdown(f'{UI["man_follow"][lang]} [Google Finance](https://www.google.com/finance/?q={qq}) · '
                            f'[Investing.com](https://www.investing.com/search/?q={qq})')
            a1, a2, a3 = st.columns(3)
            m_name = a1.text_input(UI["man_name"][lang], key=f"{cid}_mname", placeholder="Dangote Cement")
            m_cur = a2.selectbox(UI["man_cur"][lang], ["EUR", "USD", "GBP", "CHF", "JPY", "CAD", "NGN", "ZAR", "OTHER"],
                                 key=f"{cid}_mcur", format_func=lambda k: UI["man_other"][lang] if k == "OTHER" else k)
            m_price = a3.number_input(UI["man_price"][lang], 0.0, 1e9, 0.0, 1.0, format="%.2f", key=f"{cid}_mprice")
            m_rate = 1.0 if m_cur == "EUR" else (cached_rate(m_cur) if m_cur != "OTHER" else None)
            b1, b2, b3 = st.columns(3)
            if m_rate is None:
                m_rate = b1.number_input(UI["man_rate"][lang].format(c=m_cur if m_cur != "OTHER" else "1"),
                                         0.0, 1e6, 0.0, 0.0001, format="%.6f", key=f"{cid}_mrate")
            else:
                b1.text_input(UI["man_rate"][lang].format(c=m_cur), f"{m_rate:.6f}".rstrip("0").rstrip("."),
                              disabled=True, key=f"{cid}_mrate_show_{m_cur}")
            m_sector = b2.selectbox(UI["col_sector"][lang], [k for k in SECTORS if k not in ("guaranteed", "bonds")],
                                    format_func=lambda k: SECTORS[k][lang], key=f"{cid}_msec",
                                    index=list(SECTORS).index("unknown") - 2)
            m_market = b3.selectbox(UI["col_market"][lang], list(MARKETS), format_func=lambda k: MARKETS[k][lang],
                                    key=f"{cid}_mmkt", index=list(MARKETS).index("OTHER"))
            c1, c2, c3 = st.columns(3)
            m_exch = c1.text_input(UI["col_exchange"][lang], key=f"{cid}_mexch", placeholder="Nigerian Exchange")
            m_amount = c2.number_input(UI["buy_amount"][lang], 0, 10_000_000, 10_000, 1000, key=f"{cid}_mamt")
            m_acct = c3.selectbox(UI["sim_target"][lang], ["compte_titres", "pea", "assurance_vie"],
                                  format_func=lambda k: ACCOUNT_LABELS[k][lang], key=f"{cid}_macct")
            m_eur = m_price * (m_rate or 0)
            if m_eur > 0:
                st.caption(UI["man_eur"][lang].format(p=money(m_eur, lang) if m_eur >= 100 else f"{m_eur:.4f} €",
                                                      n=num_fr(m_amount / m_eur, lang)))
            if st.button(UI["buy_add"][lang], icon=":material/add_shopping_cart:", key=f"{cid}_madd",
                         disabled=not (m_name and m_eur > 0)):
                basket.append({"symbol": None, "name": m_name + " *", "amount": float(m_amount), "price_eur": m_eur,
                               "account": m_acct, "asset_class": "equity", "sector": m_sector, "market": m_market,
                               "exchange": m_exch or "–"})
                st.rerun()
        sell = 0.0
        if top_stock:
            sell = st.slider(UI["sim_sell"][lang].format(name=top_stock[0]), 0, 100, 0, 5, format="%d%%",
                             key=f"{cid}_sell") / 100
        if basket:
            st.markdown(f"**{UI['buy_basket'][lang]}**")
            st.dataframe(pd.DataFrame([{UI["col_position"][lang]: b["name"], UI["col_exchange"][lang]: b["exchange"],
                                        UI["col_account"][lang]: ACCOUNT_LABELS[b["account"]][lang],
                                        UI["col_value"][lang]: money(b["amount"], lang),
                                        UI["col_qty"][lang]: num_fr(b["amount"] / b["price_eur"], lang)}
                                       for b in basket]), hide_index=True, width="stretch")
            if any(not b.get("symbol") for b in basket):
                st.caption(UI["man_star"][lang])
            if st.button(UI["buy_clear"][lang], icon=":material/delete:"):
                st.session_state[bkey] = []
                st.rerun()
            # One-year path of each line, base 100, to compare them on one chart
            perf = []
            for b in basket:
                h = cached_history(b["symbol"]) if b.get("symbol") else None
                if h:
                    perf += [{"date": d, "value": v / h[0][1] * 100, "name": b["name"]} for d, v in h]
            if perf:
                dfp = pd.DataFrame(perf)
                dfp["date"] = pd.to_datetime(dfp["date"])
                names = list(dict.fromkeys(b["name"] for b in basket))[:len(PALETTE)]
                ch = alt.Chart(dfp[dfp["name"].isin(names)]).mark_line(strokeWidth=2).encode(
                    x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %y", grid=False)),
                    y=alt.Y("value:Q", title=UI["buy_base100"][lang], scale=alt.Scale(zero=False)),
                    color=alt.Color("name:N", scale=alt.Scale(domain=names, range=PALETTE[:len(names)]),
                                    legend=alt.Legend(orient="bottom", title=None)),
                    tooltip=["name:N", alt.Tooltip("date:T", format="%d/%m/%Y"), alt.Tooltip("value:Q", format=".0f")])
                st.markdown(f"**{UI['buy_perf'][lang]}**")
                st.altair_chart(ch.properties(height=240).configure(background="transparent").configure_view(stroke=None),
                                width="stretch")
                st.caption(UI["past_perf"][lang])
        new_client, info = sim.buy_basket(client, basket, sell)
        if info["missing"] > 0:
            st.warning(UI["buy_missing"][lang].format(m=money(info["missing"], lang)))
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
        st.caption(UI["news_rule"][lang])

    # 4. Life and family: marry or PACS, one more child, and the questions a private banker asks
    couple = avis.situation_famille == "marie_pacse"
    rev = avis.revenu_imposable or 0
    with st.container(border=True):
        st.markdown(f"#### {UI['fam_t'][lang]}")
        st.caption(UI["fam_help"][lang])
        st.markdown(f"**{UI['fam_union_t'][lang]}**")
        if couple:
            st.caption(UI["fam_already"][lang])
        else:
            u1, u2 = st.columns([1, 3], gap="large")
            partner = u1.number_input(UI["fam_partner"][lang], 0, 5_000_000, 20_000, 1000, key=f"{cid}_partner",
                                      help=UI["fam_partner_help"][lang])
            r = sim.marriage_pacs(rev, partner, children)
            with u2:
                kpi_cards([(UI["fam_sep"][lang], money(r["separate"], lang), UI["fam_per_year"][lang], False),
                           (UI["fam_tog"][lang], money(r["together"], lang), UI["fam_per_year"][lang], False),
                           (UI["fam_diff"][lang], money(abs(r["saving"]), lang),
                            UI["fam_less" if r["saving"] >= 0 else "fam_more"][lang], False)])
            st.caption(UI["fam_same_rule"][lang])
        yes, no = UI["yes"][lang], UI["no"][lang]
        st.dataframe(pd.DataFrame([
            {"": UI["fam_row_tax"][lang], UI["fam_mar"][lang]: UI["fam_joint"][lang],
             "PACS": UI["fam_joint"][lang], UI["fam_free"][lang]: UI["fam_sep_short"][lang]},
            {"": UI["fam_row_inh"][lang], UI["fam_mar"][lang]: UI["fam_none"][lang],
             "PACS": UI["fam_none"][lang], UI["fam_free"][lang]: UI["fam_heavy"][lang]},
            {"": UI["fam_row_heir"][lang], UI["fam_mar"][lang]: yes, "PACS": UI["fam_will"][lang],
             UI["fam_free"][lang]: UI["fam_will"][lang]},
            {"": UI["fam_row_pension"][lang], UI["fam_mar"][lang]: yes, "PACS": no, UI["fam_free"][lang]: no},
            {"": UI["fam_row_gift"][lang].format(a=money(N("donation_spouse_allowance"), lang)),
             UI["fam_mar"][lang]: yes, "PACS": yes, UI["fam_free"][lang]: no},
        ]), hide_index=True, width="stretch")
        st.caption(UI["fam_table_src"][lang])

        st.markdown(f"**{UI['fam_child_t'][lang]}**")
        r = sim.new_child(rev, couple, children)
        # Start from the real tax on the notice, like the PER: the brackets only give the difference
        real = avis.impot_net if avis.impot_net is not None else r["before"]
        kpi_cards([(UI["fam_parts"][lang], f'{num_fr(r["parts_before"], lang)} → {num_fr(r["parts_after"], lang)}',
                    UI["fam_parts_sub"][lang], False),
                   (UI["sim_tax_before"][lang], money(real, lang), UI["fam_notice"][lang], False),
                   (UI["sim_tax_after"][lang], money(max(real - r["saving"], 0), lang), UI["fam_estimate"][lang], False),
                   (UI["sim_saving"][lang], money(r["saving"], lang), UI["fam_per_year"][lang], False)])
        st.caption(UI["fam_child_note"][lang].format(cap=money(N("qf_half_part_cap"), lang)))
        if avis.revenus_source_etrangere:
            st.warning(UI["sim_foreign"][lang], icon=":material/info:")

        st.markdown(f"**{UI['fam_q_t'][lang]}**")
        qs = list(UI["fam_q_always"][lang])
        if children:
            qs.append(UI["fam_q_kids"][lang])
        if not couple:
            qs.append(UI["fam_q_single"][lang])
        if any(p.age >= 60 for p in people):
            qs.append(UI["fam_q_70"][lang])
        st.markdown("\n".join(f"- {x}" for x in qs))

    # 5. Giving: charities, and children
    with st.container(border=True):
        st.markdown(f"#### {UI['give_t'][lang]}")
        st.markdown(f"**{UI['give_charity_t'][lang]}**")
        g1, g2 = st.columns(2)
        a66 = g1.number_input(UI["give_66"][lang], 0, 10_000_000, 1_000, 100, key=f"{cid}_g66",
                              help=UI["give_66_help"][lang])
        a75 = g2.number_input(UI["give_75"][lang], 0, 10_000_000, 0, 100, key=f"{cid}_g75",
                              help=UI["give_75_help"][lang])
        tax_now = avis.impot_net if avis.impot_net is not None else sim.income_tax(rev, avis.nombre_parts)
        g = sim.charity_gifts(a66, a75, rev, tax_now)
        kpi_cards([(UI["give_given"][lang], money(g["given"], lang), UI["fam_per_year"][lang], False),
                   (UI["give_red"][lang], money(g["used"], lang), UI["give_red_sub"][lang], False),
                   (UI["give_cost"][lang], money(g["real_cost"], lang), UI["give_cost_sub"][lang], False),
                   (UI["give_carry"][lang], money(g["carry"], lang), UI["give_carry_sub"][lang], g["carry"] > 0)])
        if g["reduction"] > g["used"]:
            st.caption(UI["give_lost"][lang].format(t=money(tax_now, lang)))
        st.caption(UI["give_note"][lang].format(c=money(N("gift_help_ceiling"), lang), l=money(g["limit"], lang)))

        st.markdown(f"**{UI['give_kids_t'][lang]}**")
        if not children:
            st.caption(UI["give_no_kids"][lang])
        else:
            givers = min(len(people), 2)
            k1, k2 = st.columns([1, 1], gap="large")
            per_child = k1.number_input(UI["give_per_child"][lang], 0, 50_000_000, 100_000 * givers, 10_000,
                                        key=f"{cid}_gkid")
            extra_cash = k2.checkbox(UI["give_790g"][lang].format(a=money(N("donation_cash_extra"), lang)),
                                     key=f"{cid}_g790g", help=UI["give_790g_help"][lang])
            from datetime import date
            days_left = (date.fromisoformat(N("donation_home_end")) - date.today()).days
            extra_home = False
            if days_left >= 0:
                extra_home = k2.checkbox(UI["give_home"][lang].format(a=money(N("donation_home_extra"), lang)),
                                         key=f"{cid}_ghome", help=UI["give_home_help"][lang])
            d = sim.gift_to_children(per_child, children, givers, extra_cash, extra_home)
            kpi_cards([(UI["give_total"][lang], money(d["total"], lang),
                        UI["give_total_sub"][lang].format(n=children, g=givers), False),
                       (UI["give_free"][lang], money(d["free"], lang), UI["give_free_sub"][lang], False),
                       (UI["give_duties"][lang], money(d["tax"], lang),
                        UI["give_rate"][lang].format(r=pct(d["rate"], lang)), False)])
            if days_left >= 0:
                st.info(UI["give_home_window"][lang].format(d=days_left, a=money(N("donation_home_extra"), lang)),
                        icon=":material/schedule:")
            st.caption(UI["give_kids_note"][lang].format(a=money(N("donation_child_allowance"), lang)))
        st.caption(UI["news_rule"][lang])

# ---- BALANCE SHEET: everything the client owns and owes ------------------------
with T_BILAN:
    st.caption(UI["bil_intro"][lang])
    kpi_cards([(UI["bil_gross"][lang], money(nw["gross"], lang), UI["bil_gross_sub"][lang], False),
               (UI["bil_debts"][lang], money(nw["debts"], lang), UI["bil_debts_sub"][lang], False),
               (UI["k_net"][lang], money(nw["net"], lang), UI["k_net_sub"][lang], False),
               (UI["bil_re"][lang], pct(nw["re_share"], lang), UI["bil_re_sub"][lang], False)], cols=4)
    cats = UI["bil_cat"][lang]
    split = {"cash": cash, "invest": statement.grand_total - cash,
             "main_home": sum(p.value for p in profile.real_estate if p.kind == "main_home"),
             "other_re": sum(p.value for p in profile.real_estate if p.kind != "main_home"),
             "business": nw["business"]}
    re_kinds, d_kinds = UI["re_kinds"][lang], UI["debt_kinds"][lang]
    b1, _, b2 = st.columns([9, 1, 14])
    with b1:
        donut(split, list(cats), {k: {lang: v} for k, v in cats.items()}, nw["gross"], UI["bil_chart"][lang], lang,
              center=UI["bil_gross"][lang])
    with b2:
        st.markdown(f'<div class="ctitle2">{UI["bil_props"][lang]}</div>', unsafe_allow_html=True)
        if profile.real_estate:
            st.dataframe(pd.DataFrame([{UI["c_name"][lang]: p.name, UI["c_kind"][lang]: re_kinds[p.kind],
                                        UI["c_owner"][lang]: p.owner.split()[0], UI["c_value"][lang]: money(p.value, lang)}
                                       for p in profile.real_estate]), hide_index=True, width="stretch",
                         column_config={UI["c_value"][lang]: st.column_config.TextColumn(alignment="right")})
        else:
            st.caption(UI["bil_none_re"][lang])
        st.markdown(f'<div class="ctitle2">{UI["bil_loans"][lang]}</div>', unsafe_allow_html=True)
        if profile.debts:
            st.dataframe(pd.DataFrame([{UI["c_name"][lang]: d.name, UI["c_remaining"][lang]: money(d.remaining, lang),
                                        UI["c_monthly"][lang]: money(d.monthly, lang),
                                        UI["c_end"][lang]: str(d.end_year or "–")} for d in profile.debts]),
                         hide_index=True, width="stretch",
                         column_config={k: st.column_config.TextColumn(alignment="right")
                                        for k in (UI["c_remaining"][lang], UI["c_monthly"][lang], UI["c_end"][lang])})
        else:
            st.caption(UI["bil_none_debt"][lang])
        if profile.businesses:
            st.markdown(f'<div class="ctitle2">{UI["biz_t"][lang]}</div>', unsafe_allow_html=True)
            bc = UI["biz_cols"][lang]
            st.dataframe(pd.DataFrame([{bc[0]: f"{b.name} ({b.legal_form})", bc[2]: pct(b.share, lang), bc[4]: b.owner.split()[0],
                                        bc[3]: money(b.value, lang)} for b in profile.businesses]),
                         hide_index=True, width="stretch",
                         column_config={k: st.column_config.TextColumn(alignment="right") for k in (bc[2], bc[3])})
            st.caption(UI["biz_help"][lang])
    with st.expander(UI["bil_edit"][lang], icon=":material/edit:"):
        st.caption(UI["bil_edit_help"][lang])
        with st.form(f"{cid}_bil_form", border=False):
            inv_re = {v: k for k, v in re_kinds.items()}
            re_df = pd.DataFrame([{"name": p.name, "kind": re_kinds[p.kind], "value": p.value, "owner": p.owner,
                                   "via_sci": p.via_sci, "rent_year": p.rent_year} for p in profile.real_estate]
                                 or [], columns=["name", "kind", "value", "owner", "via_sci", "rent_year"])
            re_new = st.data_editor(re_df, num_rows="dynamic", width="stretch", key=f"{cid}_re_ed", column_config={
                "name": st.column_config.TextColumn(UI["c_name"][lang], required=True),
                "kind": st.column_config.SelectboxColumn(UI["c_kind"][lang], options=list(re_kinds.values()), required=True),
                "value": st.column_config.NumberColumn(UI["c_value"][lang], min_value=0, step=1000, required=True),
                "owner": st.column_config.TextColumn(UI["c_owner"][lang], default="Joint"),
                "via_sci": st.column_config.CheckboxColumn(UI["c_sci"][lang], default=False),
                "rent_year": st.column_config.NumberColumn(UI["c_rent"][lang], min_value=0, step=100)})
            inv_d = {v: k for k, v in d_kinds.items()}
            d_df = pd.DataFrame([{"name": d.name, "kind": d_kinds[d.kind], "remaining": d.remaining, "monthly": d.monthly,
                                  "end_year": d.end_year, "rate": (d.rate or 0) * 100, "property": d.property, "owner": d.owner}
                                 for d in profile.debts] or [],
                                columns=["name", "kind", "remaining", "monthly", "end_year", "rate", "property", "owner"])
            d_new = st.data_editor(d_df, num_rows="dynamic", width="stretch", key=f"{cid}_d_ed", column_config={
                "name": st.column_config.TextColumn(UI["c_name"][lang], required=True),
                "kind": st.column_config.SelectboxColumn(UI["c_kind"][lang], options=list(d_kinds.values()), required=True),
                "remaining": st.column_config.NumberColumn(UI["c_remaining"][lang], min_value=0, step=1000, required=True),
                "monthly": st.column_config.NumberColumn(UI["c_monthly"][lang], min_value=0, step=10),
                "end_year": st.column_config.NumberColumn(UI["c_end"][lang], min_value=2000, max_value=2100, format="%d"),
                "rate": st.column_config.NumberColumn(UI["c_rate"][lang], min_value=0.0, max_value=20.0, format="%.2f"),
                "property": st.column_config.SelectboxColumn(UI["c_for"][lang], options=[p.name for p in profile.real_estate]),
                "owner": st.column_config.TextColumn(UI["c_owner"][lang], default="Joint")})
            bc = UI["biz_cols"][lang]
            st.markdown(f"**{UI['biz_t'][lang]}**")
            b_df = pd.DataFrame([{"name": b.name, "form": b.legal_form, "share": b.share * 100, "value": b.value,
                                  "owner": b.owner, "runs": b.runs_it, "dutreil": b.dutreil} for b in profile.businesses] or [],
                                columns=["name", "form", "share", "value", "owner", "runs", "dutreil"])
            b_new = st.data_editor(b_df, num_rows="dynamic", width="stretch", key=f"{cid}_b_ed", column_config={
                "name": st.column_config.TextColumn(bc[0], required=True),
                "form": st.column_config.SelectboxColumn(bc[1], options=["SAS", "SASU", "SARL", "EURL", "SA", "SCI", "SELARL", "EI"],
                                                          default="SAS"),
                "share": st.column_config.NumberColumn(bc[2], min_value=0.0, max_value=100.0, format="%.0f", default=100.0),
                "value": st.column_config.NumberColumn(bc[3], min_value=0, step=1000, required=True),
                "owner": st.column_config.TextColumn(bc[4], default="Joint"),
                "runs": st.column_config.CheckboxColumn(bc[5], default=True),
                "dutreil": st.column_config.CheckboxColumn(bc[6], default=False)})
            if st.form_submit_button(UI["save"][lang], type="primary"):
                def clean(v, default=None):
                    return default if v is None or (isinstance(v, float) and pd.isna(v)) else v
                props = [{"name": r["name"], "kind": inv_re.get(r["kind"], "other"), "value": float(clean(r["value"], 0)),
                          "owner": clean(r["owner"], "Joint") or "Joint", "via_sci": bool(clean(r["via_sci"], False)),
                          "rent_year": clean(r["rent_year"])} for r in re_new.to_dict("records") if clean(r["name"])]
                loans = [{"name": r["name"], "kind": inv_d.get(r["kind"], "other"), "remaining": float(clean(r["remaining"], 0)),
                          "monthly": float(clean(r["monthly"], 0)),
                          "end_year": int(r["end_year"]) if clean(r["end_year"]) else None,
                          "rate": float(clean(r["rate"], 0)) / 100 or None, "property": clean(r["property"]),
                          "owner": clean(r["owner"], "Joint") or "Joint"} for r in d_new.to_dict("records") if clean(r["name"])]
                bizs = [{"name": r["name"], "legal_form": clean(r["form"], "SAS"), "share": float(clean(r["share"], 100)) / 100,
                         "value": float(clean(r["value"], 0)), "owner": clean(r["owner"], "Joint") or "Joint",
                         "runs_it": bool(clean(r["runs"], True)), "dutreil": bool(clean(r["dutreil"], False))}
                        for r in b_new.to_dict("records") if clean(r["name"])]
                save_many({"real_estate": props, "debts": loans, "businesses": bizs}, "bilan")

    # IFI
    st.markdown(f'<div class="section">{UI["ifi_t"][lang]}</div>', unsafe_allow_html=True)
    kpi_cards([(UI["ifi_net"][lang], money(ifi_r["net"], lang), UI["ifi_net_sub"][lang], False),
               (UI["ifi_limit"][lang], money(N("ifi_threshold"), lang), UI["ifi_limit_sub"][lang], False),
               (UI["ifi_tax"][lang], money(ifi_r["tax"], lang),
                UI["ifi_tax_sub_due" if ifi_r["due"] else "ifi_tax_sub_no"][lang], ifi_r["due"])], cols=3)
    st.caption(UI["ifi_note"][lang])

    # Budget
    st.markdown(f'<div class="section">{UI["bud_t"][lang]}</div>', unsafe_allow_html=True)
    with st.form(f"{cid}_bud_form", border=False):
        f1, f2, f3 = st.columns([2, 2, 1], vertical_alignment="bottom")
        inc = f1.number_input(UI["bud_income"][lang], 0, 1_000_000, int(profile.budget.income_month) if profile.budget else 0,
                              100, help=UI["bud_income_help"][lang])
        spd = f2.number_input(UI["bud_spend"][lang], 0, 1_000_000, int(profile.budget.spending_month) if profile.budget else 0, 100)
        if f3.form_submit_button(UI["save"][lang], width="stretch"):
            save_profile("budget", {"income_month": inc, "spending_month": spd} if inc else None, "bilan")
    if not bud:
        st.caption(UI["bud_none"][lang])
    else:
        kpi_cards([(UI["bud_loans"][lang], money(bud["loans"], lang), UI["per_month"][lang], False),
                   (UI["bud_save"][lang], money(bud["saving"], lang),
                    UI["bud_save_sub"][lang].format(r=pct(max(bud["saving_rate"], 0), lang)), bud["saving"] < 0),
                   (UI["bud_ratio"][lang], pct(bud["ratio"], lang), UI["bud_ratio_sub"][lang], not bud["ratio_ok"]),
                   (UI["bud_cushion"][lang], f'{emerg["months"]:.1f}'.replace(".", "," if lang != "en" else ".") + " " +
                    UI["months_unit"][lang], UI["bud_cushion_sub"][lang].format(t=emerg["goal"]), not emerg["ok"])],
                  cols=4)
        st.caption(UI["bud_note"][lang])

# ---- PERSONAL MAP ------------------------------------------------------------
with T_MAP:
    st.caption(UI["map_intro"][lang])
    _mui = {k: UI[k][lang] for k in UI if k.startswith("map_")}
    _mui.update(union_opts=UI["union_opts"][lang], regime_opts=UI["regime_opts"][lang])
    _g = worldmap.graph(client, lang, _mui, UI["re_kinds"][lang], {k: v[lang] for k, v in ACCOUNT_LABELS.items()},
                        UI["kyc_job_opts"][lang])
    _txt = {"hint": UI["map_hint"][lang], "family": UI["map_family"][lang], "fin": UI["map_fin"][lang],
            "re": UI["map_re"][lang], "biz": UI["map_biz"][lang], "loans": UI["map_loans"][lang], "cols": UI["map_cols"][lang]}
    with st.container(border=True):
        components.html(worldmap.html(_g, _txt), height=worldmap.height(_g) + 175, scrolling=False)
    st.caption(UI["map_legend"][lang])

# ---- KYC FILE: identity, tax residence, origin of the money, exposure, family ----
with T_KYC:
    st.caption(UI["kyc_intro"][lang])
    taxes = (["FATCA"] if kyc_r["us"] else []) + (["CRS"] if kyc_r["abroad"] else [])
    kpi_cards([(UI["kyc_score"][lang], pct(kyc_r["score"], lang),
                UI["kyc_score_sub"][lang].format(d=kyc_r["done"], t=kyc_r["total"]), kyc_r["score"] < 1),
               (UI["kyc_vig"][lang], UI["kyc_vig_enh" if kyc_r["enhanced"] else "kyc_vig_std"][lang],
                UI["kyc_vig_sub_enh" if kyc_r["enhanced"] else "kyc_vig_sub_std"][lang], kyc_r["enhanced"]),
               (UI["kyc_tax"][lang], " · ".join(taxes) if taxes else UI["kyc_tax_none"][lang], UI["kyc_tax_sub"][lang],
                False)], cols=3)
    st.progress(kyc_r["score"])
    st.markdown(f'<div class="section">{UI["kyc_missing_t"][lang]}</div>', unsafe_allow_html=True)
    if not kyc_r["missing"]:
        st.success(UI["kyc_all_ok"][lang], icon=":material/check:")
    else:
        secs, items_ = UI["kyc_sections"][lang], {**UI["kyc_items"][lang], **UI["kyc_items_extra"][lang]}
        colon = " :" if lang == "fr" else ":"
        st.markdown("\n".join(f'- **{secs[s_]}**{colon} {items_[k_]}' + (f" ({w_})" if w_ else "")
                               for s_, k_, w_ in kyc_r["missing"]))
    yn = UI["kyc_yn"][lang]
    fmt = country_fmt(lang)
    # Block 1: one form per person
    for i, pd_ in enumerate(base["profile"]["people"]):
        kd = pd_.get("kyc") or {}
        with st.expander(UI["kyc_b_person"][lang].format(n=pd_["name"]), icon=":material/badge:"):
            with st.form(f"{cid}_kyc_p{i}", border=False):
                c1, c2, c3 = st.columns(3)
                jo = UI["kyc_job_opts"][lang]
                jstat = c1.selectbox(UI["kyc_job_status"][lang], list(jo), list(jo).index(kd.get("job_status")),
                                     format_func=lambda k: jo[k])
                employer = c2.text_input(UI["kyc_employer"][lang], kd.get("employer") or "")
                since = c3.number_input(UI["kyc_since"][lang], 1950, 2030, kd.get("job_since"), step=1, placeholder="")
                c1, c2, c3 = st.columns(3)
                job = c1.text_input(UI["kyc_job"][lang], kd.get("profession") or "")
                id_opts = UI["kyc_id_opts"][lang]
                id_doc = c2.selectbox(UI["kyc_id"][lang], [None] + list(id_opts),
                                      [None, *id_opts].index(kd.get("id_doc")),
                                      format_func=lambda k: yn[None] if k is None else id_opts[k])
                from datetime import date as _dd
                exp = c3.date_input(UI["kyc_expiry"][lang], _dd.fromisoformat(kd["id_expiry"]) if kd.get("id_expiry") else None,
                                    min_value=_dd(2000, 1, 1), max_value=_dd(2045, 12, 31), format="DD/MM/YYYY")
                addr = st.checkbox(UI["kyc_address"][lang], kd.get("address_proof", False))
                c1, c2 = st.columns(2)
                res_ch = COUNTRY_CHOICES + [x for x in kd.get("tax_residence", []) if x not in COUNTRY_CHOICES]
                taxres = c1.multiselect(UI["kyc_taxres"][lang], res_ch, kd.get("tax_residence", []), format_func=fmt)
                tin = c2.text_input(UI["kyc_tin"][lang], kd.get("tin") or "", help=UI["kyc_tin_help"][lang])
                c1, c2 = st.columns(2)
                us = c1.radio(UI["kyc_us"][lang], [None, True, False], [None, True, False].index(kd.get("us_person")),
                              format_func=lambda v: yn[v], horizontal=True)
                pep_opts = UI["kyc_pep_opts"][lang]
                pep = c2.selectbox(UI["kyc_pep"][lang], list(pep_opts), list(pep_opts).index(kd.get("pep")),
                                   format_func=lambda k: pep_opts[k], help=UI["kyc_pep_help"][lang])
                sanc = st.checkbox(UI["kyc_sanctions"][lang], kd.get("sanctions_checked", False))
                if st.form_submit_button(UI["save"][lang], type="primary"):
                    ppl = [dict(x) for x in base["profile"]["people"]]
                    ppl[i]["kyc"] = {"profession": job or None, "job_status": jstat, "employer": employer or None,
                                     "job_since": int(since) if since else None, "id_doc": id_doc, "id_expiry": exp.isoformat() if exp else None,
                                     "address_proof": addr, "tax_residence": taxres, "tin": tin or None, "us_person": us,
                                     "pep": pep, "sanctions_checked": sanc}
                    save_many({"people": ppl}, "kyc")
    # Block 2: origin of the money
    ob = base["profile"].get("onboarding") or {}
    with st.expander(UI["kyc_b_origin"][lang], icon=":material/account_balance:"):
        with st.form(f"{cid}_kyc_origin", border=False):
            po, wo, do = UI["kyc_purpose_opts"][lang], UI["kyc_wealth_opts"][lang], UI["kyc_docs_opts"][lang]
            c1, c2 = st.columns(2)
            purpose = c1.multiselect(UI["kyc_purpose"][lang], list(po), ob.get("purpose", []), format_func=lambda k: po[k])
            worigin = c2.multiselect(UI["kyc_wealth"][lang], list(wo), ob.get("wealth_origin", []), format_func=lambda k: wo[k])
            c1, c2 = st.columns([2, 1])
            forigin = c1.text_input(UI["kyc_funds"][lang], ob.get("funds_origin") or "")
            famount = c2.number_input(UI["kyc_funds_amount"][lang], 0, 100_000_000, int(ob.get("funds_amount") or 0), step=1000)
            fproof = st.checkbox(UI["kyc_funds_proof"][lang], ob.get("funds_proof", False))
            docs = st.multiselect(UI["kyc_docs"][lang], list(do), ob.get("documents") or ["avis", "statement"],
                                  format_func=lambda k: do[k])
            if st.form_submit_button(UI["save"][lang], type="primary"):
                from datetime import date as _dd
                save_many({"onboarding": {"purpose": purpose, "wealth_origin": worigin, "funds_origin": forigin or None,
                                          "funds_amount": famount or None, "funds_proof": fproof, "documents": docs,
                                          "date": _dd.today().isoformat()}}, "kyc")
    # Block 3: family and heirs (used by the inheritance map)
    bp_ = base["profile"]
    with st.expander(UI["kyc_b_family"][lang], icon=":material/family_restroom:"):
        with st.form(f"{cid}_kyc_family", border=False):
            c1, c2, c3 = st.columns(3)
            other_u = c1.number_input(UI["kyc_other_union"][lang], 0, max(children, 0), min(bp_.get("children_other_union", 0), children))
            par_opts = [None, 0, 1, 2]
            parents = c2.selectbox(UI["kyc_parents"][lang], par_opts, par_opts.index(bp_.get("parents_alive")),
                                   format_func=lambda v: UI["kyc_unknown"][lang] if v is None else str(v))
            sib_opts = [None] + list(range(0, 11))
            sibs = c3.selectbox(UI["kyc_siblings"][lang], sib_opts, sib_opts.index(bp_.get("siblings")),
                                format_func=lambda v: UI["kyc_unknown"][lang] if v is None else str(v))
            c1, c2 = st.columns(2)
            disabled = c1.checkbox(UI["kyc_disabled"][lang], bp_.get("disabled_child", False))
            dv = c2.checkbox(UI["kyc_dv"][lang], bp_.get("dernier_vivant", False), disabled=profile.union != "marriage")
            av70_old = bp_.get("av_after_70") or {}
            av70_cols = st.columns(len(people))
            av70 = {p.name: av70_cols[n].number_input(f'{UI["kyc_av70"][lang]} · {p.name.split()[0]}', 0, 50_000_000,
                                                      int(av70_old.get(p.name, 0)), step=1000, help=UI["kyc_av70_help"][lang])
                    for n, p in enumerate(people)}
            st.markdown(f"**{UI['kyc_gifts'][lang]}**")
            gc = UI["kyc_gift_cols"][lang]
            gto = UI["kyc_gift_to"][lang]
            giver_opts = ["Joint"] + [p.name for p in people]
            gdf = pd.DataFrame([{gc[0]: g["year"], gc[1]: gto[g["to"]], gc[2]: g["amount"],
                                 gc[3]: g.get("giver", "Joint") if g.get("giver", "Joint") in giver_opts else "Joint"}
                                for g in bp_.get("gifts", [])], columns=gc)
            gedit = st.data_editor(gdf, num_rows="dynamic", hide_index=True, width="stretch", column_config={
                gc[0]: st.column_config.NumberColumn(min_value=1990, max_value=2030, format="%d", required=True),
                gc[1]: st.column_config.SelectboxColumn(options=list(gto.values()), required=True),
                gc[2]: st.column_config.NumberColumn(min_value=0, format="%d €", required=True),
                gc[3]: st.column_config.SelectboxColumn(options=giver_opts, required=True)})
            if st.form_submit_button(UI["save"][lang], type="primary"):
                back = {v: k for k, v in gto.items()}
                gifts = [{"year": int(r[gc[0]]), "to": back.get(r[gc[1]], "each_child"), "amount": float(r[gc[2]]),
                          "giver": r[gc[3]] or "Joint"} for _, r in gedit.dropna(subset=[gc[0], gc[2]]).iterrows()]
                save_many({"children_other_union": int(other_u), "parents_alive": parents, "siblings": sibs,
                           "disabled_child": disabled, "dernier_vivant": bool(dv) and profile.union == "marriage",
                           "av_after_70": {k: float(v) for k, v in av70.items() if v},
                           "gifts": gifts}, "kyc")
    st.caption(UI["kyc_rules"][lang])

# ---- INVESTOR PROFILE (MiFID II): full questionnaire, ESMA guidelines ---------
with T_PRO:
    st.caption(UI["pro_intro"][lang])
    p1, _, p2 = st.columns([13, 1, 9])
    with p1:
        with st.container(border=True):
            st.markdown(f"**{UI['pro_form'][lang]}**")
            with st.form(f"{cid}_risk_form", border=False):
                old = profile.risk.model_dump() if profile.risk else {}
                blocks = UI["pro_blocks"][lang]
                bhelp = UI["pro_block_help"][lang]
                ans = {}

                def radio(k):
                    q = suit.QUESTIONS[k]
                    opts = q["a"][lang]
                    ans[k] = st.radio(q["q"][lang], range(len(opts)), index=min(old.get(k, 0), len(opts) - 1),
                                      format_func=lambda i, o=opts: o[i], key=f"{cid}_q_{k}_{lang}")

                st.markdown(f'<div class="section">{blocks["A"]}</div>', unsafe_allow_html=True)
                radio("education")
                ans["finance_job"] = st.checkbox(UI["pro_finance_job"][lang], old.get("finance_job", False),
                                                 key=f"{cid}_q_fj")
                st.markdown(f'<div class="section">{blocks["G"]}</div>', unsafe_allow_html=True)
                st.caption(bhelp["G"])
                radio("income_stability")
                c1, c2 = st.columns(2)
                ans["dependents"] = c1.number_input(UI["pro_dependents"][lang], 0, 15, old.get("dependents", children),
                                                    key=f"{cid}_q_dep")
                c2.markdown("&nbsp;")
                ans["other_holdings"] = c2.checkbox(UI["pro_other"][lang], old.get("other_holdings", False),
                                                    key=f"{cid}_q_oth")
                radio("big_expense")
                radio("wealth_share")
                st.markdown(f'<div class="section">{blocks["B"]}</div>', unsafe_allow_html=True)
                st.caption(bhelp["B"])
                pc = UI["pro_cols"][lang]
                prev = {x["family"]: x for x in old.get("products", [])}
                if old and not prev:          # old short questionnaire: start the table from its two answers
                    for k_, _, lv_ in suit.FAMILIES:
                        if lv_ <= old.get("knowledge", 0):
                            yrs_ = old.get("experience", 0) if lv_ >= 2 else 0
                            prev[k_] = {"knows": True, "invested": yrs_ > 0, "years": yrs_, "trades": 0}
                yrs, trd = suit.YEARS[lang], suit.TRADES[lang]
                pdf_ = pd.DataFrame([{pc[0]: lbl[lang], pc[1]: prev.get(k, {}).get("knows", False),
                                      pc[2]: yrs[prev.get(k, {}).get("years", 0) if prev.get(k, {}).get("invested") else 0],
                                      pc[3]: trd[prev.get(k, {}).get("trades", 0)]}
                                     for k, lbl, _ in suit.FAMILIES])
                pedit = st.data_editor(pdf_, hide_index=True, width="stretch", key=f"{cid}_q_products_{lang}",
                                       disabled=[pc[0]], column_config={
                                           pc[0]: st.column_config.TextColumn(width="medium"),
                                           pc[1]: st.column_config.CheckboxColumn(width="small"),
                                           pc[2]: st.column_config.SelectboxColumn(options=yrs, required=True, width="small",
                                                                                   help=UI["pro_cols_help"][lang][0]),
                                           pc[3]: st.column_config.SelectboxColumn(options=trd, required=True, width="small",
                                                                                   help=UI["pro_cols_help"][lang][1])})
                st.markdown(f'<div class="section">{blocks["C"]}</div>', unsafe_allow_html=True)
                st.caption(bhelp["C"])
                qo = UI["pro_quiz_opts"][lang]
                quiz_old = old.get("quiz", [])
                quiz = []
                fam_lbl = {k: lbl[lang] for k, lbl, _ in suit.FAMILIES}
                fam_lbl["basics"] = UI["pro_basics"][lang]
                last_fam = None
                for qi, (qq, _, qfam) in enumerate(suit.QUIZ):
                    if qfam != last_fam:
                        st.markdown(f"**{fam_lbl[qfam]}**")
                        last_fam = qfam
                    prev_a = quiz_old[qi] if qi < len(quiz_old) else None
                    a = st.radio(f"{qi + 1}. {qq[lang]}", [True, False, None], [True, False, None].index(prev_a),
                                 format_func=lambda v: qo[0] if v is True else qo[1] if v is False else qo[2],
                                 horizontal=True, key=f"{cid}_quiz{qi}_{lang}")
                    quiz.append(a)
                st.markdown(f'<div class="section">{blocks["D"]}</div>', unsafe_allow_html=True)
                st.caption(bhelp["D"])
                gcl = UI["pro_goal_cols"][lang]
                gl = {k: v[lang] for k, v in suit.GOALS.items()}
                gdf_ = pd.DataFrame([{gcl[0]: gl.get(g["kind"], g["kind"]), gcl[1]: g["horizon"], gcl[2]: g.get("amount")}
                                     for g in old.get("goals", [])], columns=gcl)
                gdf_[gcl[2]] = pd.to_numeric(gdf_[gcl[2]], errors="coerce")
                gedit_ = st.data_editor(gdf_, num_rows="dynamic", hide_index=True, width="stretch",
                                        key=f"{cid}_q_goals_{lang}", column_config={
                                            gcl[0]: st.column_config.SelectboxColumn(options=list(gl.values()), required=True),
                                            gcl[1]: st.column_config.NumberColumn(min_value=0, max_value=60, format="%d", required=True),
                                            gcl[2]: st.column_config.NumberColumn(min_value=0, format="%d €")})
                radio("liquidity")
                st.markdown(f'<div class="section">{blocks["E"]}</div>', unsafe_allow_html=True)
                for k in ("horizon", "reaction", "choice", "loss", "objective"):
                    radio(k)
                st.markdown(f'<div class="section">{blocks["F"]}</div>', unsafe_allow_html=True)
                st.caption(bhelp["F"])
                radio("esg")
                c1, c2 = st.columns(2)
                for col, k in ((c1, "esg_taxonomy"), (c2, "esg_sfdr")):
                    q = suit.QUESTIONS[k]
                    ans[k] = col.selectbox(q["q"][lang], range(len(q["a"][lang])), old.get(k, 0),
                                           format_func=lambda i, o=q["a"][lang]: o[i], key=f"{cid}_q_{k}_{lang}")
                pai = {k: v[lang] for k, v in suit.PAI.items()}
                ans["esg_pai"] = st.multiselect(UI["pro_pai"][lang], list(pai), old.get("esg_pai", []),
                                                format_func=lambda k: pai[k], key=f"{cid}_q_pai_{lang}")
                if st.form_submit_button(UI["pro_save"][lang], type="primary"):
                    from datetime import date as _d
                    yi, ti = {v: n for n, v in enumerate(yrs)}, {v: n for n, v in enumerate(trd)}
                    prods = [{"family": k, "knows": bool(r[pc[1]]) or yi.get(r[pc[2]], 0) > 0,
                              "invested": yi.get(r[pc[2]], 0) > 0, "years": yi.get(r[pc[2]], 0), "trades": ti.get(r[pc[3]], 0)}
                             for (k, _, _), (_, r) in zip(suit.FAMILIES, pedit.iterrows())]
                    gback = {v: k for k, v in gl.items()}
                    goals = [{"kind": gback.get(r[gcl[0]], "growth"), "horizon": int(r[gcl[1]]),
                              "amount": None if pd.isna(r[gcl[2]]) else float(r[gcl[2]])}
                             for _, r in gedit_.dropna(subset=[gcl[0], gcl[1]]).iterrows()]
                    save_profile("risk", {**ans, "products": prods, "quiz": quiz, "goals": goals,
                                          "date": _d.today().isoformat()}, "profile")
        st.caption(UI["pro_method"][lang])
    with p2:
        if not risk_p:
            st.info(UI["pro_none"][lang])
        else:
            lvl = risk_p["level"]
            segs = "".join(f'<div class="seg{" on" if i <= lvl else ""}"><span>{suit.PROFILES[i][lang]}</span></div>'
                           for i in range(1, 6))
            st.markdown(f'''<div class="probox"><div class="l">{UI["pro_result"][lang]}</div>
<div class="v">{suit.PROFILES[lvl][lang]}</div><div class="s">{UI["pro_max"][lang].format(m=risk_p["max_sri"])} ·
{UI["pro_date"][lang].format(d=date_txt(profile.risk.date, lang)) if profile.risk.date else ""}</div>
<div class="segs">{segs}</div></div>''', unsafe_allow_html=True)
            if risk_p["limited_by"]:
                st.caption(UI["pro_limited"][lang].format(b=suit.PROFILES[risk_p["base"]][lang],
                                                          w=", ".join(UI["pro_caps"][lang][k] for k in risk_p["limited_by"])))
            kn = risk_p["knowledge"]
            test = (UI["pro_test"][lang].format(r=kn["right"], n=kn["n"]) if kn.get("n") else UI["pro_test_none"][lang])
            kpi_cards([(UI["pro_know"][lang], UI["pro_know_lv"][lang][kn["k"]], test, kn.get("test_ok") is False),
                       (UI["pro_form"][lang], UI["pro_answers"][lang].format(n=suit.answered(profile.risk)),
                        UI["pro_date"][lang].format(d=date_txt(profile.risk.date, lang)) if profile.risk.date else "",
                        not profile.risk.products)], cols=2)
            if not profile.risk.products:
                st.info(UI["pro_old"][lang], icon=":material/info:")
            st.markdown(f'<div class="section">{UI["pro_contra_t"][lang]}</div>', unsafe_allow_html=True)
            if risk_p["contradictions"]:
                st.warning("\n".join(f"- {UI['pro_contra'][lang][x]}" for x in risk_p["contradictions"]),
                           icon=":material/help:")
            else:
                st.caption(UI["pro_contra_none"][lang])
            st.markdown(f'<div class="section">{UI["ade_t"][lang]}</div>', unsafe_allow_html=True)
            dec = "," if lang != "en" else "."
            kpi_cards([(UI["ade_avg"][lang], f'{ade["avg"]:.1f}'.replace(".", dec), UI["ade_avg_sub"][lang], False),
                       (UI["ade_max"][lang], str(risk_p["max_sri"]), UI["pro_result"][lang].lower(), False)], cols=2)
            kpi_cards([(UI["ade_above"][lang], pct(ade["above_share"], lang), UI["ade_above_sub"][lang], ade["above_share"] > 0.25),
                       (UI["ade_status"][lang], UI["ade_ok" if ade["fits"] else "ade_ko"][lang], UI["ade_ok_sub"][lang],
                        not ade["fits"])], cols=2)
            from engine.report_suitability import suitability_pdf
            st.download_button(UI["rep_btn"][lang], suitability_pdf(
                {"title": title, "client_no": str(no_of(cid)), "lang": lang, "people": [p.name for p in people],
                 "answers": profile.risk.model_dump(), "profile": risk_p, "contradictions": [UI["pro_contra"][lang][x] for x in risk_p["contradictions"]], "adequacy": ade, "net": nw["net"],
                 "financial": statement.grand_total, "income": bud["income"] if bud else None,
                 "flags": [(f.title, f.talking_point) for f in flags[:4]], "fees": fee_r}),
                f"rapport_adequation_{cid}.pdf", "application/pdf", icon=":material/download:", width="stretch")
            st.caption(UI["rep_help"][lang])
    if ade:
        st.markdown(f'<div class="section">{UI["ade_lines"][lang]}</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame([{UI["col_position"][lang]: r["name"], UI["col_value"][lang]: money(r["value"], lang),
                                    "%": pct(r["weight"], lang), UI["c_risk"][lang]: r["sri"],
                                    UI["c_fit"][lang]: UI["fit_yes" if r["ok"] else "fit_no"][lang]}
                                   for r in sorted(ade["rows"], key=lambda r: -r["value"])]),
                     hide_index=True, width="stretch",
                     column_config={UI["col_value"][lang]: st.column_config.TextColumn(alignment="right"),
                                    "%": st.column_config.TextColumn(alignment="right"),
                                    UI["c_risk"][lang]: st.column_config.ProgressColumn(min_value=0, max_value=7, format="%d")})
        st.caption(UI["ade_rule"][lang])

# ---- TRACK RECORD: what are past purchases worth today? -----------------------
with PF_HIST:
    st.caption(UI["tr_intro"][lang])
    _pur = [x.model_dump() for x in profile.purchases]
    # 1. find a share and add it
    with st.container(border=True):
        q1, q2, q3, q4 = st.columns([4, 2, 2, 1.3], vertical_alignment="bottom")
        _q = q1.text_input(UI["tr_search"][lang], key=f"{cid}_tr_q", placeholder="Nvidia, LVMH, AAPL...")
        _hits = mkt.search(_q) if _q else []
        from datetime import date as _dt
        _d = q2.date_input(UI["tr_date"][lang], _dt(2015, 1, 2), min_value=_dt(1990, 1, 1), max_value=_dt.today(),
                           format="DD/MM/YYYY", key=f"{cid}_tr_d")
        _n = q3.number_input(UI["tr_qty"][lang], 0.0, value=10.0, step=1.0, format="%.0f", key=f"{cid}_tr_n")
        _pick = None
        if _hits:
            _pick = st.radio(UI["tr_search"][lang], range(len(_hits)), horizontal=True, label_visibility="collapsed",
                             format_func=lambda i: f'{_hits[i]["name"]} ({_hits[i]["symbol"]}, {_hits[i]["exchange"]})',
                             key=f"{cid}_tr_pick")
        if q4.button(UI["tr_add"][lang], key=f"{cid}_tr_add", type="primary", disabled=not _hits, width="stretch"):
            h_ = _hits[_pick or 0]
            _pur.append({"symbol": h_["symbol"], "name": h_["name"], "date": _d.isoformat(), "quantity": _n,
                         "wrapper": "pea" if mkt.market_of(h_["symbol"]) in ("FR", "EU") else "cto"})
            save_profile("purchases", _pur, "track")
    # 2. the list, editable
    with st.expander(UI["tr_edit_t"][lang] + f" ({len(_pur)})", icon=":material/edit:"):
        ci_ = UI["tr_cols_in"][lang]
        wr_ = UI["tr_wrappers"][lang]
        ed_ = st.data_editor(pd.DataFrame([{**x, "wrapper": wr_[x["wrapper"]]} for x in _pur],
                                          columns=["symbol", "name", "date", "quantity", "price", "fees", "wrapper", "current_price", "currency"]),
                             num_rows="dynamic", width="stretch", key=f"{cid}_tr_ed",
                             column_config={"symbol": st.column_config.TextColumn(ci_[0], required=True),
                                            "name": st.column_config.TextColumn(ci_[1]),
                                            "date": st.column_config.TextColumn(ci_[2], help="AAAA-MM-JJ"),
                                            "quantity": st.column_config.NumberColumn(ci_[3], min_value=0, format="%g"),
                                            "price": st.column_config.NumberColumn(ci_[4], min_value=0, help=UI["tr_in_help"][lang]),
                                            "fees": st.column_config.NumberColumn(ci_[5], min_value=0, default=0),
                                            "wrapper": st.column_config.SelectboxColumn(ci_[6], options=list(wr_.values()), default=wr_["cto"]),
                                            "current_price": st.column_config.NumberColumn(ci_[7], min_value=0),
                                            "currency": st.column_config.SelectboxColumn(ci_[8], options=["EUR", "USD", "CHF", "GBP"])})
        if st.button(UI["save"][lang], key=f"{cid}_tr_save", type="primary"):
            back = {v: k for k, v in wr_.items()}
            rows_ = []
            for _, r_ in ed_.iterrows():
                if not r_.get("symbol") or pd.isna(r_.get("quantity")) or not r_.get("date"):
                    continue
                num = lambda v: None if v is None or pd.isna(v) else float(v)
                rows_.append({"symbol": str(r_["symbol"]).strip().upper(), "name": r_.get("name") or "", "date": str(r_["date"])[:10],
                              "quantity": float(r_["quantity"]), "price": num(r_.get("price")), "fees": num(r_.get("fees")) or 0,
                              "wrapper": back.get(r_.get("wrapper"), "cto"), "current_price": num(r_.get("current_price")),
                              "currency": None if not r_.get("currency") or pd.isna(r_.get("currency")) else r_["currency"]})
            save_profile("purchases", rows_, "track")
    if not _pur:
        st.info(UI["tr_empty"][lang])
    else:
        _bk = st.segmented_control(UI["tr_bench"][lang], list(track.BENCHMARKS), default="world", key=f"{cid}_tr_b",
                                   format_func=lambda k: track.BENCHMARKS[k][1]) or "world"
        with st.spinner("…"):
            TB, TC = track_cached(json.dumps(_pur, sort_keys=True), _bk, mkt.FAKE)
        tt = TB["total"]
        ok_ = [r for r in TB["rows"] if r.get("found")]
        lost = [r["symbol"] for r in TB["rows"] if not r.get("found")]
        if lost:
            st.warning(UI["tr_not_found"][lang].format(s=", ".join(lost)), icon=":material/search_off:")
        if ok_:
            kk, ksub = UI["tr_kpi"][lang], UI["tr_kpi_sub"][lang]
            kpi_cards([(kk[0], money(tt["cost"], lang), ksub[0].format(d=date_txt(tt["first"], lang)), False),
                       (kk[1], money(tt["value"], lang), ksub[1].format(n=len(ok_)), False),
                       (kk[2], money(tt["gain"], lang), ksub[2].format(p=pct(tt["gain_pct"], lang)), tt["gain"] < 0),
                       (kk[3], money(tt["dividends"], lang), ksub[3], False),
                       (kk[4], pct(track.annual(tt["total_pct"], tt["years"]), lang, 1), ksub[4], False)], cols=5)
            cc_ = UI["tr_cols"][lang]
            num0 = lambda x: (f"{x:,.0f}".replace(",", " ") if lang == "fr" else f"{x:,.0f}".replace(",", ".") if lang == "de" else f"{x:,.0f}")
            def px(v, cur):
                s_ = f"{v:,.2f}"
                s_ = s_.replace(",", " ").replace(".", ",") if lang == "fr" else s_.replace(",", "X").replace(".", ",").replace("X", ".") if lang == "de" else s_
                return f"{s_} {cur}"
            st.dataframe(pd.DataFrame([{
                cc_[0]: r["name"], cc_[1]: date_txt(r["date"], lang),
                cc_[2]: f'{r["quantity"]:g} → {num0(r["shares_now"])}',
                cc_[3]: px(r["paid"], r["currency"]), cc_[4]: px(r["price_now"], r["currency"]),
                cc_[5]: money(r["cost"], lang), cc_[6]: money(r["value"], lang), cc_[7]: money(r["dividends"], lang),
                cc_[8]: pct(r["gain_pct"], lang), cc_[9]: pct(r["cagr"], lang, 1)}
                for r in ok_]), hide_index=True, width="stretch",
                column_config={c_: st.column_config.TextColumn(alignment="right") for c_ in cc_[2:10]})
            if len(ok_) > 1:
                st.caption(UI["tr_best"][lang].format(b=TB["best"]["name"], p=pct(TB["best"]["total_pct"], lang),
                                                      w=TB["worst"]["name"], q=pct(TB["worst"]["total_pct"], lang)))
            # chart
            st.markdown(f'<div class="section">{UI["tr_chart_t"][lang]}</div>', unsafe_allow_html=True)
            ser = UI["tr_series"][lang]
            bname = track.BENCHMARKS[_bk][1]
            long_ = []
            for pt in TC:
                long_.append({"m": pt["month"] + "-01", "s": ser["value"], "v": pt["value"]})
                long_.append({"m": pt["month"] + "-01", "s": ser["invested"], "v": pt["invested"]})
                if "bench" in pt:
                    long_.append({"m": pt["month"] + "-01", "s": bname, "v": pt["bench"]})
            if long_:
                dfc = pd.DataFrame(long_)
                order = [ser["value"], bname, ser["invested"]]
                ch = alt.Chart(dfc).mark_line(strokeWidth=2).encode(
                    x=alt.X("m:T", title=None, axis=alt.Axis(format="%Y", grid=False)),
                    y=alt.Y("v:Q", title=None, axis=alt.Axis(format="~s")),
                    color=alt.Color("s:N", title=None, sort=order,
                                    scale=alt.Scale(domain=order, range=["#2f3c96", "#7fa7e0", "#9aa1b5"]),
                                    legend=alt.Legend(orient="top")),
                    strokeDash=alt.condition(alt.datum.s == ser["invested"], alt.value([5, 4]), alt.value([0])),
                    tooltip=[alt.Tooltip("m:T", format="%m/%Y", title=""), alt.Tooltip("s:N", title=""),
                             alt.Tooltip("v:Q", format=",.0f", title="€")]).properties(height=320)
                st.altair_chart(ch, width="stretch")
            # comparison and tax
            bb = TB["bench"]
            if bb and bb.get("ok"):
                st.markdown("- " + UI["tr_bench_line"][lang].format(
                    b=bb["label"], v=money(bb["value"], lang), g=pct(bb["gain_pct"], lang), c=pct(bb["cagr"], lang, 1),
                    sv=money(tt["value"] + tt["dividends"], lang), sg=pct(tt["total_pct"], lang),
                    sc=pct(track.annual(tt["total_pct"], tt["years"]), lang, 1)))
            else:
                st.caption(UI["tr_bench_fail"][lang])
            st.markdown("- " + UI["tr_tax_line"][lang].format(t=money(tt["tax"], lang), n=money(tt["net_if_sold"], lang)))
            with st.expander(UI["tr_splits_t"][lang], icon=":material/call_split:"):
                for r in ok_:
                    if r["splits"]:
                        sp_ = ", ".join(UI["tr_split_one"][lang].format(r=f"{x:g}", d=date_txt(d, lang)) for d, x in r["splits"])
                        st.markdown("- " + UI["tr_split_line"][lang].format(n=f'{r["name"]} ({r["quantity"]:g})', s=sp_,
                                                                            a=num0(r["shares_now"])))
                    else:
                        st.markdown(f'- {r["name"]} : {UI["tr_no_split"][lang]}' if lang == "fr" else f'- {r["name"]}: {UI["tr_no_split"][lang]}')
            st.caption(UI["tr_bench_note"][lang])
        st.caption(UI["tr_note"][lang])

# ---- FEES (end of the Portfolio tab) -----------------------------------------
with PF_NOW:
    st.markdown(f'<div class="section">{UI["fee_t"][lang]}</div>', unsafe_allow_html=True)
    kpi_cards([(UI["fee_year"][lang], money(fee_r["per_year"], lang), UI["fee_year_sub"][lang], False),
               (UI["fee_avg"][lang], rate_txt(fee_r["avg"], lang), UI["fee_avg_sub"][lang], False),
               (UI["fee_10y"][lang], money(fee_r["cost_10y"], lang), UI["fee_10y_sub"][lang], False)], cols=3)
    if fee_r["rows"]:
        st.dataframe(pd.DataFrame([{UI["col_position"][lang]: r["name"], UI["col_account"][lang]: ACCOUNT_LABELS[r["account"]][lang],
                                    UI["c_fund_fee"][lang]: rate_txt(r["fund"], lang) if r["fund"] else "–",
                                    UI["c_contract_fee"][lang]: rate_txt(r["contract"], lang) if r["contract"] else "–",
                                    UI["c_year_cost"][lang]: money(r["year"], lang)} for r in fee_r["rows"]]),
                     hide_index=True, width="stretch",
                     column_config={k: st.column_config.TextColumn(alignment="right")
                                    for k in (UI["c_fund_fee"][lang], UI["c_contract_fee"][lang], UI["c_year_cost"][lang])})
    st.caption(UI["fee_note"][lang])

# ---- RETIREMENT (end of the Simulations tab) ---------------------------------
with T_SIM:
    with st.container(border=True):
        st.markdown(f"#### {UI['ret_t'][lang]}")
        st.caption(UI["ret_help"][lang])
        oldest = max(people, key=lambda p: p.age)
        r1, r2, r3, r4 = st.columns(4)
        ret_age = r1.number_input(UI["ret_age"][lang], 50, 75, max(profile.retirement_age or 64, 50), 1, key=f"{cid}_rage")
        pension = r2.number_input(UI["ret_pension"][lang], 0, 100_000, int(profile.pension_month or 0), 100,
                                  key=f"{cid}_pens", help=UI["ret_pension_help"][lang])
        target = r3.number_input(UI["ret_target"][lang], 0, 200_000, int(profile.target_month or 0), 100, key=f"{cid}_targ")
        save_m = r4.number_input(UI["ret_save"][lang], -100_000, 100_000, int(max(bud["saving"], 0)) if bud else 0, 100,
                                 key=f"{cid}_rsave")
        lvl = risk_p["level"] if risk_p else 3
        rp = retirement.project(oldest.age, ret_age, statement.grand_total, save_m * 12, pension, target, lvl)
        kpi_cards([(UI["ret_capital"][lang], money(rp["at_retirement"], lang), UI["ret_capital_sub"][lang], False),
                   (UI["ret_gap"][lang], money(rp["gap_year"] / 12, lang), UI["ret_gap_sub"][lang], False),
                   (UI["ret_from_cap"][lang], money(rp["monthly_from_capital"], lang), UI["ret_from_cap_sub"][lang],
                    rp["monthly_from_capital"] < rp["gap_year"] / 12),
                   (UI["ret_lasts"][lang], UI["ret_lasts_ok"][lang] if rp["ok"] else UI["ret_lasts_age"][lang].format(a=rp["runs_out"]),
                    oldest.name.split()[0], not rp["ok"])], cols=4)
        dfr = pd.DataFrame(rp["path"])
        area = alt.Chart(dfr).mark_area(color="#3d4fb8", opacity=0.18, line={"color": "#3d4fb8", "strokeWidth": 2}).encode(
            x=alt.X("age:Q", title=UI["ret_age_axis"][lang], scale=alt.Scale(domain=[oldest.age, retirement.LAST_AGE], nice=False),
                    axis=alt.Axis(grid=False, tickMinStep=5)),
            y=alt.Y("capital:Q", title=UI["ret_chart_y"][lang], axis=alt.Axis(format="~s")),
            tooltip=[alt.Tooltip("age:Q", title=UI["ret_age_axis"][lang]), alt.Tooltip("capital:Q", format=",.0f", title="€")])
        rule = alt.Chart(pd.DataFrame([{"age": ret_age}])).mark_rule(color="#6b736f", strokeDash=[4, 4]).encode(x="age:Q")
        st.altair_chart((area + rule).properties(height=240).configure(background="transparent").configure_view(stroke=None),
                        width="stretch")
        st.caption(UI["ret_note"][lang].format(p=suit.PROFILES[lvl][lang], r=rate_txt(N("projection_returns")[lvl], lang)))

# ---- INHERITANCE MAP ---------------------------------------------------------
# ---- INCOME TAX: the method of a tax course, step by step ------------------
def ledger(rows):
    """rows: (label, amount text, style) with style "", "sub" or "tot" -> a small aligned table."""
    body = "".join(f'<tr class="{k}"><td>{lbl}</td><td class="a">{v}</td></tr>' for lbl, v, k in rows)
    st.markdown(f'<table class="ledger">{body}</table>', unsafe_allow_html=True)


def dec(x, lang, d=2):
    s = f"{x:,.{d}f}"
    return s.replace(",", " ").replace(".", ",") if lang == "fr" else (
        s.replace(",", "X").replace(".", ",").replace("X", ".") if lang == "de" else s)


def step(no, i):
    title, why = UI["tx_steps"][lang][i]
    st.markdown(f'<div class="steph"><span class="stepno">{no}</span>{title}</div>', unsafe_allow_html=True)
    st.caption(why)


def tax_save(new: dict, tab: str):
    cur = dict(base["profile"].get("tax") or {})
    cur.update(new)
    save_profile("tax", cur, tab)


_tin = profile.tax
_L = UI["tx_l"][lang]
_country = lambda code: country(code, lang) if code else ""
with TX_STEP:
    R = itx.compute(client)
    st.caption(UI["tx_intro"][lang])
    ks, kss = UI["tx_kpi"][lang], UI["tx_kpi_sub"][lang]
    kpi_cards([(ks[0], money(R["total"], lang), kss[0], False),
               (ks[1], pct(R["formula"]["rate"], lang), kss[1], False),
               (ks[2], pct(R["average"], lang, 1), kss[2], False),
               (ks[3], money(R["ps_capital"] + R["ps_rent"], lang), kss[3], False)], cols=4)
    if R["notice"] is not None and abs(R["total"] - R["notice"]) > 50:
        st.caption(UI["tx_notice"][lang].format(n=money(R["notice"], lang), d=money(R["total"] - R["notice"], lang)))
    # 0. parts
    with st.container(border=True):
        step(1, 0)
        pdx = R["parts"]
        rows = []
        for k_, v_ in pdx["lines"]:
            lbl = (_L["base2"] if v_ == 2 else _L["base1"]) if k_ == "base" else _L[k_].format(n=pdx["kids"])
            rows.append((lbl, f"{v_:g}", "sub"))
        rows.append((_L["parts"], f'{R["n"]:g}', "tot"))
        ledger(rows)
        if pdx["avis"] is not None and abs(pdx["avis"] - R["n"]) > 1e-9:
            st.caption(_L["parts_avis"].format(n=f'{pdx["avis"]:g}'))
    # 1. categories
    with st.container(border=True):
        step(2, 1)
        rows = []
        for nm, sx in R["salaries"].items():
            if sx["gross"]:
                rows += [(_L["sal"].format(n=nm), money(sx["gross"], lang), ""),
                         ("− " + (_L["real"] if sx["used"] == "real" else _L["flat"]), money(-sx["deduction"], lang), "sub")]
        if R["foreign"]["gross"]:
            rows += [(_L["foreign"].format(c=_country(R["foreign_country"])), money(R["foreign"]["gross"], lang), ""),
                     ("− " + _L["flat"], money(-R["foreign"]["deduction"], lang), "sub")]
        if R["pensions"]["gross"]:
            rows.append((_L["pensions"], money(R["pensions"]["net"], lang), ""))
        rr = R["rent"]
        if rr["regime"] != "none":
            key_ = {"micro": "rent_micro", "real": "rent_real", "avis": "rent_avis"}[rr["regime"]]
            rows.append((_L[key_], money(max(rr["net"] + rr["global_cut"], 0), lang), ""))
            if rr["global_cut"]:
                rows.append((_L["rent_cut"], money(-rr["global_cut"], lang), "sub"))
        if R["cats"]["other"]:
            rows.append((_L["other"], money(R["cats"]["other"], lang), ""))
        rows.append((_L["rbg"], money(R["rbg"], lang), "tot"))
        ledger(rows)
    # 2. RBG -> RNI
    with st.container(border=True):
        step(3, 2)
        rows = [(_L["rbg"], money(R["rbg"], lang), "")]
        if R["notice_charges"]:
            rows.append(("− " + _L["charges_n"], money(-R["notice_charges"], lang), "sub"))
        if R["alimony"]:
            rows.append(("− " + _L["alimony"], money(-R["alimony"], lang), "sub"))
        if R["elderly"]:
            rows.append(("− " + _L["elderly"], money(-R["elderly"], lang), "sub"))
        rows.append((_L["rni"], money(R["rni"], lang), "tot"))
        ledger(rows)
    # 3. scale
    with st.container(border=True):
        step(4, 3)
        f_ = R["formula"]
        ledger([(_L["qf"].format(r=money(R["rni"], lang), n=f'{R["n"]:g}'), money(f_["qf"], lang), ""),
                (_L["tmi"], pct(f_["rate"], lang), ""),
                (_L["formula"].format(r=money(R["rni"], lang), t=dec(f_["rate"], lang), k=dec(f_["k"], lang) + " €",
                                      n=f'{R["n"]:g}'), "", "sub"),
                (_L["gross"], money(R["gross"], lang), "tot")])
    # 4. cap and décote
    with st.container(border=True):
        step(5, 4)
        rows = [(_L["gross"], money(R["gross"], lang), "")]
        if R["n"] > R["parts"]["base"]:
            rows += [(_L["without"], money(R["without_qf"], lang), "sub"),
                     (_L["advantage"], money(R["advantage"], lang), "sub"),
                     (_L["allowed"], money(R["allowed"], lang), "sub"),
                     (_L["capped"] if R["capped"] else _L["not_capped"], money(R["after_qf"], lang), "")]
        if R["decote"]:
            rows.append(("− " + _L["decote"].format(l=money(R["decote_limit"], lang)), money(-R["decote"], lang), "sub"))
        rows.append((_L["after"], money(R["after_decote"], lang), "tot"))
        ledger(rows)
    # 5. foreign, reductions, credits
    with st.container(border=True):
        step(6, 5)
        rows = [(_L["after"], money(R["after_decote"], lang), "")]
        if R["foreign_credit"]:
            rows.append(("− " + _L["fcredit"], money(-R["foreign_credit"], lang), "sub"))
        for k_ in ("school", "gifts", "home", "child"):
            if R[k_]:
                rows.append(("− " + _L[k_], money(-R[k_], lang), "sub"))
        if R["niches_cut"]:
            rows.append(("+ " + _L["niches"], money(R["niches_cut"], lang), "sub"))
        rows.append((_L["ir"], money(R["ir_scale"], lang), "tot"))
        ledger(rows)
    # 6. investments
    with st.container(border=True):
        step(7, 6)
        rows = [(_L["ir"], money(R["ir_scale"], lang), "")]
        if R["rcm"]:
            rows.append((_L["rcm"], money(R["rcm"], lang), "sub"))
        if R["gains"]:
            rows.append((_L["gains"], money(R["gains"], lang), "sub"))
        rows.append(("+ " + _L["pfu"], money(R["pfu_ir"], lang), ""))
        rows.append((_L["total"], money(R["total"], lang), "tot"))
        ledger(rows)
        ledger([(_L["ps_c"], money(R["ps_capital"], lang), "sub"), (_L["ps_r"], money(R["ps_rent"], lang), "sub")])
    st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(
        f"[{SOURCES[k].source}]({SOURCES[k].url})" for k in
        ("tax_brackets_2026", "salary_deduction", "qf_caps", "decote", "foreign_income_credit", "pfu_rate")))

with TX_RENT:
    st.caption(UI["rf_help"][lang])
    fi = UI["rf_in"][lang]
    _rg0 = _tin.rent_gross if _tin.rent_gross is not None else float(
        sum(p.rent_year or 0 for p in profile.real_estate if p.kind == "rental"))
    with st.container(border=True):
        r1, r2 = st.columns(2)
        rg = r1.number_input(fi[0], 0.0, value=float(_rg0), step=500.0, format="%.0f", key=f"{cid}_rf_g")
        rc = r2.number_input(fi[1], 0.0, value=float(_tin.rent_costs), step=100.0, format="%.0f", key=f"{cid}_rf_c")
        ri = r1.number_input(fi[2], 0.0, value=float(_tin.rent_interest), step=100.0, format="%.0f", key=f"{cid}_rf_i")
        rw = r2.number_input(fi[3], 0.0, value=float(_tin.rent_works), step=500.0, format="%.0f", key=f"{cid}_rf_w")
        re_ = st.checkbox(fi[4], value=_tin.rent_energy, key=f"{cid}_rf_e")
    t_ = _tin.model_copy(update={"rent_gross": rg, "rent_costs": rc, "rent_interest": ri, "rent_works": rw, "rent_energy": re_})
    if not (rg or rc or ri or rw):
        st.info(UI["rf_avis" if (avis and avis.revenus_fonciers) else "rf_none"][lang])
    else:
        cmp_ = itx.rent_compare(client, t_)
        cols_, rows_ = UI["rf_cols"][lang], UI["rf_rows"][lang]
        m_, r_ = cmp_["micro"], cmp_["real"]
        df_ = pd.DataFrame([
            [rows_[0], money(m_["rent"]["micro"], lang) if cmp_["micro_ok"] else "-", money(r_["rent"]["real"], lang)],
            [rows_[1], money(m_["ir"], lang) if cmp_["micro_ok"] else "-", money(r_["ir"], lang)],
            [rows_[2], money(m_["ps"], lang) if cmp_["micro_ok"] else "-", money(r_["ps"], lang)],
            [rows_[3], money(m_["cost"], lang) if cmp_["micro_ok"] else "-", money(r_["cost"], lang)]], columns=cols_)
        st.dataframe(df_, hide_index=True, width="stretch",
                     column_config={c_: st.column_config.TextColumn(alignment="right") for c_ in cols_[1:]})
        if cmp_["micro_ok"]:
            st.success(UI["rf_best"][lang].format(b=UI["rf_names"][lang][cmp_["best"]], d=money(cmp_["difference"], lang)),
                       icon=":material/check:")
        else:
            st.info(UI["rf_no_micro"][lang])
        rr_ = r_["rent"]
        if rr_["real"] < 0:
            st.markdown("- " + UI["rf_deficit"][lang].format(
                g=money(rr_["global_cut"], lang), c=money(rr_["carry"], lang),
                l=money(N("deficit_foncier")["energy" if re_ else "global"], lang)))
    if st.button(UI["tx_save"][lang], key=f"{cid}_rf_save", icon=":material/save:"):
        tax_save({"rent_gross": rg, "rent_costs": rc, "rent_interest": ri, "rent_works": rw, "rent_energy": re_}, "tax_rent")
    st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(
        f"[{SOURCES[k].source}]({SOURCES[k].url})" for k in ("micro_foncier", "deficit_foncier", "social_charges_property")))

with TX_WORK:
    st.caption(UI["ws_help"][lang])
    wi = UI["ws_in"][lang]
    split_ = itx.salary_split(client, _tin)
    work_new = {}
    for i_, p_ in enumerate(people):
        w0 = _tin.work.get(p_.name)
        if not split_.get(p_.name) and not w0:
            continue
        with st.container(border=True):
            st.markdown(f"**{p_.name}**")
            a1, a2, a3 = st.columns(3)
            sal_ = a1.number_input(wi[0], 0.0, value=float(w0.salary if w0 and w0.salary is not None else split_.get(p_.name, 0)),
                                   step=1000.0, key=f"{cid}_ws_s{i_}")
            km_ = a2.number_input(wi[1], 0.0, value=float(w0.km if w0 else 0), step=500.0, format="%.0f", key=f"{cid}_ws_k{i_}")
            cv_ = a3.selectbox(wi[2], [3, 4, 5, 6, 7], index=[3, 4, 5, 6, 7].index(w0.cv if w0 else 5), key=f"{cid}_ws_c{i_}")
            b1, b2, b3 = st.columns(3)
            ml_ = b1.number_input(wi[4], 0.0, value=float(w0.meals if w0 else 0), step=100.0, format="%.0f", key=f"{cid}_ws_m{i_}")
            ot_ = b2.number_input(wi[5], 0.0, value=float(w0.other if w0 else 0), step=100.0, format="%.0f", key=f"{cid}_ws_o{i_}")
            el_ = b3.checkbox(wi[3], value=bool(w0.electric) if w0 else False, key=f"{cid}_ws_e{i_}")
            work_new[p_.name] = {"salary": sal_, "km": km_, "cv": cv_, "electric": el_, "meals": ml_, "other": ot_}
    if work_new:
        from engine.schema import WorkCosts as _WC
        t_ = _tin.model_copy(update={"work": {k: _WC(**v) for k, v in work_new.items()}})
        wc_ = itx.work_compare(client, t_)
        cols_ = UI["ws_cols"][lang]
        st.dataframe(pd.DataFrame([{cols_[0]: nm, cols_[1]: money(sx["gross"], lang), cols_[2]: money(sx["flat"], lang),
                                    cols_[3]: money(sx["real"], lang), cols_[4]: money(sx["km"], lang),
                                    cols_[5]: UI["tx_l"][lang]["real" if sx["used"] == "real" else "flat"]}
                                   for nm, sx in wc_["people"].items() if sx["gross"]]), hide_index=True, width="stretch",
                     column_config={c_: st.column_config.TextColumn(alignment="right") for c_ in cols_[1:5]})
        if wc_["saving"] > 0:
            st.success(UI["ws_saving"][lang].format(s=money(wc_["saving"], lang)), icon=":material/check:")
        else:
            st.info(UI["ws_no_saving"][lang])
        if st.button(UI["tx_save"][lang], key=f"{cid}_ws_save", icon=":material/save:"):
            tax_save({"work": work_new}, "tax_work")
    if avis and avis.revenus_source_etrangere:
        st.caption(UI["ws_foreign"][lang].format(c=_country(avis.pays_revenus_etrangers)))
    st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(
        f"[{SOURCES[k].source}]({SOURCES[k].url})" for k in ("salary_deduction", "km_scale")))

with TX_FAM:
    st.caption(UI["hh_help"][lang])
    hi = UI["hh_in"][lang]
    with st.container(border=True):
        h1, h2 = st.columns(2)
        dep_ = h1.number_input(hi[0], 0, 12, value=int(_tin.dependants if _tin.dependants is not None
                                                       else max(children - len(_tin.adult_children), 0)), key=f"{cid}_hh_d")
        dis_ = h2.number_input(hi[3], 0, 4, value=int(_tin.disabled), key=f"{cid}_hh_i")
        sp_ = h1.checkbox(hi[1], value=_tin.single_parent, key=f"{cid}_hh_t", disabled=itx.couple(client))
        ra_ = h2.checkbox(hi[2], value=_tin.raised_alone, key=f"{cid}_hh_l", disabled=itx.couple(client))
        st.markdown(f"**{UI['hh_adults'][lang]}**")
        hc = UI["hh_cols"][lang]
        ed_ = st.data_editor(pd.DataFrame([{"age": k.age, "student": k.student, "income": k.income, "support": k.support}
                                           for k in _tin.adult_children] or [], columns=["age", "student", "income", "support"]),
                             num_rows="dynamic", width="stretch", key=f"{cid}_hh_ed",
                             column_config={"age": st.column_config.NumberColumn(hc[0], min_value=18, max_value=40, default=19),
                                            "student": st.column_config.CheckboxColumn(hc[1], default=True),
                                            "income": st.column_config.NumberColumn(hc[2], min_value=0, default=0, format="%d €"),
                                            "support": st.column_config.NumberColumn(hc[3], min_value=0, default=0, format="%d €")})
    adults_ = []
    for _, row in ed_.iterrows():
        if pd.notna(row.get("age")):
            adults_.append({"age": int(row["age"]), "student": bool(row.get("student")) if pd.notna(row.get("student")) else True,
                            "income": float(row["income"]) if pd.notna(row.get("income")) else 0.0,
                            "support": float(row["support"]) if pd.notna(row.get("support")) else 0.0})
    from engine.schema import TaxInputs as _TI
    t_ = _TI(**{**_tin.model_dump(), "dependants": dep_, "disabled": dis_, "single_parent": sp_ and not itx.couple(client),
                "raised_alone": ra_ and not itx.couple(client), "adult_children": adults_})
    pdx_ = itx.parts_detail(client, t_)
    st.markdown(f'<div class="section">{UI["hh_parts_t"][lang]}</div>', unsafe_allow_html=True)
    rows = []
    for k_, v_ in pdx_["lines"]:
        lbl = (_L["base2"] if v_ == 2 else _L["base1"]) if k_ == "base" else _L[k_].format(n=pdx_["kids"])
        rows.append((lbl, f"{v_:g}", "sub"))
    rows.append((_L["parts"], f'{pdx_["total"]:g}', "tot"))
    ledger(rows)
    if not adults_:
        st.info(UI["hh_none"][lang])
    for j_, k_ in enumerate(t_.adult_children):
        o_ = itx.adult_child_options(client, t_, j_)
        st.markdown(f'<div class="section">{UI["hh_opt_t"][lang].format(n=j_ + 1, a=k_.age)}</div>', unsafe_allow_html=True)
        names_, c2_ = UI["hh_opts"][lang], UI["hh_cols2"][lang]
        st.dataframe(pd.DataFrame([{
            c2_[0]: names_[key_].format(m=money(v_.get("amount", 0), lang)) + (f' ({UI["hh_best"][lang]})' if key_ == o_["best"] else ""),
            c2_[1]: money(v_["parents"], lang), c2_[2]: money(v_["child"], lang), c2_[3]: money(v_["total"], lang)}
            for key_, v_ in o_["options"].items()]), hide_index=True, width="stretch",
            column_config={c_: st.column_config.TextColumn(alignment="right") for c_ in c2_[1:]})
    if adults_:
        st.caption(UI["hh_note"][lang])
    if st.button(UI["tx_save"][lang], key=f"{cid}_hh_save", icon=":material/save:"):
        tax_save({"dependants": dep_, "disabled": dis_, "single_parent": t_.single_parent, "raised_alone": t_.raised_alone,
                  "adult_children": adults_}, "tax_family")
    st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(
        f"[{SOURCES[k].source}]({SOURCES[k].url})" for k in ("qf_caps", "attach_age", "alimony_adult_child")))

with TX_CRED:
    st.caption(UI["cr_help"][lang])
    ci = UI["cr_in"][lang]
    with st.container(border=True):
        c1_, c2_ = st.columns(2)
        hh_ = c1_.number_input(ci[0], 0.0, value=float(_tin.home_help), step=500.0, format="%.0f", key=f"{cid}_cr_h")
        cc_ = c2_.number_input(ci[1], 0.0, value=float(_tin.childcare), step=500.0, format="%.0f", key=f"{cid}_cr_c")
        k6_ = c2_.number_input(ci[2], 0, 8, value=int(_tin.kids_under_6), key=f"{cid}_cr_k")
        g66 = c1_.number_input(ci[6], 0.0, value=float(_tin.gifts_66), step=100.0, format="%.0f", key=f"{cid}_cr_g")
        g75 = c1_.number_input(ci[7], 0.0, value=float(_tin.gifts_75), step=100.0, format="%.0f", key=f"{cid}_cr_g7")
        s1, s2, s3 = st.columns(3)
        sc_ = {"college": s1.number_input(ci[3], 0, 8, value=int(_tin.school.get("college", 0)), key=f"{cid}_cr_s1"),
               "lycee": s2.number_input(ci[4], 0, 8, value=int(_tin.school.get("lycee", 0)), key=f"{cid}_cr_s2"),
               "sup": s3.number_input(ci[5], 0, 8, value=int(_tin.school.get("sup", 0)), key=f"{cid}_cr_s3")}
    new_ = {"home_help": hh_, "childcare": cc_, "kids_under_6": k6_, "gifts_66": g66, "gifts_75": g75,
            "school": {k: v for k, v in sc_.items() if v}}
    t_ = _tin.model_copy(update=new_)
    R2 = itx.compute(client, t_)
    kinds_, cc2 = UI["cr_kinds"][lang], UI["cr_cols"][lang]
    st.dataframe(pd.DataFrame([{cc2[0]: _L[k], cc2[1]: kinds_[kind], cc2[2]: money(R2[k], lang)}
                               for k, kind in (("home", "c"), ("child", "c"), ("school", "r"), ("gifts", "r"))]),
                 hide_index=True, width="stretch", column_config={cc2[2]: st.column_config.TextColumn(alignment="right")})
    used_ = R2["home"] + R2["child"] + R2["niches_cut"]
    st.progress(min(used_ / N("niches_cap"), 1.0), text=UI["cr_cap"][lang].format(u=money(used_, lang)))
    ledger([(_L["after"], money(R2["after_decote"] - R2["foreign_credit"], lang), ""),
            ("− " + UI["cr_kinds"][lang]["r"], money(-R2["reductions"], lang), "sub"),
            ("− " + UI["cr_kinds"][lang]["c"], money(-R2["credits"], lang), "sub"),
            (_L["ir"], money(R2["ir_scale"], lang), "tot")])
    if st.button(UI["tx_save"][lang], key=f"{cid}_cr_save", icon=":material/save:"):
        tax_save(new_, "tax_credits")
    st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(
        f"[{SOURCES[k].source}]({SOURCES[k].url})" for k in ("home_help_credit", "childcare_credit", "school_reduction", "niches_cap")))

with TX_PAS:
    st.caption(UI["pas_help"][lang])
    W = itx.withholding(client)
    pk = UI["pas_kpi"][lang]
    kpi_cards([(pk[0], pct(W["household"], lang, 1), "", False), (pk[1], money(W["base"], lang), "", False),
               (pk[2], money(W["household"] * W["base"] / 12, lang), "", False)], cols=3)
    st.markdown(f'<div class="section">{UI["pas_ind_t"][lang]}</div>', unsafe_allow_html=True)
    if W["people"]:
        pc = UI["pas_ind_cols"][lang]
        st.dataframe(pd.DataFrame([{pc[0]: x["name"], pc[1]: money(x["income"], lang), pc[2]: pct(x["rate"], lang, 1),
                                    pc[3]: money(x["rate"] * x["income"] / 12, lang)} for x in W["people"]]),
                     hide_index=True, width="stretch", column_config={c_: st.column_config.TextColumn(alignment="right") for c_ in pc[1:]})
    else:
        st.caption(UI["pas_ind_none"][lang])
    if W.get("neutral"):
        st.markdown(f'<div class="section">{UI["pas_neu_t"][lang]}</div>', unsafe_allow_html=True)
        nc = UI["pas_neu_cols"][lang]
        st.dataframe(pd.DataFrame([{nc[0]: x["name"], nc[1]: money(x["month"], lang), nc[2]: pct(x["rate"], lang, 1),
                                    nc[3]: pct(x["household"], lang, 1),
                                    nc[4]: money(max(x["household"] - x["rate"], 0) * x["month"], lang)} for x in W["neutral"]]),
                     hide_index=True, width="stretch", column_config={c_: st.column_config.TextColumn(alignment="right") for c_ in nc[1:]})
    if avis and avis.revenus_source_etrangere:
        st.caption(UI["pas_foreign"][lang].format(c=_country(avis.pays_revenus_etrangers)))
    st.caption(UI["sources_lbl"][lang] + " : " + f'[{SOURCES["pas_neutral"].source}]({SOURCES["pas_neutral"].url})')

with T_ESTATE:
    st.caption(UI["est_intro"][lang])
    e1, e2 = st.columns(2)
    who = e1.radio(UI["est_who"][lang], range(len(people)), format_func=lambda i: people[i].name, horizontal=True,
                   key=f"{cid}_est_who")
    option = "quarter"
    _opts = est.options_for(client)
    if _opts:
        o = UI["est_opts"][lang]
        option = e2.radio(UI["est_option"][lang], _opts, format_func=lambda k: o[k], horizontal=len(_opts) < 3,
                          key=f"{cid}_est_opt{lang}{len(_opts)}", help=UI["est_opt_help"][lang])
    dutreil_on = False
    if profile.businesses:
        dutreil_on = st.toggle(UI["est_dutreil_sim"][lang], key=f"{cid}_est_dutreil")
    es = est.simulate(client, who, option, dutreil=dutreil_on)
    fam_txt = [UI["union_opts"][lang].get(profile.union or "single", "")]
    if children:
        fam_txt.append(f'{children} {UI["children"][lang] if lang == "de" else UI["children"][lang].lower()}')
    if profile.parents_alive is not None:
        fam_txt.append(UI["map_parents"][lang].format(n=profile.parents_alive).lower() if lang != "de"
                       else UI["map_parents"][lang].format(n=profile.parents_alive))
    if profile.siblings is not None:
        fam_txt.append(UI["map_siblings"][lang].format(n=profile.siblings).lower() if lang != "de"
                       else UI["map_siblings"][lang].format(n=profile.siblings))
    st.caption(UI["est_family_line"][lang].format(f=", ".join(fam_txt)))
    if es["partner_unprotected"]:
        st.warning(UI["est_unprotected"][lang], icon=":material/warning:")
    if not es["covered"]:
        st.info(UI["est_nobody" if es.get("nobody") else "est_not_covered"][lang])
    else:
        kpi_cards([(UI["est_estate"][lang], money(es["estate"], lang), UI["est_estate_sub"][lang], False),
                   (UI["est_av"][lang], money(es["av"], lang), UI["est_av_sub"][lang], False),
                   (UI["est_tax"][lang], money(es["total_tax"], lang),
                    UI["est_tax_sub"][lang].format(r=pct(es["tax_rate"], lang)), False),
                   (UI["liq_t"][lang], money(es.get("liquid", 0), lang),
                    UI["liq_short" if es.get("cash_short") else "liq_ok"][lang], bool(es.get("cash_short")))], cols=4)
        roles = UI["est_roles"][lang]

        def heir_name(h):
            if h["role"] == "child":
                return UI["est_child"][lang].format(n=h["who"])
            if h["role"] == "parent":
                return UI["est_parent"][lang].format(n=h["who"])
            if h["role"] == "sibling":
                return UI["est_sibling"][lang].format(n=h["who"])
            if h["role"] == "other_family":
                return UI["est_other"][lang]
            return f'{h["who"]} ({roles.get(h["role"], "")})'
        st.dataframe(pd.DataFrame([{
            UI["c_heir"][lang]: heir_name(h),
            UI["c_from_estate"][lang]: money(h["estate"], lang), UI["c_from_av"][lang]: money(h["av"], lang),
            UI["c_tax"][lang]: "-" if h["tax"] is None else money(h["tax"], lang)} for h in es["heirs"]]),
            hide_index=True, width="stretch",
            column_config={k: st.column_config.TextColumn(alignment="right")
                           for k in (UI["c_from_estate"][lang], UI["c_from_av"][lang], UI["c_tax"][lang])})
        notes = UI["est_notes"][lang]
        for n_ in es["notes"]:
            st.markdown(f"- {notes[n_].format(h=money(es.get('home_cut', 0), lang), p=money(es.get('prior', 0), lang), d=money(es.get('dutreil_cut', 0), lang))}")
        if children:
            res = N("reserve_children").get(min(children, 3), 0)
            st.caption(UI["est_note"][lang].format(r=pct(res, lang)) + (" " + UI["est_av_note"][lang] if es["av"] else ""))
        d2 = est.two_deaths(client, who)
        if len(d2) > 1:
            st.markdown(f'<div class="section">{UI["d2_t"][lang]}</div>', unsafe_allow_html=True)
            c_ = UI["d2_cols"][lang]
            o_ = UI["est_opts"][lang]
            st.dataframe(pd.DataFrame([{
                c_[0]: o_.get(r["option"], r["option"]) + (f' ({UI["d2_best"][lang]})' if r["best"] else ""),
                c_[1]: money(r["first"], lang), c_[2]: money(r["second"], lang), c_[3]: money(r["total"], lang)}
                for r in d2]), hide_index=True, width="stretch",
                column_config={k: st.column_config.TextColumn(alignment="right") for k in c_[1:]})
            st.caption(UI["d2_note"][lang])

    st.markdown(f'<div class="section">{UI["strat_t"][lang]}</div>', unsafe_allow_html=True)
    st.caption(UI["strat_intro"][lang])
    _ideas = strategy.ideas(client)
    if not _ideas:
        st.info(UI["strat_none"][lang])
    _MONEY = {"tax", "liquid", "per", "total", "value", "saving", "av", "worst"}
    for k_, idea in enumerate(_ideas):
        v = dict(idea["values"])
        fmt = {}
        for key_, val in v.items():
            if key_ == "bare":
                fmt[key_] = pct(val, lang)
            elif key_ == "best":
                fmt[key_] = UI["est_opts"][lang].get(val, val)
            elif key_ in _MONEY:
                fmt[key_] = money(val, lang)
            else:
                fmt[key_] = val
        fmt["b"] = UI["strat_blended"][lang] if v.get("blended") else ""
        fmt["used"] = UI["strat_used"][lang] if v.get("used") else ""
        title, why, watch = UI["strat"][lang][idea["key"]]
        with st.container(border=True, key=f"idea_{k_}"):
            st.markdown(f'<div class="ftitle">{title.format(**fmt)}</div>', unsafe_allow_html=True)
            w1, w2 = st.columns([3, 2], gap="large")
            w1.markdown(f"**{UI['strat_why'][lang]}**  \n{why.format(**fmt)}")
            w2.markdown(f"**{UI['strat_watch'][lang]}**  \n{watch.format(**fmt)}")
            refs = [f"[{SOURCES[x].source}]({SOURCES[x].url})" if SOURCES[x].url else SOURCES[x].source
                    for x in idea["sources"] if x in SOURCES]
            if refs:
                st.caption(UI["sources_lbl"][lang] + " : " + " · ".join(dict.fromkeys(refs)))
    st.caption(UI["news_rule"][lang])

# ---- FOLLOW-UP (second part of the Brief tab) --------------------------------
with T_FOLLOW:
    st.caption(UI["fu_help"][lang])
    items = followup.reminders(client, lang=lang)
    kinds = UI["fu_kinds"][lang]
    st.dataframe(pd.DataFrame([{UI["c_date"][lang]: date_txt(i["date"].isoformat(), lang), UI["c_what"][lang]: i["text"],
                                UI["c_type"][lang]: kinds[i["kind"]]} for i in items]), hide_index=True, width="stretch")
    fa, fb = st.columns([3, 2], gap="large")
    with fa:
        with st.form(f"{cid}_task_form", border=True, clear_on_submit=True):
            st.markdown(f"**{UI['fu_add'][lang]}**")
            t1, t2 = st.columns([2, 1])
            task = t1.text_input(UI["fu_task"][lang])
            from datetime import date as _d, timedelta as _td
            due = t2.date_input(UI["fu_due"][lang], _d.today() + _td(days=7), format="DD/MM/YYYY")
            if st.form_submit_button(UI["save"][lang], type="primary") and task:
                save_profile("actions", [a.model_dump() for a in profile.actions] + [{"text": task, "due": due.isoformat()}], "follow")
        if profile.actions:
            with st.expander(UI["fu_done_t"][lang]):
                for i, a in enumerate(profile.actions):
                    done = st.checkbox(f'{date_txt(a.due, lang)} · {a.text}', a.done, key=f"{cid}_task_{i}")
                    if done != a.done:
                        acts = [x.model_dump() for x in profile.actions]
                        acts[i]["done"] = done
                        save_profile("actions", acts, "follow")
    with fb:
        st.download_button(UI["fu_ics"][lang], followup.to_ics([i for i in items if i["kind"] != "done"], title),
                           f"rappels_{cid}.ics", "text/calendar", icon=":material/calendar_month:", width="stretch")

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

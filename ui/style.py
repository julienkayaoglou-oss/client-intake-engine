"""The look of the app: one CSS block for the whole page (white page, indigo frame and band, cool tints)."""
import streamlit as st

# Chart colours: one fixed colour per category (validated palette, colour-blind safe in this order).
PALETTE = ["#3d4fb8", "#d08a3c", "#1d93a6", "#c45f86", "#7656a8", "#7a9a2e", "#2f6db3", "#b8462f"]  # validated
# Avatar colours (background, letters), one per client in turn.
AV = [("#e6e9fc", "#3d4fb8"), ("#e3eefb", "#2a62a8"), ("#ece7fb", "#6a4fb0"), ("#e2f1f4", "#22708a"), ("#f3e6f3", "#8a4386")]

BASE_CSS = """<style>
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
"""

TOUCH_CSS = """<style>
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
"""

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


def apply():
    """Put the CSS in the page (call once, at the top of app.py)."""
    st.markdown(BASE_CSS, unsafe_allow_html=True)
    st.markdown(TOUCH_CSS, unsafe_allow_html=True)
    st.markdown(f"<style>{LOOK_CSS}</style>", unsafe_allow_html=True)

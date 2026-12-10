"""
THE DASHBOARD (Streamlit). Start it with:  streamlit run app.py

What the advisor does:
  1. Pick a client (or upload documents if the AI is switched on)
  2. Check the small client form on the left (age, nationality, work country...)
  3. Read the results: overview, flags, brief, checks, data, sources
"""
import json
import os
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from engine.countries import COUNTRIES, COUNTRY_CHOICES
from engine.report import brief_to_pdf
from engine.rules import marginal_rate, run_rules, total_cash
from engine.schema import AvisImpot, ClientFile, ClientProfile, Person, Statement
from engine.sources import SOURCES
from engine.validator import run_checks

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file on your computer
st.set_page_config(page_title="Client Intake Engine", page_icon="🏦", layout="wide")

ROOT = Path(__file__).parent
CLIENT_DIR = ROOT / "sample_data" / "clients"
GITHUB = "https://github.com/julienkayaoglou-oss/client-intake-engine"
CHART_BLUE = "#1b64be"  # one series per chart -> one colour (validated for contrast)

# The AI is switched ON only if an API key is set. Without a key (like the public demo),
# no AI is ever called, so it costs nothing.
AI_ON = bool(os.getenv("ANTHROPIC_API_KEY"))

st.markdown("""
<style>
.block-container {padding-top: 2rem;}
.hero h1 {font-size: 2.1rem; margin-bottom: 0; color: #0e3d7e;}
.hero p {color: #555; margin-top: .2rem;}
.gold-line {height: 3px; background: #b08d57; border: none; margin: .4rem 0 1rem 0; width: 120px;}
.person {background: #f3f5f9; border-radius: 10px; padding: .8rem 1rem; margin-bottom: .5rem;}
.person b {font-size: 1.05rem;}
.step {background: #f3f5f9; border-radius: 10px; padding: .9rem; height: 100%;}
.badge {display: inline-block; padding: 1px 8px; border-radius: 8px; font-size: .75rem; font-weight: 600;}
.badge-ai {background: #e7defc; color: #4a2fb0;}
.badge-py {background: #dcebfc; color: #0e3d7e;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def flag(code):
    """Country code -> flag emoji (FR -> 🇫🇷)."""
    if not code or len(code) != 2:
        return ""
    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in code.upper())


def country_name(code):
    if code == "FR":
        return "France"
    return COUNTRIES.get(code, {}).get("name", code or "-")


def load_sample(cid):
    return json.loads((CLIENT_DIR / cid / "client.json").read_text())


def eur(x):
    return f"€{x:,.0f}" if x is not None else "-"


ACCOUNT_LABELS = {"compte_courant": "Current account", "livret": "Savings accounts (livrets)",
                  "compte_titres": "Securities account", "pea": "PEA", "assurance_vie": "Assurance-vie",
                  "per": "PER (retirement)", "other": "Other"}
CLASS_LABELS = {"cash": "Cash", "fonds_euros": "Fonds euros (guaranteed)", "bond": "Bonds",
                "fund": "Funds / ETFs", "equity": "Single stocks", "other": "Other"}


def asset_tables(s: Statement):
    by_account, by_class = {}, {}
    for a in s.accounts:
        label = ACCOUNT_LABELS[a.account_type]
        by_account[label] = by_account.get(label, 0) + a.total_value
        if a.account_type in ("compte_courant", "livret"):
            by_class["Cash"] = by_class.get("Cash", 0) + a.total_value
            continue
        if a.cash_value:
            by_class["Cash"] = by_class.get("Cash", 0) + a.cash_value
        for p in a.positions:
            k = CLASS_LABELS[p.asset_class]
            by_class[k] = by_class.get(k, 0) + p.market_value
    return by_account, by_class


def bar_chart(data: dict, total: float, title: str):
    df = pd.DataFrame({"Category": list(data), "Value": list(data.values())})
    df["Share"] = df["Value"] / total
    df["Label"] = df.apply(lambda r: f"€{r.Value:,.0f}  ({r.Share:.0%})", axis=1)
    base = alt.Chart(df, title=alt.Title(title, anchor="start", fontSize=14)).encode(
        y=alt.Y("Category:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220, ticks=False, domain=False)),
        x=alt.X("Value:Q", title=None, axis=None, scale=alt.Scale(domain=[0, df["Value"].max() * 1.45])),
        tooltip=[alt.Tooltip("Category:N"), alt.Tooltip("Value:Q", format=",.0f", title="€"),
                 alt.Tooltip("Share:Q", format=".1%")],
    )
    bars = base.mark_bar(color=CHART_BLUE, cornerRadiusEnd=4, height=18)
    labels = base.mark_text(align="left", dx=6, color="#444").encode(text="Label:N")
    return (bars + labels).properties(height=40 * len(df) + 30).configure_view(stroke=None)


# ---------------------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------------------
st.markdown('<div class="hero"><h1>Client Intake Engine</h1>'
            '<p>From messy client documents to a one-page first meeting brief, for private banking in '
            'France and Luxembourg. Fictional demo data only.</p><div class="gold-line"></div></div>',
            unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SIDEBAR: choose a client + the client form
# ---------------------------------------------------------------------------
samples = {p.name: load_sample(p.name) for p in sorted(CLIENT_DIR.iterdir()) if p.is_dir()}
order = ["mercier", "durand", "martin"]
sample_ids = [c for c in order if c in samples] + [c for c in samples if c not in order]

with st.sidebar:
    st.header("1. Choose a client")
    options = sample_ids + (["upload"] if AI_ON else [])
    cid = st.radio("Client", options, label_visibility="collapsed",
                   format_func=lambda c: "📄 Upload my own documents" if c == "upload" else samples[c]["label"])
    if not AI_ON:
        st.caption("Public demo: the AI is switched off, so it costs nothing. "
                   "The 3 clients above are fictional.")

    base = samples[cid] if cid != "upload" else samples["mercier"]
    st.header("2. Client form")
    st.caption("Facts that are not on the documents. Try changing an age or a country.")
    people = []
    for i, d in enumerate(base["profile"]["people"]):
        with st.expander(f"👤 {d['name']}", expanded=True):
            name = st.text_input("Name", d["name"], key=f"{cid}n{i}")
            age = st.number_input("Age", 18, 110, d["age"], key=f"{cid}a{i}")
            nats = st.multiselect("Nationalities", COUNTRY_CHOICES, d["nationalities"], key=f"{cid}nat{i}",
                                  format_func=lambda c: f"{flag(c)} {country_name(c)}")
            res = st.selectbox("Country of residence", COUNTRY_CHOICES,
                               COUNTRY_CHOICES.index(d["country_of_residence"]), key=f"{cid}r{i}",
                               format_func=lambda c: f"{flag(c)} {country_name(c)}")
            work_choices = ["None"] + COUNTRY_CHOICES
            work = st.selectbox("Country of work", work_choices,
                                work_choices.index(d["country_of_work"] or "None"), key=f"{cid}w{i}",
                                format_func=lambda c: "Not working / retired" if c == "None"
                                else f"{flag(c)} {country_name(c)}")
            people.append(Person(name=name, age=age, nationalities=nats, country_of_residence=res,
                                 country_of_work=None if work == "None" else work))
    children = st.number_input("Children", 0, 15, base["profile"]["children"], key=f"{cid}kids")
    profile = ClientProfile(people=people, children=children)
    st.divider()
    st.markdown(f"[View the code on GitHub]({GITHUB})")

# ---------------------------------------------------------------------------
# DOCUMENTS -> DATA
# ---------------------------------------------------------------------------
if cid == "upload":
    st.subheader("Upload documents")
    c1, c2 = st.columns(2)
    avis_pdf = c1.file_uploader("Avis d'impôt (PDF)", type="pdf")
    statement_pdf = c2.file_uploader("Bank / portfolio statement (PDF)", type="pdf")
    st.caption("Use fictional documents only. Never upload real client data to a public website.")
    if st.button("Read the documents with AI", type="primary"):
        from engine.extractor import extract_avis, extract_statement
        from engine.pdf_reader import read_pdf_text
        with st.spinner("The AI is reading the documents..."):
            try:
                if avis_pdf:
                    st.session_state.avis = extract_avis(read_pdf_text(avis_pdf))
                if statement_pdf:
                    st.session_state.statement = extract_statement(read_pdf_text(statement_pdf))
            except Exception as e:  # show the problem in simple words, do not crash
                st.error(f"Could not read the documents: {e}")
    avis, statement = st.session_state.get("avis"), st.session_state.get("statement")
    if not avis or not statement:
        st.info("Upload both documents, then click the button.")
        st.stop()
else:
    avis = AvisImpot(**samples[cid]["avis"])
    statement = Statement(**samples[cid]["statement"])

client = ClientFile(profile=profile, avis=avis, statement=statement)
checks = run_checks(client)
flags = run_rules(client)
tmi = marginal_rate(avis.revenu_imposable, avis.nombre_parts) if avis.revenu_imposable else None
total = statement.grand_total
cash = total_cash(client)
stocks = [(p.name, p.market_value) for a in statement.accounts for p in a.positions if p.asset_class == "equity"]
top_stock = max(stocks, key=lambda x: x[1]) if stocks else None
per_room = (avis.plafond_per_declarant1 or 0) + (avis.plafond_per_declarant2 or 0)

# ---------------------------------------------------------------------------
# TABS
# ---------------------------------------------------------------------------
tabs = st.tabs(["🏠 Client overview", f"🚩 Advisor flags ({len(flags)})", "📝 Meeting brief",
                f"✅ Number checks ({sum(c.passed for c in checks)}/{len(checks)})", "📄 Documents & data",
                "📚 Sources", "⚙️ How it works"])

# ---- 1. OVERVIEW ----------------------------------------------------------
with tabs[0]:
    st.subheader("Household")
    cols = st.columns(len(people) + 1)
    for col, p in zip(cols, people):
        nat = " ".join(flag(c) for c in p.nationalities)
        work = f"works in {flag(p.country_of_work)} {country_name(p.country_of_work)}" if p.country_of_work \
            else "not working / retired"
        col.markdown(f'<div class="person"><b>{p.name}</b><br>{p.age} years old · {nat}<br>'
                     f'lives in {flag(p.country_of_residence)} {country_name(p.country_of_residence)}, {work}</div>',
                     unsafe_allow_html=True)
    family = "Couple" if avis.situation_famille == "marie_pacse" else "Single"
    cols[-1].markdown(f'<div class="person"><b>Family</b><br>{family}, {children} children<br>'
                      f'{avis.nombre_parts:g} tax parts</div>', unsafe_allow_html=True)

    st.subheader("Key numbers")
    k = st.columns(6)
    k[0].metric("Total assets", eur(total))
    k[1].metric("Taxable income 2025", eur(avis.revenu_imposable))
    k[2].metric("Marginal tax rate", f"{tmi:.0%}" if tmi is not None else "-",
                help="Rate on the last euro earned, from the 2026 French tax brackets. "
                     "Simplified: ignores the family quotient cap.")
    k[3].metric("Unused PER room", eur(per_room), help="From the 'plafond épargne retraite' box on the tax notice.")
    k[4].metric("Cash share", f"{cash / total:.0%}", help="Current account + savings accounts + cash in accounts.")
    k[5].metric("Largest single stock", f"{top_stock[1] / total:.0%}" if top_stock else "-",
                help=f"{top_stock[0]}: €{top_stock[1]:,.0f}" if top_stock else "No single stocks.")

    c1, c2 = st.columns(2)
    by_account, by_class = asset_tables(statement)
    c1.altair_chart(bar_chart(by_account, total, "Assets by type of account"), width="stretch")
    c2.altair_chart(bar_chart(by_class, total, "Assets by asset class"), width="stretch")

    st.subheader("Top topics for the first meeting")
    icons = {"high": "🔴", "medium": "🟠", "low": "🟢"}
    for f in flags[:3]:
        st.markdown(f"{icons[f.priority]} **{f.title}**: {f.reason}")
    if len(flags) > 3:
        st.caption(f"+ {len(flags) - 3} more in the Advisor flags tab.")

# ---- 2. FLAGS ---------------------------------------------------------------
with tabs[1]:
    st.caption("Fixed rules written in Python, no AI. Same client = same flags, every time. "
               "Each flag shows the client's numbers and the source of every threshold.")
    badge = {"high": ":red-background[**HIGH**]", "medium": ":orange-background[**MEDIUM**]",
             "low": ":green-background[**LOW**]"}
    for f in flags:
        with st.container(border=True):
            st.markdown(f"{badge[f.priority]} &nbsp; **{f.title}**")
            st.markdown(f"**Why this flag:** {f.reason}")
            st.markdown(f"**What to discuss:**  \n{f.talking_point}")
            refs = []
            for s in f.sources:
                if s in SOURCES:
                    n = SOURCES[s]
                    refs.append(f"[{n.source}]({n.url})" if n.url else f"{n.source} *({n.kind})*")
                else:
                    refs.append(f"[{s.split('/')[2]}]({s})")
            st.caption("Sources: " + " · ".join(dict.fromkeys(refs)))
    st.caption("Rules not triggered for this client are not shown. All 8 rules are listed in How it works.")

# ---- 3. BRIEF ---------------------------------------------------------------
with tabs[2]:
    brief = None
    if cid != "upload" and not AI_ON:
        st.info("Public demo: this is the brief the AI writes for this client, prepared in advance "
                "(AI is off on this website, so it costs nothing).")
        brief = (CLIENT_DIR / cid / "brief.md").read_text()
    else:
        language = st.radio("Language", ["English", "French"], horizontal=True)
        if st.button("Write the brief with AI", type="primary"):
            from engine.brief import write_brief
            with st.spinner("The AI is writing the brief..."):
                try:
                    st.session_state[f"brief_{cid}"] = write_brief(client, checks, flags, language)
                except Exception as e:
                    st.error(f"Could not write the brief: {e}")
        brief = st.session_state.get(f"brief_{cid}")
    if brief:
        d1, d2, _ = st.columns([1, 1, 3])
        d1.download_button("⬇️ Download PDF", brief_to_pdf(brief), f"brief_{cid}.pdf", "application/pdf",
                           type="primary")
        d2.download_button("⬇️ Download text", brief, f"brief_{cid}.md")
        with st.container(border=True):
            st.markdown(brief)

# ---- 4. CHECKS --------------------------------------------------------------
with tabs[3]:
    st.caption("The AI can misread a number. These checks redo the documents' own math, "
               "so a mistake is caught before it reaches the advisor.")
    for c in checks:
        (st.success if c.passed else st.error)(f"**{c.name}**  \n{c.detail}", icon="✅" if c.passed else "⚠️")

# ---- 5. DOCUMENTS & DATA ----------------------------------------------------
with tabs[4]:
    if cid != "upload":
        st.markdown("**The original documents** (fictional). This is what the AI reads:")
        b1, b2, _ = st.columns([1, 1, 2])
        b1.download_button("📄 Tax notice (PDF)", (CLIENT_DIR / cid / "avis_impot.pdf").read_bytes(),
                           f"avis_impot_{cid}.pdf", "application/pdf")
        b2.download_button("📄 Bank statement (PDF)", (CLIENT_DIR / cid / "statement.pdf").read_bytes(),
                           f"statement_{cid}.pdf", "application/pdf")
    st.markdown("**What the AI extracts** into fixed forms:")
    d1, d2 = st.columns(2)
    with d1:
        st.markdown("*Tax notice*")
        rows = [(k.replace("_", " "), v) for k, v in avis.model_dump().items() if v is not None]
        st.dataframe(pd.DataFrame(rows, columns=["Field", "Value"]).astype(str), hide_index=True, width="stretch")
    with d2:
        st.markdown("*Accounts and positions*")
        st.dataframe(pd.DataFrame([{"Account": a.account_name, "Position": p.name,
                                    "Class": CLASS_LABELS[p.asset_class], "Value €": p.market_value,
                                    "Cost €": p.cost_basis}
                                   for a in statement.accounts for p in a.positions] +
                                  [{"Account": a.account_name, "Position": "(cash)", "Class": "Cash",
                                    "Value €": a.total_value if not a.positions else a.cash_value, "Cost €": None}
                                   for a in statement.accounts if not a.positions or a.cash_value]),
                     hide_index=True, width="stretch")

# ---- 6. SOURCES -------------------------------------------------------------
with tabs[5]:
    st.caption("Every number the engine uses. **law** = fixed by law. **policy** = our own choice, "
               "which we must be able to explain. Numbers are changed in one file: engine/sources.py.")
    st.dataframe(pd.DataFrame([{"Value": str(n.value) if not isinstance(n.value, list) else "see brackets",
                                "Kind": n.kind, "Meaning": n.meaning, "Source": n.source, "Link": n.url or None,
                                "Checked": n.checked} for n in SOURCES.values()]),
                 hide_index=True, width="stretch", column_config={"Link": st.column_config.LinkColumn()})
    st.markdown("**2026 French income tax brackets** (2025 income, per tax part)")
    brackets = SOURCES["tax_brackets_2026"].value
    st.dataframe(pd.DataFrame([{"From (€)": f"{s:,}", "Up to (€)": f"{brackets[i + 1][0]:,}" if i + 1 < len(brackets)
                                else "and above", "Rate": f"{r:.0%}"} for i, (s, r) in enumerate(brackets)]),
                 hide_index=True)
    st.markdown("**Country table**")
    st.dataframe(pd.DataFrame([{"Country": f"{flag(c)} {v['name']}",
                                "Status": "✅ ready" if v["status"] == "ready" else "🔎 to research (phase 2)",
                                "Points": len(v.get("points", []))} for c, v in COUNTRIES.items()]),
                 hide_index=True)

# ---- 7. HOW IT WORKS --------------------------------------------------------
with tabs[6]:
    st.subheader("The problem")
    st.markdown("Before a first meeting, a junior banker reads the client's tax notice and bank statements, "
                "copies the numbers into Excel and writes notes for the advisor. It takes hours, and copy "
                "mistakes are common. This engine does it in about a minute, and shows its work.")
    st.subheader("The 5 steps")
    steps = [
        ("1. Read", "py", "Take the text out of the PDF (pdfplumber)."),
        ("2. Extract", "ai", "Claude fills fixed forms (strict JSON schema). It only reads, never decides."),
        ("3. Check", "py", f"Redo the documents' own math to catch AI mistakes. "
                           f"This client: {sum(c.passed for c in checks)}/{len(checks)} checks passed."),
        ("4. Flag", "py", f"8 fixed rules with sourced thresholds find the topics. This client: {len(flags)} flags."),
        ("5. Write", "ai", "Claude turns facts and flags into a one-page brief. No new numbers, no new advice."),
    ]
    cols = st.columns(5)
    for col, (title, kind, text) in zip(cols, steps):
        b = '<span class="badge badge-ai">AI</span>' if kind == "ai" else '<span class="badge badge-py">Python</span>'
        col.markdown(f'<div class="step"><b>{title}</b> {b}<br><br>{text}</div>', unsafe_allow_html=True)
    st.subheader("Why the advice is NOT done by AI")
    st.markdown("""
- **Same answer every time.** A rule gives the same flag for the same client. An AI can vary.
- **Explainable.** A bank must explain every recommendation to the client and to compliance. Each flag shows the client's numbers and the law or policy behind it.
- **Testable.** Each rule has automatic tests. If someone breaks a rule, a test fails.
- **Easy to update.** When a law changes, one number changes in one file, with its new source.

The AI is used only where it is strong: reading messy documents and writing clear text.
""")
    st.subheader("The 8 rules")
    st.dataframe(pd.DataFrame([
        ("Retirement plan (PER)", "Marginal rate ≥ 30% and unused PER room; only under 70", "law + policy"),
        ("Investment income at 31.4%", "> €2,000 of dividends, interest and gains at the flat tax", "law + policy"),
        ("High income surcharge", "RFR > €250k single / €500k couple", "law"),
        ("Too much in one company", "One stock > 10% of assets", "policy (UCITS 10% line)"),
        ("High cash balance", "Cash > 10% of assets", "policy"),
        ("Assurance-vie and age 70", "Client 60-69 (window closing) or 70+", "law + policy"),
        ("Open a PEA early", "French resident, shares in a normal account, no PEA", "law"),
        ("International client", "Citizen of, living in or working in another country", "country table"),
    ], columns=["Flag", "Fires when", "Based on"]), hide_index=True, width="stretch")
    st.subheader("Known limits")
    st.markdown("""
- Scanned PDFs (photos) need OCR, not added yet.
- The marginal rate ignores the family quotient cap (simplification).
- Sample documents are simplified fictional layouts, not real DGFiP forms.
- A tool to prepare a meeting, not investment advice. The advisor decides.
""")
    st.subheader("Built with")
    st.markdown(f"Python · Claude API (Anthropic) with structured outputs · pdfplumber · Pydantic · Streamlit · "
                f"Altair · ReportLab · pytest. [Code on GitHub]({GITHUB}).")

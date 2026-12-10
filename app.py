"""
THE DASHBOARD (Streamlit). Start it with:  streamlit run app.py

What the advisor does:
  1. Fill in the small client form on the left (age, nationality, work country...)
  2. Upload the tax notice and the bank statement (or use the sample client)
  3. Read the results in the tabs: data, checks, flags, brief, sources
"""
import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from engine.countries import COUNTRY_CHOICES
from engine.rules import run_rules
from engine.schema import AvisImpot, ClientFile, ClientProfile, Person, Statement
from engine.sources import SOURCES
from engine.validator import run_checks

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file on your computer
st.set_page_config(page_title="Client Intake Engine", layout="wide")
SAMPLE = json.loads((Path(__file__).parent / "sample_data" / "sample_client.json").read_text())
SAMPLE_BRIEF = (Path(__file__).parent / "sample_data" / "sample_brief.md").read_text()

# The AI is switched ON only if an API key is set. Without a key (like the public demo),
# no AI is ever called, so it costs nothing.
AI_ON = bool(os.getenv("ANTHROPIC_API_KEY"))

st.title("Client Intake Engine")
st.caption("France / Luxembourg private banking. Upload documents, get a first meeting brief. "
           "Demo with fictional data only.")

# ---------------------------------------------------------------------------
# LEFT SIDE: the client form (facts that are not on the documents)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("1. Client form")
    if AI_ON:
        use_sample = st.toggle("Use the sample client (no API key needed)", value=True)
    else:
        use_sample = True
        st.info("Public demo: AI is off (no cost). Showing the fictional sample client.")
    defaults = SAMPLE["profile"]["people"]
    people = []
    for i in range(2):
        d = defaults[i]
        with st.expander(f"Person {i + 1}", expanded=(i == 0)):
            if i == 1 and not st.checkbox("Add a second person", value=True, key="p2"):
                continue
            name = st.text_input("Name", d["name"], key=f"n{i}")
            age = st.number_input("Age", 18, 110, d["age"], key=f"a{i}")
            nats = st.multiselect("Nationalities", COUNTRY_CHOICES, d["nationalities"], key=f"nat{i}")
            res = st.selectbox("Country of residence", COUNTRY_CHOICES,
                               COUNTRY_CHOICES.index(d["country_of_residence"]), key=f"r{i}")
            work = st.selectbox("Country of work", COUNTRY_CHOICES,
                                COUNTRY_CHOICES.index(d["country_of_work"]), key=f"w{i}")
            people.append(Person(name=name, age=age, nationalities=nats,
                                 country_of_residence=res, country_of_work=work))
    children = st.number_input("Children", 0, 15, SAMPLE["profile"]["children"])
    profile = ClientProfile(people=people, children=children)

# ---------------------------------------------------------------------------
# STEP 1 + 2: get the data (sample, or read PDFs with the AI)
# ---------------------------------------------------------------------------
st.header("2. Documents")
avis, statement = None, None
if use_sample:
    st.info("Sample client: Hélène and Thomas Mercier (fictional). Their documents: "
            "a fake tax notice and a fake bank statement.")
    data_dir = Path(__file__).parent / "sample_data"
    with open(data_dir / "sample_avis_impot.pdf", "rb") as f1, open(data_dir / "sample_statement.pdf", "rb") as f2:
        c1, c2 = st.columns(2)
        c1.download_button("See the sample tax notice (PDF)", f1.read(), "sample_avis_impot.pdf")
        c2.download_button("See the sample statement (PDF)", f2.read(), "sample_statement.pdf")
    avis = AvisImpot(**SAMPLE["avis"])
    statement = Statement(**SAMPLE["statement"])
else:
    col1, col2 = st.columns(2)
    avis_pdf = col1.file_uploader("Avis d'impôt (PDF)", type="pdf")
    statement_pdf = col2.file_uploader("Bank / portfolio statement (PDF)", type="pdf")
    if st.button("Read the documents with AI", type="primary"):
        from engine.extractor import extract_avis, extract_statement
        from engine.pdf_reader import read_pdf_text
        with st.spinner("Reading the documents..."):
            try:
                if avis_pdf:
                    st.session_state.avis = extract_avis(read_pdf_text(avis_pdf))
                if statement_pdf:
                    st.session_state.statement = extract_statement(read_pdf_text(statement_pdf))
            except Exception as e:  # show the problem in simple words, do not crash
                st.error(f"Could not read the documents: {e}")
    avis = st.session_state.get("avis")
    statement = st.session_state.get("statement")

if not avis and not statement:
    st.stop()

client = ClientFile(profile=profile, avis=avis, statement=statement)
checks = run_checks(client)
flags = run_rules(client)

# ---------------------------------------------------------------------------
# RESULTS
# ---------------------------------------------------------------------------
st.header("3. Results")
passed = sum(c.passed for c in checks)
m1, m2, m3 = st.columns(3)
m1.metric("Total assets", f"€{statement.grand_total:,.0f}" if statement else "-")
m2.metric("Number checks passed", f"{passed} / {len(checks)}")
m3.metric("Topics for the advisor", len(flags))

tab_data, tab_checks, tab_flags, tab_brief, tab_sources = st.tabs(
    ["Extracted data", "Number checks", "Advisor flags", "Meeting brief", "Sources"])

with tab_data:
    if avis:
        st.subheader("Tax notice")
        st.json(avis.model_dump())
    if statement:
        st.subheader("Accounts")
        st.dataframe([{"Account": a.account_name, "Type": a.account_type, "Owner": a.owner,
                       "Value (€)": a.total_value} for a in statement.accounts], width='stretch')
        st.dataframe([{"Account": a.account_name, "Position": p.name, "Class": p.asset_class,
                       "Value (€)": p.market_value, "Cost (€)": p.cost_basis}
                      for a in statement.accounts for p in a.positions], width='stretch')

with tab_checks:
    st.caption("The AI can misread a number. These checks redo the document's own math.")
    for c in checks:
        (st.success if c.passed else st.error)(f"**{c.name}**  \n{c.detail}")

with tab_flags:
    st.caption("Fixed rules, no AI. Same client = same flags, every time.")
    icons = {"high": "🔴", "medium": "🟠", "low": "🟢"}
    for f in flags:
        with st.expander(f"{icons[f.priority]} {f.title}", expanded=True):
            st.markdown(f"**Why:** {f.reason}")
            st.markdown(f"**Talking point:** {f.talking_point}")
            refs = [f"{SOURCES[s].source}" if s in SOURCES else s for s in f.sources]
            st.caption("Sources: " + " | ".join(refs))

with tab_brief:
    if not AI_ON:
        st.caption("Public demo: AI is off. Below is an example of the brief the AI writes for the sample client "
                   "(prepared in advance).")
        st.markdown(SAMPLE_BRIEF)
    else:
        language = st.radio("Language", ["English", "French"], horizontal=True)
        if st.button("Write the brief with AI", type="primary"):
            from engine.brief import write_brief
            with st.spinner("Writing..."):
                try:
                    st.session_state.brief = write_brief(client, checks, flags, language)
                except Exception as e:
                    st.error(f"Could not write the brief: {e}")
        if "brief" in st.session_state:
            st.markdown(st.session_state.brief)
            st.download_button("Download brief (.md)", st.session_state.brief, "first_meeting_brief.md")

with tab_sources:
    st.caption("Every number the engine uses. 'law' = fixed by law. 'policy' = our own choice. "
               "Change a number in engine/sources.py.")
    st.dataframe([{"Key": k, "Value": str(n.value), "Kind": n.kind, "Meaning": n.meaning,
                   "Source": n.source, "Link": n.url, "Checked": n.checked}
                  for k, n in SOURCES.items()], width='stretch',
                 column_config={"Link": st.column_config.LinkColumn()})

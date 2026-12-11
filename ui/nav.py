"""Navigation and the client list kept in the browser session: pages, client numbers, guided tour."""
import json
from pathlib import Path

import streamlit as st

from engine.schema import ClientFile
from engine.ui_text import SAMPLE_LABELS, UI

ROOT = Path(__file__).resolve().parent.parent
CLIENT_DIR = ROOT / "sample_data" / "clients"
SAMPLE_ORDER = ["mercier", "durand", "martin"]
GITHUB = "https://github.com/julienkayaoglou-oss/client-intake-engine"
FIRST_NO = 100241  # client numbers start here (fictional)


def set_mode(mode, pick=None):
    """Navigation: which page to show (home, view, add, compare, about) and which client."""
    st.session_state.mode = mode
    st.session_state.pick = pick


# Guided tour: (client, tab) for each step. Texts are in UI["tour"].
# Guided tour: every tab and every sub-tab, in screen order. (client, tab to open, tab label key, sub-tab label).
# Sub-tab label: None, a UI key, or (UI key, index) for a list of labels. Texts: UI["tour"], one per step.
TOUR = [("mercier", "overview", "t_overview", None), ("mercier", "flags", "t_flags", None),
        ("mercier", "bilan", "t_bilan", None),
        ("mercier", "tax_step", "t_tax", ("tx_t", 0)), ("mercier", "tax_rent", "t_tax", ("tx_t", 1)),
        ("mercier", "tax_work", "t_tax", ("tx_t", 2)), ("mercier", "tax_family", "t_tax", ("tx_t", 3)),
        ("mercier", "tax_credits", "t_tax", ("tx_t", 4)), ("mercier", "tax_pas", "t_tax", ("tx_t", 5)),
        ("mercier", "pf_now", "t_portfolio", ("pf_tabs", 0)), ("mercier", "track", "t_portfolio", ("pf_tabs", 1)),
        ("mercier", "map", "t_know", "t_map"), ("mercier", "kyc", "t_know", "t_kyc"),
        ("mercier", "profile", "t_know", "t_profile"),
        ("mercier", "news", "t_news", None), ("mercier", "sim", "t_sim", None),
        ("durand", "estate", "t_estate", None),
        ("durand", "brief", "t_brief2", "t_brief"), ("durand", "follow", "t_brief2", "fu_t"),
        ("durand", "file_docs", "t_file", "t_docs"), ("durand", "file_checks", "t_file", "t_checks"),
        ("durand", "file_update", "t_file", "t_update")]


def tour_crumb(i, lang):
    """'Impôt › Revenus fonciers': where this step of the tour is, with the same words as the tabs."""
    _, _, main, sub = TOUR[i]
    out = UI[main][lang]
    if isinstance(sub, tuple):
        out += " › " + UI[sub[0]][lang][sub[1]]
    elif sub:
        out += " › " + UI[sub][lang]
    return out


def tour_go(i=None):
    """Start, move or end the guided tour. i = step index, None = end."""
    if i is None or not 0 <= i < len(TOUR):
        st.session_state.pop("tour", None)
        return
    who, tab = TOUR[i][:2]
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

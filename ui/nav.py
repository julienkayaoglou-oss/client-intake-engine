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

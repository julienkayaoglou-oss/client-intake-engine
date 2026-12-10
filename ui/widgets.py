"""Small display helpers shared by every page: country badges, donut charts, number cards, news cards..."""
import unicodedata

import altair as alt
import pandas as pd
import streamlit as st

from engine.i18n import money, pct
from engine.news import GROUPS as NEWS_GROUPS, STATUS as NEWS_STATUS, source_info
from engine.schema import Statement
from engine.ui_text import STEPS, UI
from ui.style import PALETTE

ACCOUNT_ORDER = ["compte_courant", "livret", "compte_titres", "pea", "assurance_vie", "per", "other"]
CLASS_ORDER = ["cash", "fonds_euros", "bond", "fund", "equity", "other"]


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
    lang = st.session_state.get("lang") or "en"
    watch = {"en": "To watch", "fr": "À surveiller", "de": "Im Blick behalten"}[lang]
    html = "".join(f'<div class="kpi{" warn" if w else ""}"><div class="ic"></div><div class="l">{lbl}</div><div class="v{" long" if len(str(v)) > 13 else ""}">{v}</div>'
                   f'<div class="s">{sub}</div>'
                   + (f'<div class="att"><span class="dot"></span>{watch}</div>' if w else "") + '</div>'
                   for lbl, v, sub, w in items)
    style = f' style="grid-template-columns:repeat({cols},minmax(0,1fr))"' if cols else ""
    st.markdown(f'<div class="kpis"{style}>{html}</div>', unsafe_allow_html=True)


def render_steps(lang):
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


def ledger(rows):
    """rows: (label, amount text, style) with style "", "sub" or "tot" -> a small aligned table."""
    body = "".join(f'<tr class="{k}"><td>{lbl}</td><td class="a">{v}</td></tr>' for lbl, v, k in rows)
    st.markdown(f'<table class="ledger">{body}</table>', unsafe_allow_html=True)


def dec(x, lang, d=2):
    s = f"{x:,.{d}f}"
    return s.replace(",", " ").replace(".", ",") if lang == "fr" else (
        s.replace(",", "X").replace(".", ",").replace("X", ".") if lang == "de" else s)

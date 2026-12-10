"""The pages that do not need a selected client: How it works, Home, Add a client, Compare clients."""
import json

import altair as alt
import pandas as pd
import streamlit as st

from engine import kyc as kycmod, suitability as suit, wealth
from engine.countries import COUNTRIES
from engine.i18n import country, money, pct, t
from engine.news import GROUPS as NEWS_GROUPS, NEWS, relevant as relevant_news, source_info
from engine.rules import marginal_rate, run_rules, total_cash
from engine.schema import ClientFile
from engine.sources import SOURCES
from engine.ui_text import CLASS_LABELS, HOW, RULES_TABLE, UI
from ui.forms import avis_form, people_inputs, statement_form
from ui.nav import GITHUB, add_client, label_of, no_of, set_mode, tour_go
from ui.style import AV, PALETTE
from ui.widgets import CLASS_ORDER, asset_split, date_txt, initials, render_steps



def about(lang):
    st.title(UI["about_title"][lang])
    a_how, a_src = st.tabs([UI["t_how"][lang], UI["t_sources"][lang]])
    with a_how:
        h = HOW[lang]
        st.subheader(h["problem_t"])
        st.markdown(h["problem"])
        st.subheader(h["steps_t"])
        render_steps(lang)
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


def home(lang):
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


def add(lang, ai_unlocked):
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


def compare(lang):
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

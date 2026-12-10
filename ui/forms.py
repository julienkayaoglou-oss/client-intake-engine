"""Forms to type a client by hand: the people, the tax notice and the bank statement."""
import pandas as pd
import streamlit as st

from engine.countries import COUNTRY_CHOICES
from engine.i18n import country, money
from engine.portfolio import MARKETS, SECTORS
from engine.schema import Account, AvisImpot, Position, Statement
from engine.ui_text import ACCOUNT_LABELS, AVIS_FIELDS, CLASS_LABELS, SITUATIONS, UI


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

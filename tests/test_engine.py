"""
Automatic tests. Run with:  pytest
Each test builds a client, runs the engine, and checks the answer is what we expect.
If someone changes a rule by mistake, a test turns red.
"""
import json
from pathlib import Path

from engine.rules import marginal_rate, run_rules
from engine.schema import ClientFile
from engine.validator import run_checks

CLIENTS = Path(__file__).parent.parent / "sample_data" / "clients"


def load(cid):
    d = json.loads((CLIENTS / cid / "client.json").read_text())
    d.pop("label")
    return d


SAMPLE = load("mercier")


def client(**changes) -> ClientFile:
    data = json.loads(json.dumps(SAMPLE))  # fresh copy
    for path, value in changes.items():
        target = data
        keys = path.split("__")
        for k in keys[:-1]:
            target = target[int(k)] if k.isdigit() else target[k]
        last = keys[-1]
        target[int(last) if last.isdigit() else last] = value
    return ClientFile(**data)


def flag_ids(c):
    return {f.rule_id for f in run_rules(c)}


def test_sample_checks_all_pass():
    assert all(ch.passed for ch in run_checks(client()))


def test_sample_flags():
    assert flag_ids(client()) == {"per", "wrappers", "concentration", "cash", "open_pea", "international", "kyc"}


def test_marginal_rate():
    assert marginal_rate(140_000, 3) == 0.30     # 46,667 per part -> 30%
    assert marginal_rate(20_000, 1) == 0.11
    assert marginal_rate(200_000, 1) == 0.45


def test_wrong_number_is_caught():
    c = client(avis__revenu_imposable=145_000)  # AI misread 140,000 as 145,000
    assert not all(ch.passed for ch in run_checks(c))


def test_high_income_couple():
    assert "high_income" in flag_ids(client(avis__revenu_fiscal_reference=600_000))
    assert "high_income" not in flag_ids(client(avis__revenu_fiscal_reference=400_000))


def test_assurance_vie_over_70():
    c = client(profile__people__0__age=72)
    assert "assurance_vie_70" in flag_ids(c)


def test_assurance_vie_window_closing():
    assert "assurance_vie_70" in flag_ids(client(profile__people__0__age=63))


def test_no_pea_flag_for_non_resident():
    c = client(profile__people__0__country_of_residence="LU", profile__people__1__country_of_residence="LU")
    assert "open_pea" not in flag_ids(c)


def test_unknown_country_is_marked_for_manual_check():
    c = client(profile__people__1__nationalities=["FR", "CH"])
    intl = [f for f in run_rules(c) if f.rule_id == "international"][0]
    assert "not studied yet" in intl.talking_point


def test_durand_flags():
    c = ClientFile(**load("durand"))
    assert flag_ids(c) == {"high_income", "concentration", "international", "wrappers", "assurance_vie_70", "pep",
                           "ifi", "suitability"}
    assert "per" not in flag_ids(c)  # both are 70+, PER payments no longer deductible


def test_martin_flags():
    assert flag_ids(ClientFile(**load("martin"))) == {"per", "international", "cash", "open_pea", "kyc"}


def test_all_samples_pass_checks():
    for cid in ("mercier", "durand", "martin"):
        assert all(ch.passed for ch in run_checks(ClientFile(**load(cid))))


# ---------------- simulations and portfolio ----------------
from engine.portfolio import positions_table
from engine.simulate import flat_vs_scale, income_tax, per_simulation, portfolio_what_if


def test_income_tax_brackets():
    # 1 part, €40,000: (29,579-11,600) x 11% + (40,000-29,579) x 30% = 1,977.69 + 3,126.30
    assert income_tax(40_000, 1) == 5104
    assert income_tax(10_000, 1) == 0


def test_per_saving_matches_marginal_rate():
    c = ClientFile(**load("martin"))
    r = per_simulation(c, 1000)
    assert r["saving"] == 300  # 30% bracket
    assert r["real_cost"] == 700


def test_per_not_possible_after_70():
    c = ClientFile(**load("durand"))
    assert per_simulation(c, 1000)["saving"] == 0


def test_flat_tax_wins_at_high_rate():
    c = ClientFile(**load("durand"))
    assert flat_vs_scale(c, 10_000, 0, 0)["best"] == "flat"


def test_selling_stock_removes_concentration_flag():
    c = ClientFile(**load("durand"))
    new, info = portfolio_what_if(c, 0, "assurance_vie", 0.6)
    assert info["tax"] > 0
    assert "concentration" not in {f.rule_id for f in run_rules(new)}


def test_portfolio_lookup():
    c = ClientFile(**load("mercier"))
    apple = [r for r in positions_table(c.statement) if r["name"].startswith("Apple")][0]
    assert (apple["sector"], apple["market"], apple["exchange"]) == ("tech", "US", "Nasdaq")


def test_news_sources_trusted_and_matching():
    from engine.news import NEWS, relevant, source_info
    for item in NEWS:
        assert item["sources"]
        for u in item["sources"]:
            source_info(u)  # raises if the source is not in the trusted list
        for lang in ("en", "fr", "de"):
            assert item["title"][lang] and item["text"][lang] and item["discuss"][lang]
    ids = {n["id"] for n in relevant(ClientFile(**load("mercier")))}
    assert {"aapl_eu", "tte_enerparc", "lu_class_u"} <= ids and "mc_dividend" not in ids
    ids = {n["id"] for n in relevant(ClientFile(**load("durand")))}
    assert {"mc_dividend", "fr_pensions"} <= ids and "lu_class_u" not in ids


def test_family_simulations():
    from engine import simulate as s
    # 2 children = +1 part; capped saving: never more than 1,807 per extra half-part
    full = s.income_tax(300_000, 2)
    capped = s.income_tax_qf(300_000, 2, 2)
    assert capped == round(full - 2 * 1_807) or capped >= full
    assert capped >= s.income_tax(300_000, 3)
    assert s.child_half_parts(3) == 2.0
    # Same income for both: marriage changes nothing; different incomes: it saves tax
    assert s.marriage_pacs(40_000, 40_000)["saving"] == 0
    assert s.marriage_pacs(80_000, 10_000)["saving"] > 0


def test_gifts():
    from engine import simulate as s
    g = s.charity_gifts(1_000, 0, 100_000, 10_000)
    assert g["reduction"] == 660 and g["real_cost"] == 340
    g = s.charity_gifts(0, 3_000, 100_000, 10_000)        # 2,000 at 75% + 1,000 at 66%
    assert g["reduction"] == 1_500 + 660
    g = s.charity_gifts(30_000, 0, 50_000, 50_000)        # only 20% of income counts this year
    assert g["carry"] == 20_000
    # 100,000 per parent per child is free; 150,000 from one parent: 50,000 taxed
    assert s.gift_to_children(200_000, 1, 2)["tax"] == 0
    assert s.gift_to_children(150_000, 1, 1)["tax"] == round(403.6 + 403.7 + 573.45 + 34_068 * 0.2)


# ---------------------------------------------------------------------------
# Private banker tools: balance sheet, IFI, investor profile, inheritance, fees, retirement, follow-up
# ---------------------------------------------------------------------------
def test_ifi():
    from engine.wealth import ifi
    c = ClientFile(**load("durand"))
    r = ifi(c)
    # 1.4 M main home x 70% + 520 k + 300 k = 1.8 M, no loans
    assert r["net"] == 1_800_000 and r["due"]
    assert r["tax"] == round(500_000 * 0.005 + 500_000 * 0.007)
    # decote zone: 1.35 M taxable -> 17,500 - 1.25% x 1.35 M = 625 off
    c.profile.real_estate = [c.profile.real_estate[1].model_copy(update={"value": 1_350_000})]
    r = ifi(c)
    assert r["tax"] == round(500_000 * 0.005 + 50_000 * 0.007 - (17_500 - 0.0125 * 1_350_000))
    c.profile.real_estate = []
    assert not ifi(c)["due"]


def test_budget_and_debt_ratio():
    from engine.wealth import budget_view
    c = ClientFile(**load("mercier"))
    b = budget_view(c)
    assert b["loans"] == 3_050 and b["saving"] == 11_900 - 5_600 - 3_050 and b["ratio_ok"]


def test_investor_profile_most_prudent_answer_wins():
    from engine.schema import RiskAnswers
    from engine.suitability import profile
    bold = RiskAnswers(horizon=3, knowledge=3, experience=3, reaction=3, loss=3, objective=3)
    assert profile(bold)["level"] == 5
    short_horizon = bold.model_copy(update={"horizon": 0})
    p = profile(short_horizon)
    assert p["level"] == 1 and p["limited_by"] == ["horizon"]


def test_durand_portfolio_too_risky_for_profile():
    from engine.suitability import adequacy, profile
    c = ClientFile(**load("durand"))
    p = profile(c.profile.risk)
    assert p["level"] == 2
    assert not adequacy(c, p["max_sri"])["fits"]


def test_inheritance_children_and_assurance_vie():
    from engine.estate import av_tax_990i, child_tax, simulate, usufruct_share
    assert child_tax(100_000) == 0
    assert av_tax_990i(152_500) == 0 and round(av_tax_990i(252_500)) == 20_000
    assert usufruct_share(70) == 0.4 and usufruct_share(71) == 0.3
    c = ClientFile(**load("durand"))
    c.profile.dernier_vivant = False         # legal choice only
    r = simulate(c, 0, "quarter")
    spouse, kids = r["heirs"][0], r["heirs"][1:]
    assert spouse["tax"] == 0 and len(kids) == 3
    assert abs(spouse["estate"] - r["estate"] / 4) < 1
    u = simulate(c, 0, "usufruct")       # Monique is 70: usufruct worth 40%
    assert abs(u["heirs"][0]["estate"] - r["estate"] * 0.4) < 1


def test_pacs_without_will_partner_gets_nothing():
    from engine.estate import simulate
    from engine.rules import run_rules
    c = ClientFile(**load("mercier"))
    c.profile.union = "pacs"
    r = simulate(c, 0)
    assert r["partner_unprotected"]
    assert all(h["role"] == "child" or h["estate"] == 0 for h in r["heirs"])
    assert "partner" in {f.rule_id for f in run_rules(c)}


def test_fees_and_retirement():
    from engine.fees import fees
    from engine.retirement import project
    f = fees(ClientFile(**load("mercier")))
    assert f["per_year"] > 0 and 0 < f["avg"] < 0.02 and f["cost_10y"] > f["per_year"] * 10
    rich = project(50, 64, 2_000_000, 0, 3_000, 4_000)
    poor = project(50, 64, 10_000, 0, 1_000, 4_000)
    assert rich["ok"] and not poor["ok"] and poor["runs_out"] > 64


def test_followup_dates_and_calendar():
    from datetime import date
    from engine.followup import reminders, to_ics
    c = ClientFile(**load("mercier"))
    items = reminders(c, date(2026, 12, 10))
    texts = " ".join(i["text"] for i in items)
    assert "PER" in texts and any(i["kind"] == "task" for i in items)
    assert to_ics(items, "Mercier").count(b"BEGIN:VEVENT") == len(items)


def test_kyc_file_complete_and_pep():
    from engine.kyc import check
    m = check(ClientFile(**load("mercier")))
    assert m["missing"] == [("origin", "proof", "")] and "Hélène Mercier" in m["us"]
    d = check(ClientFile(**load("durand")))
    assert d["score"] == 1.0 and d["enhanced"]
    assert "pep" in flag_ids(ClientFile(**load("durand")))


def test_kyc_expired_id_is_high_priority():
    c = ClientFile(**load("mercier"))
    c.profile.people[0].kyc.id_expiry = "2020-01-01"
    f = [f for f in run_rules(c) if f.rule_id == "kyc"][0]
    assert f.priority == "high"


def test_full_questionnaire_test_overrides_self_assessment():
    from engine.schema import ProductKnow, RiskAnswers
    from engine.suitability import profile
    r = RiskAnswers(products=[ProductKnow(family="structured", knows=True), ProductKnow(family="shares", knows=True,
                    invested=True, years=1)], quiz=[False, True, False, False, True, False],
                    horizon=3, reaction=3, choice=3, loss=3, objective=3)
    p = profile(r)
    assert p["knowledge"]["k"] == 1                 # says "complex products", fails the test
    assert "know_test" in p["contradictions"]
    assert p["level"] == 3 and p["limited_by"] == ["knowledge"]
    assert profile(r, cushion_ok=False)["level"] == 3


def test_inheritance_no_children_parents_and_siblings():
    from engine.estate import simulate
    s = simulate(ClientFile(**load("martin")))
    roles = [h["role"] for h in s["heirs"]]
    assert roles == ["parent", "parent", "sibling"]
    assert [round(h["estate"] / s["estate"], 2) for h in s["heirs"]] == [0.25, 0.25, 0.5]
    assert s["heirs"][2]["tax"] == round((s["estate"] / 2 - 15_932) * 0.35)


def test_inheritance_married_no_children_with_parents():
    from engine.estate import simulate
    c = ClientFile(**load("mercier"))
    c.profile.children = 0
    c.profile.parents_alive = 1
    s = simulate(c)
    assert [h["role"] for h in s["heirs"]] == ["marriage", "parent"]
    assert round(s["heirs"][0]["estate"] / s["estate"], 2) == 0.75


def test_inheritance_blended_family_and_dernier_vivant():
    from engine.estate import options_for, simulate
    c = ClientFile(**load("mercier"))
    c.profile.children_other_union = 1
    assert options_for(c) == []                       # only 1/4, no usufruct choice
    assert simulate(c, 0, "usufruct")["heirs"][0]["estate"] == simulate(c, 0)["estate"] * 0.25
    c.profile.dernier_vivant = True
    assert options_for(c) == ["dv_free", "dv_mix", "dv_usufruct"]
    assert simulate(c, 0, "dv_free")["heirs"][0]["estate"] == simulate(c)["estate"] / 3   # 2 children -> 1/3


def test_inheritance_past_gifts_and_main_home():
    from engine.estate import ligne_directe_tax, simulate
    assert ligne_directe_tax(100_000, prior=100_000) > ligne_directe_tax(100_000)    # allowance already used
    d = simulate(ClientFile(**load("durand")), 0, "dv_usufruct")
    assert "recall" in d["notes"] and "home_cut" in d["notes"]
    assert d["home_cut"] == 0.2 * 700_000


def test_personal_map_and_texts():
    from engine.ui_text import UI
    from engine.worldmap import dot
    for lang in ("en", "fr", "de"):
        ui = {k: UI[k][lang] for k in UI if k.startswith("map_")}
        ui.update(union_opts=UI["union_opts"][lang], regime_opts=UI["regime_opts"][lang])
        for cid in ("mercier", "durand", "martin"):
            g = dot(ClientFile(**load(cid)), lang, ui, UI["re_kinds"][lang], {})
            assert g.startswith("digraph") and g.count("{") == g.count("}")
        assert set(UI["est_notes"][lang]) == set(UI["est_notes"]["en"])
        assert set(UI["pro_contra"][lang]) == set(UI["pro_contra"]["en"])
        assert set(UI["kyc_items"][lang]) == set(UI["kyc_items"]["en"])


def test_interactive_map_has_every_asset_and_link():
    from engine.ui_text import UI
    from engine.worldmap import graph, html
    for lang in ("en", "fr", "de"):
        ui = {k: UI[k][lang] for k in UI if k.startswith("map_")}
        ui.update(union_opts=UI["union_opts"][lang], regime_opts=UI["regime_opts"][lang])
        for cid in ("mercier", "durand", "martin"):
            c = ClientFile(**load(cid))
            g = graph(c, lang, ui, UI["re_kinds"][lang], {}, UI["kyc_job_opts"][lang])
            ids = {n["id"] for n in g["nodes"]}
            assert all(l["a"] in ids and l["b"] in ids for l in g["links"])
            assert len([n for n in g["nodes"] if n["col"] == "assets"]) == (
                len(c.statement.accounts) + len(c.profile.real_estate) + len(c.profile.businesses))
            page = html(g, {"hint": "h", "family": "f", "fin": "a", "re": "r", "biz": "b", "loans": "l",
                            "cols": UI["map_cols"][lang]})
            assert "__" not in page.split("<script>")[1].split("const STY")[0]
        assert set(UI["strat"][lang]) == set(UI["strat"]["en"])


def test_job_status_in_kyc_and_unstable_income_cushion():
    from engine import kyc, wealth
    c = ClientFile(**load("martin"))  # Léa: fixed-term contract (CDD)
    assert wealth.unstable_income(c) and wealth.cushion_months(c) == 6
    m = ClientFile(**load("mercier"))
    assert wealth.cushion_months(m) == 3
    m.profile.people[0].kyc.job_status = None
    assert any(k == "job_status" for _, k, _ in kyc.check(m)["missing"])
    m.profile.people[0].kyc.job_status = "company_owner"
    assert any(k == "company" for _, k, _ in kyc.check(m)["missing"])


def test_questionnaire_failed_family_test_is_flagged():
    from engine import suitability as suit
    d = ClientFile(**load("durand"))  # one wrong answer on funds
    k = suit.knowledge(d.profile.risk)
    assert k["failed"] and "family_test" in suit.contradictions(d.profile.risk)


def test_dutreil_av_after_70_and_two_deaths():
    from engine import estate as est
    d = ClientFile(**load("durand"))
    d.profile.dernier_vivant = False
    base = est.simulate(d, 0)
    pact = est.simulate(d, 0, dutreil=True)
    assert pact["total_tax"] < base["total_tax"] and "dutreil" in pact["notes"]
    assert "av70" in base["notes"]
    rows = est.two_deaths(ClientFile(**load("mercier")), 0)
    assert sum(r["best"] for r in rows) == 1
    best = next(r for r in rows if r["best"])
    assert all(best["total"] <= r["total"] for r in rows)


def test_structuring_ideas_follow_the_situation():
    from engine.strategy import ideas
    keys = lambda cid: {i["key"] for i in ideas(ClientFile(**load(cid)))}
    durand, lea = keys("durand"), keys("martin")
    assert {"dutreil", "holding", "sci", "donation_partage", "av_after_70"} <= durand
    assert "single_av" in lea and "sci" not in lea and "dutreil" not in lea


def test_income_tax_formula_matches_scale():
    from engine import incometax as it
    for rni, n in ((30_000, 1), (100_000, 2), (147_000, 3), (400_000, 2.5)):
        f = it.formula(rni, n)
        assert abs(f["tax"] - it.tax_for(rni, n)) < 0.01
    assert it.marginal(100_000, 2) == 0.30  # course example: Tom, married, 100,000 €


def test_income_tax_cap_decote_and_parts():
    from engine import incometax as it
    c = ClientFile(**load("mercier"))
    r = it.compute(c)
    assert r["n"] == 3 and r["capped"]  # high income: the children's half-part is capped
    assert abs(r["after_qf"] - (r["without_qf"] - 1_807 * 2)) < 1
    assert r["foreign_credit"] > 0 and r["total"] > 0
    lea = ClientFile(**load("martin"))
    lea.profile.tax.single_parent = True
    lea.profile.children = 1
    lea.profile.tax.dependants = 1
    assert it.parts_detail(lea)["total"] == 2.0  # 1 + 0.5 child + 0.5 parent living alone
    small = it.compute_simple(20_000, 1)
    assert small < it.tax_for(20_000, 1)  # décote


def test_rent_micro_or_real_and_deficit():
    from engine import incometax as it
    c = ClientFile(**load("mercier"))
    cmp_ = it.rent_compare(c, c.profile.tax)
    assert cmp_["micro_ok"] and cmp_["best"] == "real"
    t = c.profile.tax.model_copy(update={"rent_works": 25_000})
    r = it.rent_result(c, t, "real")
    assert r["global_cut"] == 10_700 and r["carry"] > 0
    t2 = t.model_copy(update={"rent_gross": 20_000})
    assert not it.rent_compare(c, t2)["micro_ok"]


def test_real_costs_km_scale_and_adult_child():
    from engine import incometax as it
    assert round(it.km_costs(14_400, 5, False)) == round(14_400 * 0.357 + 1_395)
    assert it.km_costs(3_000, 9, False) == it.km_costs(3_000, 7, False)  # capped at 7 CV
    c = ClientFile(**load("mercier"))
    assert it.work_compare(c, c.profile.tax)["saving"] > 0
    o = it.adult_child_options(c, c.profile.tax, 0)
    assert o["can_attach"] and set(o["options"]) == {"attach", "allowance", "none"}
    assert o["options"][o["best"]]["total"] == min(v["total"] for v in o["options"].values())


def test_credits_cap_and_withholding():
    from engine import incometax as it
    d = ClientFile(**load("durand"))
    d.profile.tax.home_help = 100_000
    r = it.compute(d)
    assert r["home"] + r["child"] - r["niches_cut"] <= 10_000
    w = it.withholding(ClientFile(**load("mercier")))
    assert 0 < w["household"] < 0.45 and w["neutral"][0]["rate"] == 0.138


def test_track_record_splits_dividends_and_tax(monkeypatch):
    from engine import market as mkt, track
    from engine.schema import Purchase
    monkeypatch.setattr(mkt, "FAKE", True)
    p = Purchase(symbol="NVDA", name="Nvidia", date="2011-03-14", quantity=15)
    r = track.line(p)
    assert r["found"] and r["factor"] == 40 and r["shares_now"] == 600  # 4:1 in 2021, 10:1 in 2024
    assert abs(r["cost"] - 15 * r["paid"] * r["fx0"]) < 0.01
    assert abs(r["value"] - 600 * r["price_now"] * r["fx1"]) < 0.01
    assert r["tax"]["rate"] == 0.314 and r["cagr"] > 0
    pea = track.line(Purchase(symbol="MC.PA", date="2015-06-01", quantity=20, wrapper="pea"))
    assert pea["tax"]["rate"] in (0.0, 0.186)  # PEA over 5 years: social charges only
    manual = track.line(Purchase(symbol="DANGOTE", date="2020-01-02", quantity=100, price=10, current_price=25,
                                 currency="EUR"))
    assert manual["found"] and manual["cost"] == 1000 and manual["value"] == 2500
    b = track.basket([p, pea_p := Purchase(symbol="AAPL", date="2012-09-20", quantity=10)], "cac40")
    assert b["bench"]["ok"] and b["total"]["cost"] > 0
    assert abs(track.annual(1.0, 1) - 1.0) < 1e-9 and abs(track.annual(3.0, 2) - 1.0) < 1e-9

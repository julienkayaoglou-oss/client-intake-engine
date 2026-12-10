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
    assert flag_ids(client()) == {"per", "wrappers", "concentration", "cash", "open_pea", "international"}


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
    assert flag_ids(c) == {"high_income", "concentration", "international", "wrappers", "assurance_vie_70",
                           "ifi", "suitability"}
    assert "per" not in flag_ids(c)  # both are 70+, PER payments no longer deductible


def test_martin_flags():
    assert flag_ids(ClientFile(**load("martin"))) == {"per", "international", "cash", "open_pea"}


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

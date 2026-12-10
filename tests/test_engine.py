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

SAMPLE = json.loads((Path(__file__).parent.parent / "sample_data" / "sample_client.json").read_text())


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
    assert "not researched yet" in intl.talking_point

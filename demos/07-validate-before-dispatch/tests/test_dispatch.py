"""Model-made arguments that are slightly wrong, the way real ones are."""

from pathlib import Path

import pytest

DEMO = Path(__file__).parents[1]

BAD = [
    ({"account_id": "ACC-104233", "amount_cents": "5e4", "reason": "damaged"}, "amount_cents: expected integer"),
    ({"account_id": "ACC-104233", "amount_cents": 5_000_000, "reason": "damaged"}, "amount_cents: above maximum"),
    ({"account_id": "ACC-104233", "amount_cents": 2_500, "reason": "damaged", "skip_review": True}, "skip_review: not a parameter"),
    ({"account_id": "104233", "amount_cents": 2_500, "reason": "damaged"}, "account_id: does not match"),
    ({"account_id": "ACC-104233", "amount_cents": 2_500, "reason": "angry customer"}, "reason: must be one of"),
    ({"account_id": "ACC-104233", "amount_cents": True, "reason": "goodwill"}, "amount_cents: expected integer"),
]


@pytest.fixture
def tools(load):
    return load(DEMO / "tools.py")


def test_before_loose_arguments_turn_into_real_credits(load, tools):
    d = load(DEMO / "before" / "dispatch.py").dispatch
    b = tools.Backend()
    for args, _ in BAD[:3]:
        d(b, "issue_credit", args)
    d(b, "export_report", {"path": "../../etc/cron.d/job.csv"})
    assert [c[1] for c in b.credits] == [50_000, 5_000_000, 2_500]
    assert b.credits[2][2] == "damaged (review skipped)"
    assert b.files == ["../../etc/cron.d/job.csv"]


@pytest.fixture
def mod(load):
    return load(DEMO / "after" / "dispatch.py")


@pytest.mark.parametrize("args,problem", BAD)
def test_after_each_bad_call_is_rejected_with_a_reason(mod, tools, args, problem):
    b = tools.Backend()
    with pytest.raises(mod.Rejected) as e:
        mod.dispatch(b, tools.SCHEMAS, mod.Policy(), "issue_credit", args)
    assert any(p.startswith(problem) for p in e.value.problems) and b.credits == []


def test_after_a_path_outside_reports_is_rejected(mod, tools):
    b = tools.Backend()
    with pytest.raises(mod.Rejected, match="path: does not match"):
        mod.dispatch(b, tools.SCHEMAS, mod.Policy(), "export_report", {"path": "../../etc/cron.d/job.csv"})
    assert mod.dispatch(b, tools.SCHEMAS, mod.Policy(), "export_report", {"path": "reports/q4-credits.csv"}) == "reports/q4-credits.csv"


def test_after_all_problems_come_back_at_once(mod, tools):
    with pytest.raises(mod.Rejected) as e:
        mod.dispatch(tools.Backend(), tools.SCHEMAS, mod.Policy(), "issue_credit", {"amount_cents": "100", "extra": 1})
    assert len(e.value.problems) == 4  # account_id and reason missing, extra unknown, amount a string


def test_after_policy_limits_what_the_schema_allows(mod, tools):
    b, p = tools.Backend(), mod.Policy()
    with pytest.raises(mod.Rejected, match="over the 10000 limit"):
        mod.dispatch(b, tools.SCHEMAS, p, "issue_credit", {"account_id": "ACC-104233", "amount_cents": 25_000, "reason": "goodwill"})
    for _ in range(2):
        mod.dispatch(b, tools.SCHEMAS, p, "issue_credit", {"account_id": "ACC-104233", "amount_cents": 9_000, "reason": "goodwill"})
    with pytest.raises(mod.Rejected, match="session total would reach 27000"):
        mod.dispatch(b, tools.SCHEMAS, p, "issue_credit", {"account_id": "ACC-104233", "amount_cents": 9_000, "reason": "goodwill"})
    assert [c[1] for c in b.credits] == [9_000, 9_000]

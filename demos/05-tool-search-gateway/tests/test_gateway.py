from pathlib import Path

import pytest

DEMO = Path(__file__).parents[1]

TASKS = {  # what the user asked -> the tool that does it
    "issue a refund for the customer's last invoice in stripe": "stripe.create_refund",
    "who is on-call in pagerduty right now": "pagerduty.list_on-call_shift",
    "open a pull request on github for this branch": "github.create_pull_request",
    "post a message in the slack channel": "slack.create_message",
    "find the jira ticket about login": "jira.search_ticket",
    "archive the old drive folder": "drive.archive_folder",
    "list lambda functions in aws": "aws.list_lambda_function",
    "update the deal stage in hubspot": "hubspot.update_deal",
}


@pytest.fixture
def catalog(load):
    return load(DEMO / "catalog.py").build()


def test_before_every_definition_is_in_every_request(load, catalog):
    ctx = load(DEMO / "before" / "context.py")
    loaded = ctx.tools_in_context(catalog, "refund an invoice")
    assert len(loaded) == 441
    assert ctx.tokens(loaded) > 65_000


@pytest.fixture
def gw(load, catalog):
    return load(DEMO / "after" / "gateway.py").Gateway(catalog, always_loaded=["slack.create_message"])


def test_after_the_context_holds_three_tools(gw):
    loaded = gw.tools_in_context()
    assert [t["name"] for t in loaded] == ["search_tools", "call_tool", "slack.create_message"]


def test_after_context_plus_one_search_is_under_two_percent_of_before(load, catalog, gw):
    tokens = load(DEMO / "after" / "gateway.py").tokens
    before = tokens(catalog)
    after = tokens(gw.tools_in_context()) + tokens(gw.search("issue a refund for the customer's last invoice in stripe"))
    assert after / before < 0.02


@pytest.mark.parametrize("ask,tool", TASKS.items())
def test_after_search_finds_the_right_tool_in_the_top_five(gw, ask, tool):
    assert tool in [t["name"] for t in gw.search(ask)]


def test_after_only_searched_tools_can_be_called(gw):
    with pytest.raises(PermissionError, match="not returned by search_tools"):
        gw.call("aws.delete_iam_role", {"id": "admin"}, dispatch=lambda n, a: "done")
    gw.search("delete an iam role in aws")
    assert gw.call("aws.delete_iam_role", {"id": "admin"}, dispatch=lambda n, a: "done") == "done"

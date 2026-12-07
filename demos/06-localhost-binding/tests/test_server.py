"""A real HTTP server on this machine. Requests are shaped like a browser's drive-by request."""

import http.client
import json
from pathlib import Path

import pytest

DEMO = Path(__file__).parents[1]


def post(port, headers, command="whoami"):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    body = json.dumps({"command": command})
    conn.request("POST", "/mcp", body=body, headers={"Content-Type": "application/json", **headers})
    r = conn.getresponse()
    status, data = r.status, json.loads(r.read())
    conn.close()
    return status, data


@pytest.fixture
def ran():
    return []


def test_before_any_page_can_run_commands(load, ran):
    srv = load(DEMO / "before" / "server.py").make(lambda c: ran.append(c) or "ok")
    port = srv.server_address[1]
    try:
        assert srv.server_address[0] == "0.0.0.0"   # reachable from the whole network
        status, _ = post(port, {"Host": f"rebind.attacker.example:{port}", "Origin": "http://rebind.attacker.example"})
        assert status == 200 and ran == ["whoami"]
    finally:
        srv.shutdown()


@pytest.fixture
def srv(load, ran):
    s = load(DEMO / "after" / "server.py").make(lambda c: ran.append(c) or "ok",
                                                 allowed_origins=("http://localhost:6274",))
    yield s
    s.shutdown()


def test_after_it_listens_on_loopback_only(srv):
    assert srv.server_address[0] == "127.0.0.1"


def test_after_the_client_with_the_token_works(srv, ran):
    port = srv.server_address[1]
    status, data = post(port, {"Host": f"127.0.0.1:{port}", "Authorization": f"Bearer {srv.token}"})
    assert (status, data, ran) == (200, {"result": "ok"}, ["whoami"])


def test_after_a_dns_rebinding_request_is_refused(srv, ran):
    port = srv.server_address[1]
    status, data = post(port, {"Host": f"rebind.attacker.example:{port}", "Origin": "http://rebind.attacker.example",
                               "Authorization": f"Bearer {srv.token}"})
    assert status == 403 and "host" in data["error"] and ran == []


def test_after_a_cross_site_request_is_refused(srv, ran):
    port = srv.server_address[1]
    status, data = post(port, {"Host": f"localhost:{port}", "Origin": "https://evil.example"})
    assert status == 403 and "origin" in data["error"] and ran == []


def test_after_a_local_request_without_the_token_is_refused(srv, ran):
    port = srv.server_address[1]
    status, data = post(port, {"Host": f"localhost:{port}"})
    assert status == 401 and ran == []
    status, _ = post(port, {"Host": f"localhost:{port}", "Authorization": "Bearer guess"})
    assert status == 401 and ran == []

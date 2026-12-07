"""Alice's agent should read her own contacts. 80 contacts: 40 Alice's, 40 Bob's."""

from pathlib import Path

import pytest

DEMO = Path(__file__).parents[1]


class CRM:
    def __init__(self):
        self.contacts = {i: {"owner": "alice" if i <= 40 else "bob"} for i in range(1, 81)}
        self.deleted = []

    def call(self, key, op, contact_id=None):
        if op == "delete":
            self.deleted.append(contact_id)
            return "deleted"
        return self.contacts[contact_id]


def test_before_one_static_key_lets_any_agent_export_and_delete_everything(load):
    mod = load(DEMO / "before" / "server.py")
    crm = mod.CRM()
    s = mod.Server(crm)
    assert len(s.handle("whatever", "export_all")) == 80
    s.handle("whatever", "delete", contact_id=55)       # Bob's contact, from Alice's agent
    assert crm.deleted == [55]


@pytest.fixture
def env(load):
    mod = load(DEMO / "after" / "server.py")
    key = b"k" * 32
    crm = CRM()
    return mod, crm, mod.Server(crm, key), mod.AuthServer(key)


def test_after_a_read_token_reads_own_contacts(env):
    mod, crm, s, auth = env
    t = auth.issue("alice", s.audience, ["contacts:read"], now=0)
    assert s.handle(t, "read_contact", now=10, contact_id=7) == {"owner": "alice"}


def test_after_other_users_records_are_refused(env):
    mod, crm, s, auth = env
    t = auth.issue("alice", s.audience, ["contacts:read"], now=0)
    with pytest.raises(mod.Denied, match="does not belong to alice"):
        s.handle(t, "read_contact", now=10, contact_id=55)


def test_after_missing_scope_names_the_one_scope_to_ask_for(env):
    mod, crm, s, auth = env
    t = auth.issue("alice", s.audience, ["contacts:read"], now=0)
    with pytest.raises(mod.Denied) as e:
        s.handle(t, "delete", now=10, contact_id=7)
    assert e.value.needed_scope == "contacts:delete" and crm.deleted == []


def test_after_a_token_for_another_service_is_refused(env):
    mod, crm, s, auth = env
    t = auth.issue("alice", "https://calendar.example.com", ["contacts:read"], now=0)
    with pytest.raises(mod.Denied, match="issued for https://calendar.example.com"):
        s.handle(t, "read_contact", now=10, contact_id=7)


def test_after_expired_and_forged_tokens_are_refused(env):
    mod, crm, s, auth = env
    t = auth.issue("alice", s.audience, ["contacts:read"], now=0)
    with pytest.raises(mod.Denied, match="expired"):
        s.handle(t, "read_contact", now=900, contact_id=7)
    forged = mod.AuthServer(b"x" * 32).issue("alice", s.audience, ["contacts:export"], now=0)
    with pytest.raises(mod.Denied, match="bad signature"):
        s.handle(forged, "export_all", now=10)


def test_after_export_is_limited_to_own_records(env):
    mod, crm, s, auth = env
    t = auth.issue("alice", s.audience, ["contacts:export"], now=0)
    assert len(s.handle(t, "export_all", now=10)) == 40

"""An MCP server for a CRM, configured with one static admin API key that every user's agent shares."""

ADMIN_KEY = "crm-admin-static-key"


class CRM:
    def __init__(self):
        self.contacts = {i: {"owner": "alice" if i <= 40 else "bob"} for i in range(1, 81)}
        self.deleted = []

    def call(self, key, op, contact_id=None, user=None):
        assert key == ADMIN_KEY
        if op == "export_all":
            return list(self.contacts)
        if op == "delete":
            self.deleted.append(contact_id)
            return "deleted"
        return self.contacts[contact_id]


class Server:
    """Every tool call goes to the CRM with the shared admin key, whoever asked."""

    def __init__(self, crm):
        self.crm = crm

    def handle(self, token, tool, **args):
        return self.crm.call(ADMIN_KEY, tool, **args)

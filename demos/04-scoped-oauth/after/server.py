"""Per-user, per-server, scoped tokens, checked on every call.

An authorization server issues short-lived tokens for one user, one audience (this MCP server) and a
small set of scopes. The MCP server:
- rejects tokens issued for another audience (no token passthrough);
- rejects expired and forged tokens;
- maps each tool to the scope it needs and refuses tools the token does not cover;
- acts only on the user's own records;
- answers an insufficient scope with the one scope needed, so the client can ask for just that
  (step-up), never the whole catalog.
"""

import base64
import hashlib
import hmac
import json

TOOL_SCOPES = {"read_contact": "contacts:read", "update_contact": "contacts:write",
               "delete": "contacts:delete", "export_all": "contacts:export"}


class Denied(Exception):
    def __init__(self, msg, needed_scope=None):
        super().__init__(msg)
        self.needed_scope = needed_scope


class AuthServer:
    def __init__(self, key: bytes):
        self.key = key

    def issue(self, user, audience, scopes, now, ttl=900):
        claims = json.dumps({"sub": user, "aud": audience, "scope": sorted(scopes), "exp": now + ttl}).encode()
        sig = hmac.new(self.key, claims, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(claims).decode() + "." + base64.urlsafe_b64encode(sig).decode()


class Server:
    audience = "https://crm-mcp.example.com"

    def __init__(self, crm, key: bytes):
        self.crm, self.key = crm, key

    def _claims(self, token, now):
        try:
            body, sig = (base64.urlsafe_b64decode(p) for p in token.split("."))
        except Exception:
            raise Denied("malformed token")
        if not hmac.compare_digest(sig, hmac.new(self.key, body, hashlib.sha256).digest()):
            raise Denied("bad signature")
        c = json.loads(body)
        if c["aud"] != self.audience:
            raise Denied(f"token was issued for {c['aud']}, not this server")
        if now >= c["exp"]:
            raise Denied("token expired")
        return c

    def handle(self, token, tool, now, **args):
        c = self._claims(token, now)
        need = TOOL_SCOPES[tool]
        if need not in c["scope"]:
            raise Denied(f"{tool} needs {need}", needed_scope=need)
        if "contact_id" in args and self.crm.contacts[args["contact_id"]]["owner"] != c["sub"]:
            raise Denied(f"contact {args['contact_id']} does not belong to {c['sub']}")
        if tool == "export_all":
            return [i for i, row in self.crm.contacts.items() if row["owner"] == c["sub"]]
        return self.crm.call(None, tool, **args)

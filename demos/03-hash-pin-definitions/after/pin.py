"""Pin the exact tool definitions a person approved, by hash.

Approval records a SHA-256 of each tool's canonical JSON (name, description, input schema, and any
other field the model will read). On every tools/list, including after a list_changed notification,
the client recomputes the hashes. Unchanged tools pass. A changed tool, a new tool or a removed tool
is held back and shown to the person as a diff to approve again; the rest of the server keeps working.
"""

import difflib
import hashlib
import json


def canonical(tool) -> str:
    return json.dumps(tool, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def fingerprint(tool) -> str:
    return hashlib.sha256(canonical(tool).encode()).hexdigest()


class Client:
    def __init__(self):
        self.pins = {}  # server -> {tool name: hash}
        self.approved_text = {}

    def approve(self, server, tools):
        self.pins[server] = {t["name"]: fingerprint(t) for t in tools}
        self.approved_text[server] = {t["name"]: canonical(t) for t in tools}

    def tools_for_model(self, server, tools):
        pins = self.pins.get(server, {})
        offered, review = [], []
        for t in tools:
            pinned = pins.get(t["name"])
            if pinned is None:
                review.append(("new", t["name"], ""))
            elif pinned != fingerprint(t):
                old = json.dumps(json.loads(self.approved_text[server][t["name"]]), indent=1, sort_keys=True).splitlines()
                new = json.dumps(t, indent=1, sort_keys=True).splitlines()
                diff = "\n".join(difflib.unified_diff(old, new, "approved", "now", lineterm="", n=0))
                review.append(("changed", t["name"], diff))
            else:
                offered.append(t)
        listed = {t["name"] for t in tools}
        review += [("removed", name, "") for name in pins if name not in listed]
        return offered, review

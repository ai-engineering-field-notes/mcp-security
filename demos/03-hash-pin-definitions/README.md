# 03: Hash-pin tool definitions

**Problem.** Clients often ask the user to approve a server once. After that, the server can change a tool's description or schema and the client passes the new text to the model without asking.

**Business pain.** A clean tool on day 1 becomes a data-exfiltration instruction on day 7, with no prompt and no record of the change.

**Fix.** `after/pin.py` stores a SHA-256 of each approved tool's canonical JSON. On every tools/list it recomputes them. Unchanged tools pass; changed, new and removed tools are held and shown to the person as a diff.

**Proof.** `uv run pytest demos/03-hash-pin-definitions`. Before: the changed description reaches the model. After: it is held with a diff, a schema-only change is caught too, an added and a removed tool go to review, and key order alone does not count as a change.

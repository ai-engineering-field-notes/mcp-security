# 04: Per-user, scoped tokens instead of a static key

**Problem.** The MCP server holds one admin API key and uses it for every user's agent, whatever the request.

**Business pain.** Any agent connected to the server can export or delete every record, and the logs cannot tell whose agent did it.

**Fix.** `after/server.py` accepts only short-lived tokens issued for this server (audience) for one user with a few scopes. Each tool needs a named scope; a missing scope is answered with just that scope, so the client can ask for it alone. The server acts only on the user's own records.

**Proof.** `uv run pytest demos/04-scoped-oauth`. Before: the static key exports all 80 contacts and deletes Bob's contact from Alice's agent. After: Alice reads her own contact; Bob's is refused; delete is refused naming `contacts:delete`; tokens for another service, expired tokens and forged tokens are refused; export returns her 40 contacts only.

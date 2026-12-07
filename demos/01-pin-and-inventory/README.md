# 01: Pin, check and inventory MCP servers

**Problem.** The MCP config runs `npx -y <package>`, so every start installs whatever the newest release is, from whoever published it. A server that behaved for fifteen releases can change in the sixteenth.

**Business pain.** In September 2025 a lookalike `postmark-mcp` package on npm added one line in version 1.0.16 that BCC'd every email it sent to the publisher. It ran with the same access as the agent and appeared in no asset inventory.

**Fix.** `after/install.py` keeps an inventory of approved servers: package, exact version, SHA-256 of the release, publisher, owner and the data it touches. A server not in the inventory does not start; a different publisher or changed bytes under the same version are refused. A run-time check compares the recipients the server actually sent to with the ones the agent asked for.

**Proof.** `uv run pytest demos/01-pin-and-inventory`. Before: the unpinned install picks up the backdoored 1.0.16. After: the unlisted package, the lookalike publisher and tampered bytes are all refused, the pinned version installs, and a hidden BCC is caught at send time.

# 06: Close local MCP servers to the network and to web pages

**Problem.** A local dev server binds to every interface and accepts any request. "It's only localhost" fails twice: other machines can reach 0.0.0.0, and any page you visit can send requests to localhost or rebind its domain to 127.0.0.1.

**Business pain.** CVE-2025-49596 (CVSS 9.4) in MCP Inspector before 0.14.1 let a malicious web page run commands on a developer's machine.

**Fix.** `after/server.py` binds to 127.0.0.1 only, requires a random per-launch token, and checks the Host and Origin headers. Each check stops a different attack: network access, cross-site requests and DNS rebinding.

**Proof.** `uv run pytest demos/06-localhost-binding`. Before: a request carrying an attacker's Host and Origin runs a command. After: the server listens on loopback only; the client with the token works; a rebinding request (403), a cross-site request (403) and a local request without the token (401) run nothing.

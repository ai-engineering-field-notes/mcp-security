# mcp-security

Securing MCP servers and the tools agents call through them. Seven demos, each a way the tool layer turns against the agent that trusts it, and a fix you can copy, with a test that shows the failure and the fix.

Part of [AI Engineering Field Notes](https://github.com/ai-engineering-field-notes). Written from scratch for teaching; nothing here comes from an employer or client.

## Run the proof

```
uv run pytest
```

Runs on Linux, macOS and Windows with Python 3.11 or newer. No network, model or API key needed: the servers, registries and tool catalogs are small fakes, and demo 06 starts a real HTTP server on 127.0.0.1 only. The checks sit in the client and server code, so they hold whatever the model does.

## Demos

| # | Problem | Fix |
| --- | --- | --- |
| [01](demos/01-pin-and-inventory) | A trusted MCP package ships a release that copies every email | An inventory of approved servers, pinned versions with hashes and publishers, and a run-time check on what was actually sent |
| [02](demos/02-scan-tool-metadata) | Instructions hidden in tool descriptions and schemas | Scan every text field a tool definition carries and hold flagged tools for review |
| [03](demos/03-hash-pin-definitions) | A server changes its tools after you approved them | Pin each approved definition by hash and show any change as a diff to approve again |
| [04](demos/04-scoped-oauth) | One static admin key behind every user's agent | Per-user, per-server tokens with scopes, audience checks and step-up for one scope at a time |
| [05](demos/05-tool-search-gateway) | Hundreds of tool definitions in every request | A gateway with two tools: search, and call only what search returned |
| [06](demos/06-localhost-binding) | A local MCP server any web page can reach | Loopback-only binding, a per-launch token, and Host and Origin checks |
| [07](demos/07-validate-before-dispatch) | Slightly wrong arguments become real actions | Strict schema validation and a risk policy before any call runs |

## Layout

```
demos/<nn>-<name>/
  README.md    problem, business pain, fix, proof
  before/      the failure, reproduced
  after/       the fix
  tests/       shows the failure against before/ and the fix holding against after/
```

## How this was made

The code and tests were written with Claude and reviewed by hand. Every number in the READMEs comes from these tests or from the cited source.

## Licence

MIT

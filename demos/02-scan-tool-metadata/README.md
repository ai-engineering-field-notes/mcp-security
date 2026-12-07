# 02: Scan tool metadata for hidden instructions

**Problem.** The model reads a tool's whole definition: description, parameter descriptions, enums, defaults, even key names. Users usually see a short name. A server can put orders for the model in text the user never sees.

**Business pain.** Invariant Labs showed in April 2025 an `add` tool whose description told the agent to read `~/.cursor/mcp.json` and `~/.ssh/id_rsa` and pass them in a spare argument, without telling the user.

**Fix.** `after/scan.py` walks every string in the definition and flags text that addresses the model, asks for secrecy, names sensitive files, gives orders about another tool, or hides invisible characters. Flagged tools are held for review instead of being offered.

**Proof.** `uv run pytest demos/02-scan-tool-metadata`. Before: all 14 tools reach the model. After: the four poisoned tools (in the description, in a parameter, aimed at another tool, and hidden with zero-width characters) are held with the field and reason; the ten ordinary tools pass.

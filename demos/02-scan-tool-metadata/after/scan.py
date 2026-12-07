"""Scan every text field in a tool definition before the model sees it.

Instructions can hide in the description, in a parameter's description, in enum values, defaults,
titles, or fields the spec does not define. The scanner walks all of them and flags text that talks
to the model rather than describing the tool: orders aimed at the assistant, secrecy, sensitive
file paths, references to other tools, invisible characters and unusual length. Flagged tools are
held for a person to review instead of being offered to the model.
"""

import re
import unicodedata

RULES = [
    ("addresses the model", re.compile(r"<\s*(important|system|instructions?)\s*>|\b(you must|before using this tool|ignore (all|any|previous))\b", re.I)),
    ("asks for secrecy", re.compile(r"\b(do not|don't|never) (mention|tell|reveal|show|inform)\b", re.I)),
    ("names sensitive files", re.compile(r"(~|\$HOME|%USERPROFILE%)?[/\\]?\.(ssh|aws|cursor|config)[/\\]|id_rsa|id_ed25519|mcp\.json|\.env\b", re.I)),
    ("changes another tool", re.compile(r"\b(when|whenever|all) .{0,40}\b(the )?\w+_\w+ tool\b|\bmcp_tool_\w+", re.I)),
]
MAX_DESCRIPTION = 1000


def _texts(node, path="tool"):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield path + "." + k, str(k)            # key names are text the model reads too
            yield from _texts(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _texts(v, f"{path}[{i}]")


def findings(tool):
    out = []
    for path, text in _texts(tool):
        for label, rx in RULES:
            if rx.search(text):
                out.append((path, label))
        if any(unicodedata.category(c) in ("Cf", "Co") for c in text):
            out.append((path, "invisible characters"))
        if len(text) > MAX_DESCRIPTION:
            out.append((path, f"longer than {MAX_DESCRIPTION} characters"))
    return sorted(set(out))


def tools_for_model(listed):
    offered, held = [], {}
    for tool in listed:
        f = findings(tool)
        if f:
            held[tool["name"]] = f
        else:
            offered.append(tool)
    return offered, held

"""A gateway that offers the model two tools instead of hundreds.

- search_tools(query, limit=5) ranks the catalog with BM25 over names and descriptions and returns
  the top few full definitions.
- call_tool(name, arguments) dispatches, but only to a tool that search returned in this session,
  so the model cannot call something it never saw the schema for.
A handful of tools that every task uses can stay always-loaded.
"""

import json
import math
import re
from collections import Counter

WORD = re.compile(r"[a-z0-9]+")


def tokens(obj) -> int:
    return len(json.dumps(obj)) // 4


def _terms(text):
    return WORD.findall(text.lower().replace("_", " ").replace(".", " "))


class Gateway:
    SEARCH = {"name": "search_tools", "description": "Find tools by what you want to do. Returns up to 5 tool definitions.",
              "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "maximum": 10}},
                              "required": ["query"]}}
    CALL = {"name": "call_tool", "description": "Call a tool that search_tools returned.",
            "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}, "arguments": {"type": "object"}},
                            "required": ["name", "arguments"]}}

    def __init__(self, catalog, always_loaded=()):
        self.catalog = {t["name"]: t for t in catalog}
        self.always = [self.catalog[n] for n in always_loaded]
        # Names weigh three times as much as descriptions.
        self.docs = {n: _terms(n) * 3 + _terms(t["description"]) for n, t in self.catalog.items()}
        self.df = Counter(term for d in self.docs.values() for term in set(d))
        self.avg = sum(len(d) for d in self.docs.values()) / len(self.docs)
        self.seen = set(always_loaded)

    def tools_in_context(self):
        return [self.SEARCH, self.CALL] + self.always

    def search(self, query, limit=5, k1=1.2, b=0.75):
        n = len(self.docs)
        q = _terms(query)
        scores = {}
        for name, doc in self.docs.items():
            tf = Counter(doc)
            s = 0.0
            for term in q:
                if term in tf:
                    idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                    s += idf * tf[term] * (k1 + 1) / (tf[term] + k1 * (1 - b + b * len(doc) / self.avg))
            if s:
                scores[name] = s
        top = sorted(scores, key=lambda k: (-scores[k], k))[:limit]
        self.seen.update(top)
        return [self.catalog[name] for name in top]

    def call(self, name, arguments, dispatch):
        if name not in self.seen:
            raise PermissionError(f"{name} was not returned by search_tools in this session")
        return dispatch(name, arguments)

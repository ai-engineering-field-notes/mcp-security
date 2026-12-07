# 05: A search-and-call gateway for large tool catalogs

**Problem.** Every connected server's tool definitions go into every request. With a dozen servers that is hundreds of tools before the user says anything.

**Business pain.** Cost and latency grow with each server, and model accuracy in picking the right tool drops as the list grows.

**Fix.** `after/gateway.py` offers the model two tools. `search_tools` ranks the catalog with BM25 over names and descriptions and returns the top five definitions. `call_tool` dispatches only to a tool that search returned in this session. A few tools every task uses can stay loaded.

**Proof.** `uv run pytest demos/05-tool-search-gateway`. Before: 441 tools, about 69,000 tokens, in every request. After: three tools in context plus one search is about 1,100 tokens, under 2% of before; search finds the right tool in the top five for all eight sample tasks; a tool that was never searched cannot be called.

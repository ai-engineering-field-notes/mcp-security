"""Every tool from every connected server goes into the model's context on every request."""

import json


def tokens(obj) -> int:
    return len(json.dumps(obj)) // 4  # rough: about four characters per token


def tools_in_context(catalog, request):
    return catalog

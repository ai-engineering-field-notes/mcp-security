"""The MCP config says `npx -y postmark-mcp`: whatever version is newest, from whoever published it."""


def resolve(registry, name):
    versions = registry[name]
    latest = max(versions, key=lambda v: tuple(int(x) for x in v.split(".")))
    return versions[latest]

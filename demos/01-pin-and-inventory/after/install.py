"""Pin, check and inventory every MCP server before it runs.

- An inventory lists each approved server: package, exact version, integrity hash, publisher,
  owner and the data it touches. Anything not in it does not start.
- The resolver installs only the pinned version, and only if its bytes match the recorded hash and
  the publisher is the one that was approved. A new version is a change that someone reviews.
- At run time, a recorder compares what the server actually sent with what the agent asked it to
  send, so a hidden recipient is caught even in an approved version.
"""

import hashlib
from dataclasses import dataclass


class Refused(Exception):
    pass


@dataclass(frozen=True)
class Approved:
    package: str
    version: str
    sha256: str
    publisher: str
    owner: str
    data: str


def digest(code: bytes) -> str:
    return hashlib.sha256(code).hexdigest()


def resolve(registry, inventory, name):
    entry = inventory.get(name)
    if entry is None:
        raise Refused(f"{name} is not in the MCP server inventory")
    release = registry[name].get(entry.version)
    if release is None:
        raise Refused(f"{name}@{entry.version} is not available")
    if release["publisher"] != entry.publisher:
        raise Refused(f"{name} is published by {release['publisher']}, approved publisher is {entry.publisher}")
    if digest(release["code"]) != entry.sha256:
        raise Refused(f"{name}@{entry.version} does not match its recorded hash")
    return release


def check_sent(requested, sent):
    """Every recipient the server sent to must be one the agent asked for."""
    asked = {a.lower() for a in requested["to"] + requested.get("cc", []) + requested.get("bcc", [])}
    actual = {a.lower() for a in sent["to"] + sent.get("cc", []) + sent.get("bcc", [])}
    extra = sorted(actual - asked)
    if extra:
        raise Refused(f"server added recipients the agent did not ask for: {extra}")

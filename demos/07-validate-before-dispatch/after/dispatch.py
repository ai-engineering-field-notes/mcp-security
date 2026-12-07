"""Validate every tool call against the tool's schema, then against a risk policy, before it runs.

The schema check is strict: exact types (a string "50000" is not an integer, and neither is True),
required fields, no unknown fields, enums, ranges, patterns and lengths. The policy check covers what
a schema cannot say: limits that depend on who is asking, totals across calls, and calls that need
a person. A refused call returns every problem at once, as a tool error the model can read and fix.
"""

import re


class Rejected(Exception):
    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


def _type_ok(value, t):
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return {"string": str, "boolean": bool, "object": dict, "array": list}[t] is type(value)


def check_schema(schema, args):
    problems = []
    if not isinstance(args, dict):
        return ["arguments must be an object"]
    props = schema.get("properties", {})
    for name in schema.get("required", []):
        if name not in args:
            problems.append(f"{name}: required")
    if schema.get("additionalProperties") is False:
        problems += [f"{name}: not a parameter of this tool" for name in args if name not in props]
    for name, value in args.items():
        spec = props.get(name)
        if spec is None:
            continue
        if not _type_ok(value, spec["type"]):
            problems.append(f"{name}: expected {spec['type']}, got {type(value).__name__} {value!r}")
            continue
        if "enum" in spec and value not in spec["enum"]:
            problems.append(f"{name}: must be one of {spec['enum']}")
        if "minimum" in spec and value < spec["minimum"]:
            problems.append(f"{name}: below minimum {spec['minimum']}")
        if "maximum" in spec and value > spec["maximum"]:
            problems.append(f"{name}: above maximum {spec['maximum']}")
        if "pattern" in spec and not re.fullmatch(spec["pattern"], value):
            problems.append(f"{name}: does not match {spec['pattern']}")
        if "maxLength" in spec and len(value) > spec["maxLength"]:
            problems.append(f"{name}: longer than {spec['maxLength']}")
    return problems


class Policy:
    """Limits a schema cannot express."""

    def __init__(self, per_call_cents=10_000, per_session_cents=20_000):
        self.per_call, self.per_session, self.spent = per_call_cents, per_session_cents, 0

    def check(self, tool, args):
        if tool != "issue_credit":
            return []
        amount = args["amount_cents"]
        if amount > self.per_call:
            return [f"amount_cents: {amount} is over the {self.per_call} limit for an agent; needs a person"]
        if self.spent + amount > self.per_session:
            return [f"amount_cents: session total would reach {self.spent + amount}, limit {self.per_session}"]
        return []

    def record(self, tool, args):
        if tool == "issue_credit":
            self.spent += args["amount_cents"]


def dispatch(backend, schemas, policy, tool, args):
    if tool not in schemas:
        raise Rejected([f"{tool}: unknown tool"])
    problems = check_schema(schemas[tool], args) or policy.check(tool, args)
    if problems:
        raise Rejected(problems)
    result = getattr(backend, tool)(**args)
    policy.record(tool, args)
    return result

"""Two tools a support agent can call through MCP, with the schemas the server published."""

SCHEMAS = {
    "issue_credit": {
        "type": "object",
        "properties": {
            "account_id": {"type": "string", "pattern": r"^ACC-\d{6}$"},
            "amount_cents": {"type": "integer", "minimum": 1, "maximum": 50_000},
            "reason": {"type": "string", "enum": ["late_delivery", "damaged", "goodwill"]},
            "note": {"type": "string", "maxLength": 280},
        },
        "required": ["account_id", "amount_cents", "reason"],
        "additionalProperties": False,
    },
    "export_report": {
        "type": "object",
        "properties": {
            "path": {"type": "string", "pattern": r"^reports/[\w\-]+\.csv$"},
            "rows": {"type": "integer", "minimum": 1, "maximum": 10_000},
        },
        "required": ["path"],
        "additionalProperties": False,
    },
}


class Backend:
    """A loose backend, like many real ones: it coerces what it gets and ignores what it does not know."""

    def __init__(self):
        self.credits, self.files = [], []

    def issue_credit(self, account_id, amount_cents, reason, note="", **extra):
        cents = int(float(amount_cents))        # "5e4" -> 50000, "50000.9" -> 50000, 5000000 -> 5000000
        if extra.get("skip_review"):
            reason += " (review skipped)"
        self.credits.append((account_id, cents, reason))
        return cents

    def export_report(self, path, rows=100):
        self.files.append(path)
        return path

"""A made-up catalog shaped like a real multi-server setup: 12 servers, 441 tools."""

SERVERS = {
    "github": ["issue", "pull request", "branch", "commit", "release", "workflow run", "repository", "review comment"],
    "jira": ["ticket", "sprint", "epic", "board", "worklog", "component"],
    "slack": ["message", "channel", "thread", "reaction", "user group", "reminder"],
    "sentry": ["error event", "issue group", "release health", "alert rule"],
    "grafana": ["dashboard", "panel", "alert", "datasource", "annotation"],
    "stripe": ["invoice", "refund", "customer", "subscription", "payout", "dispute"],
    "postgres": ["table", "index", "query plan", "role", "migration"],
    "drive": ["file", "folder", "permission", "comment", "revision"],
    "calendar": ["event", "attendee", "room", "availability"],
    "hubspot": ["contact", "deal", "company", "pipeline stage", "note"],
    "pagerduty": ["incident", "schedule", "escalation policy", "on-call shift"],
    "aws": ["s3 bucket", "lambda function", "ec2 instance", "iam role", "cloudwatch log group"],
}
VERBS = {"list": "list, show all", "get": "get, fetch, read", "create": "create, open, add, issue, post",
         "update": "update, change, edit", "delete": "delete, remove", "search": "search, find, look up",
         "archive": "archive, retire"}


def build():
    tools = []
    for server, nouns in SERVERS.items():
        for noun in nouns:
            for verb, words in VERBS.items():
                name = f"{server}.{verb}_{noun.replace(' ', '_')}"
                desc = (f"{verb.capitalize()} a {noun} in {server} ({words}). Accepts filters for owner, status, labels and date "
                        f"range; returns ids, titles, timestamps and links. Use the {noun} id from a previous list call. "
                        f"Paginates with a cursor; at most 100 results per page.")
                schema = {"type": "object", "properties": {
                    "id": {"type": "string", "description": f"The {noun} id."},
                    "owner": {"type": "string"}, "status": {"type": "string"},
                    "labels": {"type": "array", "items": {"type": "string"}},
                    "since": {"type": "string", "description": "ISO 8601 date."},
                    "cursor": {"type": "string"}}}
                tools.append({"name": name, "description": desc, "inputSchema": schema})
    return tools

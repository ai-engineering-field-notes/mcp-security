# 07: Validate tool calls before dispatch

**Problem.** The model produces arguments as JSON, and many backends coerce types and ignore unknown fields. A slightly wrong call becomes a real, different action.

**Business pain.** A string "5e4" becomes a $500 credit (50,000 cents), an amount with two extra zeros goes through, an invented `skip_review` flag changes behaviour, and a path climbs out of its folder.

**Fix.** `after/dispatch.py` validates every call against the tool's schema with exact types, required fields, no unknown fields, enums, ranges, patterns and lengths, then against a policy for limits a schema cannot express: a per-call limit for agents and a per-session total. Every problem comes back at once as a tool error the model can fix.

**Proof.** `uv run pytest demos/07-validate-before-dispatch`. Before: credits of 50,000 and 5,000,000 cents and a review-skipped credit go through, and a report is written to `../../etc/cron.d/job.csv`. After: each of six bad calls is rejected with its reason, the path is refused, four problems come back together, and the policy stops a 25,000-cent credit and a third 9,000-cent credit in one session.

# Design Notes

## B2 — idempotency key

State exactly what key your `cost_tag_check.py` uses to decide a plan has already been
checked/reported on. Use the word "idempotency" in your explanation.

**Idempotency key: the SHA-256 of the plan file's bytes.** Every run prints it as its first line
(`plan sha256: …`). Within one plan, each finding is keyed by the resource `address`, so the full
key for a reported finding is `(plan sha256, address)`.

Example: running the check against the fixture prints this, identically, on every run:
$ python scripts/cost_tag_check.py fixtures/plan.json; echo "exit: $?"
plan sha256: bd6ffe091de32f29f7b64cb1bc9db821d8f0f189e5f22dc3477ae88e47606d13
FAIL: 3 resource(s) missing a non-blank 'landlord_account_id' tag:
  - aws_lambda_function.mls_feed_sync
  - aws_s3_bucket.listing_media
  - aws_s3_bucket.scratch
exit: 1
Here the idempotency key is `bd6ffe09…606d13`, and the three findings are keyed
`(bd6ffe09…606d13, aws_lambda_function.mls_feed_sync)` and so on. Changing any byte of the plan
produces a new key; rerunning on the same bytes produces the same key, the same three addresses
and the same exit code.

How this gives idempotency:

- **The script keeps no state.** It writes no marker files, caches or reports, and never changes
  the plan file. Its output and exit code depend only on the plan's bytes. A rerun on an unchanged
  plan therefore can't duplicate or flip a prior result: there is no stored prior result to
  disagree with.
- **Findings are de-duplicated by `address` and printed sorted.** A resource listed twice is
  reported once, and the order is the same on every run. Printing a Python set of strings directly
  would not be stable, because string hashing is randomised per process.
- **Tests prove it:** two runs give identical output and the same exit code; each address appears
  once; the plan file is unchanged; no other file is created; reordering the plan doesn't change
  the result.

What I chose not to use as the key:

- **The file path.** CI writes every new plan to the same `plan.json`, so the path doesn't
  identify a plan.
- **A timestamp or run ID.** It changes on every run, so every rerun would look like a new plan.

If results are later posted somewhere (a PR comment, a ticket), the poster should skip any
`(plan sha256, address)` pair it has already posted.

**B2 — access check (`app/access_control.py`)**

- **Duplicate IDs deny access.** If two tenants or two properties share an ID, I can't tell which
  landlord account owns the report, so I deny instead of using the first match.
- **Blank IDs never match.** An empty or whitespace-only `landlord_account_id` on either side is
  denied, so two missing values can't count as the same account.
- **Only `landlord_account_id` grants access.** It is read from the property at check time
  (ASK.md, question 2). A matching tenant or property ID never grants access on its own.
- **Only a `PropertyManager` can be allowed** (ASK.md, question 1). Any other actor is denied.

**B2 — cost-tag check (`scripts/cost_tag_check.py`)**

- **Exit code 2 for a plan that can't be read** (missing file, invalid JSON, not a JSON object),
  separate from exit code 1 for missing tags. CI can tell "untagged resources" apart from "broken
  input", and broken input never passes.
- **`tags_all` wins over `tags`, even when only `tags` has the tag.** This follows the docstring.
  In a real plan `tags_all` always contains everything in `tags`, so a mismatch means the plan is
  inconsistent, and failing is the safer choice.
- **Provider `default_tags` count as tagged** (ASK.md, question 5). `aws_s3_bucket.audit_logs`
  passes through `tags_all` until the product owner answers.
- **Rules are separate from file handling.** `find_missing_tags(plan)` holds every rule and
  reads no files; `check_plan(path)` only reads the file, prints and returns the exit code. Tests
  pass in-memory plans as test doubles, plus one real command-line run.

## B3 — MCP wrapper

Which MCP transport did you use, and why? What can your tool access, and how did you limit
that? What input does it read that you don't control, and how do you handle it?

<!-- Your answer here -->

## Any other decision with a non-obvious alternative

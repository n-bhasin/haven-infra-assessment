# ASK.md

Fill this in before you write any B2 code.

List up to five questions you would ask the product owner about B2 (the access check and the
cost-tagging check). Next to each one, write the assumption you'll build on until you get an
answer.

| # | Question | Assumption I'll make |
|---|---|---|
| 1 | Besides a PropertyManager of the landlord account that owns the report, should anyone else be able to view a screening report, such as the landlord account owner, the tenant themselves, or Haven support staff? | Only a `PropertyManager` whose `landlord_account_id` matches the landlord account that owns the report's property is allowed. Every other actor, and any report whose tenant or property can't be found, is denied (fail closed). |
| 2 | If a property is transferred to a different landlord account, should the old account's property managers keep access to screening reports created before the transfer? | Access follows current ownership: report → tenant → property → that property's `landlord_account_id` at the time of the check. The model has no ownership history, so the old account loses access immediately. |
| 3 | Screening reports hold SSNs and credit scores. Do access decisions (allowed and denied) need to be audit-logged, and are there compliance rules on how long this data may be kept? | `can_access_screening_report` stays a pure yes/no check with no side effects. Any audit logging is the caller's job, and data retention is out of scope for B2. |
| 4 | Shared platform resources serve every landlord (for example `aws_lambda_function.mls_feed_sync`). What `landlord_account_id` should they carry for cost attribution? | The tag is still required on every taggable resource: no exemption list and no special value such as `shared`. So `mls_feed_sync`, which has `tags: {}`, fails the check until a rule for shared resources is decided. |
| 5 | Is it acceptable for `landlord_account_id` to come from the provider's `default_tags`? In the fixture, `aws_s3_bucket.audit_logs` gets `la-001` only through `tags_all`. A default tag would bill a bucket that looks platform-wide, and every other resource that provider creates, to one landlord. | Follow the docstring: read effective tags from `tags_all` when it is present, so a default tag counts as tagged and `audit_logs` passes. |

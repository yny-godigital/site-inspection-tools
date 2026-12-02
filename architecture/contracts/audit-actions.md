# Audit vocabulary

> Normative contract. R41, E2 and WP-1.2.9 are tested against this file. `audit.entity` and `audit.action` take only the values below.

Status: decided for v1.1, 26 November 2026. Change path: plan amendment.

## Row shape

Every state-changing act writes exactly one row. Reads write none.

| Column | Value |
|---|---|
| `at` | server time, ISO 8601 UTC with seconds, never client time |
| `actor` | `username` for a person, `service:<principal_id>` for a service, `system` for a scheduled or startup act |
| `device_id` | the browser device id when the act came from a browser, otherwise `null` |
| `entity` | one value from the table below |
| `entity_id` | the id of the thing acted on |
| `action` | one value from the table below, valid for that entity |
| `detail_json` | a JSON object with the keys listed; `{}` when none |

Rows are ordered by the autoincrement `id`, which is the only ordering guarantee. `at` is for display and for the daily summary, not for ordering.

## Vocabulary

| Entity | Action | Written when | `detail_json` keys |
|---|---|---|---|
| `session` | `login` | a password login succeeds and a session row is created | `{}` |
| `session` | `login_failed` | a password login fails; `actor` is the attempted username, `entity_id` is `-` | `{ "reason": "bad_credentials" }` |
| `session` | `logout` | a session is ended by the user | `{}` |
| `session` | `expired` | a request presents an expired session and it is discarded | `{}` |
| `user` | `create` | setup creates an engineer account | `{ "username": "<name>" }` |
| `user` | `disable` | an account is deactivated | `{}` |
| `service_principal` | `issue` | setup issues the capture tool token; the token itself is never recorded | `{ "principal_id": "capture_tool" }` |
| `service_principal` | `disable` | the principal is deactivated | `{}` |
| `schema` | `load` | setup loads a `form_schema` version | `{ "form_id": "<id>", "version": "<version>" }` |
| `import` | `load` | an instrument-list import commits | `{ "rows": <int>, "form_id": "<id>" }` |
| `import` | `reject` | an instrument-list import is refused; nothing is written | `{ "rows": [ { "row": <int>, "code": "<code>" } ] }` |
| `lease` | `claim` | a claim is granted | `{ "claimed_until": "<ISO>" }` |
| `lease` | `renew` | a lease is extended | `{ "claimed_until": "<ISO>" }` |
| `lease` | `release` | a lease is released by its holder | `{}` |
| `lease` | `expire` | a lease is observed expired on read; written at most once per lease | `{ "claimed_by": "<username>" }` |
| `step` | `write` | a `PUT /steps/{id}` is accepted | `{ "revision": <int>, "evidence": ["<sha256>"] }` |
| `step` | `submit` | a step is submitted | `{ "revision": <int>, "flags": ["<flag>"] }` |
| `step` | `reopen` | an amendment reopens a step | `{ "amendment_id": "<id>" }` |
| `evidence` | `upload` | a blob is stored for a step and slot | `{ "slot_id": "<id>", "sha256": "<sha256>", "bytes": <int>, "revision": <int> }` |
| `evidence` | `derive` | a document copy is produced or regenerated | `{ "purpose": "document", "sha256": "<sha256>" }` |
| `evidence` | `screenshot_served` | the capture tool posts a screenshot for a request | `{ "request_id": "<id>", "sha256": "<sha256>" }` |
| `form` | `seal` | a form is sealed and an edition is written | `{ "edition_id": "<id>", "edition_number": <int>, "content_sha": "<sha256>" }` |
| `form` | `supersede` | a previous edition is marked superseded by a re-seal | `{ "edition_id": "<id>", "superseded_by": "<id>" }` |
| `amendment` | `open` | an amendment is opened | `{ "form_id": "<id>", "edition_id": "<id>", "step_ids": ["<id>"] }` |
| `amendment` | `drop` | an amendment is dropped before any write | `{ "form_id": "<id>" }` |
| `amendment` | `close` | an amendment ends at re-seal | `{ "form_id": "<id>", "edition_id": "<id>" }` |
| `compile` | `request` | a compile job is accepted | `{ "job_id": "<id>", "idempotency_key": "<key>" }` |
| `compile` | `start` | a queued job starts running | `{ "job_id": "<id>" }` |
| `compile` | `done` | a job finishes and writes a bundle | `{ "job_id": "<id>", "bundle_sha": "<sha256>", "files": <int> }` |
| `compile` | `fail` | a job fails, including an interrupted job found at startup | `{ "job_id": "<id>", "reason": "<short>" }` |
| `bundle` | `download` | a finished bundle is streamed | `{ "job_id": "<id>" }` |
| `daily_report` | `generate` | a daily summary is generated and stored | `{ "day": "YYYY-MM-DD", "report_id": "<id>" }` |
| `backup` | `run` | the backup command completes | `{ "path": "<path>", "files": <int> }` |
| `backup` | `restore` | the restore command completes | `{ "path": "<path>", "files": <int> }` |

## Rules

1. **One row per accepted act.** A refused act writes no row, except `login_failed` and `import.reject`, which exist to make an attempt visible.
2. **The actor is the session's user, never a body field.** The client cannot choose its audit actor.
3. **`entity_id` is the primary id of the thing**, not a display name. `session.login` uses the session id; `session.login_failed` uses `-`.
4. **`lease.expire` is written once.** The first read that observes an expired lease writes the row and clears the lease fields; later reads see `open` and write nothing.
5. **A re-seal writes `form.seal` then `form.supersede` then `amendment.close`**, in that order, in one transaction. The daily summary may rely on that order.
6. **No token, password, image bytes or full `values` object is recorded.** `detail_json` holds ids, counts and hashes only.

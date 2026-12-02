# Error catalogue

> Normative contract. R45 and WP-1.2.1 are tested against this file. Every error response in v1 uses the shape below and one code from this table. A code not in this table is a defect, not a new error.

Status: decided for v1.1, 26 November 2026. Change path: plan amendment.

## Shape

```json
{
  "error": {
    "code": "stale_revision",
    "message": "The step has moved to revision 3.",
    "details": { "current": 3 }
  }
}
```

- `code` is stable and is the thing a client branches on. It is lowercase snake case.
- `message` is English, short, and safe to show. It is not a contract and may be reworded.
- `details` is an object, always present, `{}` when there is nothing to add.
- No stack trace, SQL text, file path, token, password hash, or internal identifier appears in any field.
- An unexpected exception becomes `internal_error` with `details: {}` and one server-side log line.

## Catalogue

### Authentication and capability

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `bad_credentials` | 401 | login account or password is wrong. The same response for an unknown account, so existence is not leaked | `{}` |
| `unauthenticated` | 401 | no session cookie, an unknown cookie, or a session row that has expired or was invalidated by a restart | `{ "reason": "missing" \| "invalid" \| "expired" }` |
| `forbidden` | 403 | the session is valid but the capability check fails | `{ "capability": "<name>" }` |
| `bad_service_token` | 401 | the capture tool's bearer token is missing, wrong, or the principal is disabled | `{}` |

### Request and transport

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `invalid_request` | 400 | malformed JSON, a missing required field, a wrong type, or an unknown field on a strict route | `{ "field": "<name>", "reason": "<short>" }` |
| `not_found` | 404 | no route matches, or the addressed entity does not exist | `{ "entity": "<step\|form\|edition\|amendment\|evidence\|request\|job\|bundle>" }` |
| `method_not_allowed` | 405 | the path exists but not for this method | `{ "method": "<METHOD>" }` |
| `payload_too_large` | 413 | the declared or streamed body exceeds the route cap, checked before decode | `{ "limit_bytes": <int>, "scope": "body" \| "image" }` |
| `unsupported_media` | 415 | a file that is not JPEG or PNG after client conversion, or a content type the route does not accept | `{ "mime": "<type/subtype>" }` |
| `internal_error` | 500 | an unexpected exception | `{}` |
| `service_unavailable` | 503 | the Hub is starting, shutting down, or a required store is unavailable | `{ "reason": "<short>" }` |

### Ids, values and evidence

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `invalid_values` | 422 | values fail the pinned schema: wrong type, enum outside options, missing required column, number format | `{ "columns": [ { "id": "<column>", "reason": "<short>" } ] }` |
| `unknown_column` | 422 | a value key is not a column in the pinned schema | `{ "columns": ["<id>"] }` |
| `unknown_slot` | 422 | evidence names a slot that is not in the pinned schema, or a slot of the wrong kind | `{ "slots": ["<id>"] }` |
| `unknown_evidence` | 422 | a step write references a hash the Hub does not hold | `{ "missing": ["<sha256>"] }` |
| `hash_mismatch` | 400 | the declared `client_hash` is not the hash of the received bytes | `{ "declared": "<sha256>", "actual": "<sha256>" }` |
| `slot_occupied` | 422 | that step already has evidence for that slot at that revision | `{ "slot_id": "<id>", "revision": <int> }` |
| `duplicate_tag` | 422 | import row repeats a tag already present in the SAT | `{ "row": <int>, "tag": "<tag>" }` |
| `missing_level` | 422 | import row has no Cx2/Cx3 level | `{ "row": <int> }` |
| `malformed_row` | 422 | import row fails the fixed-column shape | `{ "row": <int>, "reason": "<short>" }` |
| `import_rejected` | 422 | the import refused the file; the table is unchanged | `{ "rows": [ { "row": <int>, "code": "<duplicate_tag\|missing_level\|malformed_row>", "reason": "<short>" } ] }` |

`import_rejected` is the response code for the import route. The row-level codes above appear inside `details.rows[].code`, so a caller can branch on either.

### Lease and step write

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `already_claimed` | 409 | a claim is refused because another account holds a live lease | `{ "claimed_by": "<username>", "claimed_until": "<ISO>" }` |
| `not_claimed` | 409 | renew, release, write or submit from an account that does not hold the live lease | `{ "claimed_by": "<username\|null>", "claimed_until": "<ISO\|null>" }` |
| `stale_revision` | 409 | `expected_revision` or an evidence `revision` is not current | `{ "current": <int> }` |
| `sealed` | 423 | a write, claim or screenshot request targets a step whose form is sealed and no open amendment names it | `{ "form_id": "<id>", "edition_id": "<id>", "edition_number": <int> }` |

### Seal, edition and amendment

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `steps_open` | 409 | seal is refused because a step of the form is not submitted | `{ "steps": ["<step_id>"] }` |
| `form_not_found` | 404 | no form with that id | `{ "form_id": "<id>" }` |
| `edition_not_found` | 404 | no edition with that id, or no edition for that form | `{ "form_id": "<id>", "edition_id": "<id\|null>" }` |
| `amendment_not_found` | 404 | no amendment with that id | `{ "amendment_id": "<id>" }` |
| `amendment_reason_required` | 422 | an amendment was opened without a reason, or with a blank reason | `{ "field": "reason" }` |
| `amendment_step_foreign` | 422 | a named step is not in the amendment's form | `{ "form_id": "<id>", "step_ids": ["<id>"] }` |
| `amendment_not_open` | 409 | drop or re-seal targets an amendment that is already closed | `{ "amendment_id": "<id>", "closed_at": "<ISO>" }` |
| `amendment_write_landed` | 409 | drop is refused because a named step was written during the amendment | `{ "amendment_id": "<id>", "steps_written": ["<step_id>"] }` |

A repeat seal is **not** an error. It returns `200 OK` with the existing edition, as R17 requires.

### Screenshot

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `queue_full` | 503 | the Hub-to-tool queue is at its depth and no request row was created | `{ "depth": <int> }` |
| `unknown_request` | 404 | the tool posts a `request_id` that does not exist | `{ "request_id": "<id>" }` |
| `request_expired` | 409 | the tool posts after the request deadline; the bytes are dropped | `{ "request_id": "<id>", "expired_at": "<ISO>" }` |
| `request_sealed` | 423 | a screenshot request targets a step in a sealed form with no open amendment | `{ "form_id": "<id>", "edition_id": "<id>" }` |

A repeat post for an already-served request is **not** an error. It returns `200 OK` with the existing hash, as the interface spec says.

### Compile and bundle

| Code | HTTP | When | `details` |
|---|---:|---|---|
| `form_unsealed` | 409 | compile is refused because a form has no unsuperseded edition | `{ "form_id": "<id>" }` |
| `form_amended` | 409 | compile is refused because a form has an open amendment | `{ "form_id": "<id>", "amendment_id": "<id>", "opened_by": "<username>" }` |
| `compile_not_found` | 404 | no job with that id | `{ "job_id": "<id>" }` |
| `bundle_not_ready` | 409 | no `done` compile job exists for the SAT | `{ "sat_id": "<id>" }` |
| `bundle_not_found` | 404 | the job is `done` but its archive is missing from disk | `{ "job_id": "<id>" }` |
| `idempotency_conflict` | 409 | the same `Idempotency-Key` was used with a different request body | `{ "idempotency_key": "<key>" }` |

### Setup and operations

These are command-line outcomes, not HTTP responses. They print the same shape to stderr and exit non-zero.

| Code | When | `details` |
|---|---|---|
| `setup_exists` | setup runs on a non-empty database without `--force` | `{ "sat_id": "<id>" }` |
| `backup_failed` | the backup command cannot write the target | `{ "path": "<path>", "reason": "<short>" }` |
| `restore_failed` | the restore command cannot verify or write the target | `{ "path": "<path>", "reason": "<short>" }` |
| `derivative_failed` | a document copy cannot be produced from an original | `{ "sha256": "<sha256>", "reason": "<short>" }` |

## Rules

1. **One code per condition.** Do not return `invalid_request` where a specific code exists.
2. **Status is part of the contract.** A client may branch on `code` alone; a test asserts both.
3. **`details` is additive.** A later plan amendment may add a key; it may not remove one or change its meaning.
4. **No error leaks the record.** `unknown_evidence` names hashes the caller already sent. `bad_credentials` does not say whether the account exists.
5. **The catalogue is closed.** A route that needs a new code raises a plan change before the code is written.

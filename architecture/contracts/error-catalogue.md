# Error catalogue

Normative. One shape, closed at these codes. A code used anywhere in the docs or API that is not here fails the test; a code here that is never returned is harmless but suspicious.

## Shape

```json
{"error": {"code": "revision_conflict", "message": "human-readable", "details": {}}}
```

`details` carries exactly what the client needs to act. No stack trace, ever.

## Codes

| Code | HTTP | `details` | Raised by |
|---|---|---|---|
| `invalid_credentials` | 401 | `{}` | wrong username or password on login |
| `template_invalid` | 422 | `{schema_path: "..."}` | a template payload fails `template.schema.json` |
| `unauthorized` | 401 | `{}` | no or expired session; bad or missing inbox bearer token |
| `forbidden` | 403 | `{}` | authenticated but the capability check fails |
| `not_found` | 404 | `{}` | unknown report, section, form, sub-form, item, evidence, inbox item, template |
| `validation_error` | 422 | `{fields: [names]}` or `{column_ids: [...]}` or `{schema_path: "..."}` | request body, item values, template payload, evidence path sanitisation |
| `duplicate_report_code` | 409 | `{code}` | report creation with an existing code |
| `revision_conflict` | 409 | `{current: number}` | stale `expected_revision` on an item save |
| `config_changed` | 409 | `{expected, current}` | save or apply against a superseded configuration |
| `incompatible_save` | 409 | `{columns: [column_id], items: [item_id], evidence: [evidence_id]}` | save incompatible with the latest structure |
| `not_ready` | 409 | `{blocking_items: [item_id]}` | `POST /forms/{formId}/complete` with a failing gate |
| `idem_conflict` | 409 | `{inbox_id}` | same `Idempotency-Key`, different bytes |
| `inbox_consumed` | 409 | `{}` | attach or discard of a consumed inbox item |
| `file_too_large` | 413 | `{limit_bytes, received_bytes}` | evidence or inbox upload over cap, refused before the body is read |
| `video_too_long` | 413 | `{limit_seconds}` | video over 10 minutes |
| `unsupported_media` | 415 | `{allowed: [...]}` | mime outside the allowed set |
| `internal_error` | 500 | `{}` | any unexpected exception; the one shape, no trace |
| `capture_tool_unavailable` | 502 | `{cause: "unreachable" | "bad_token" | "already_recording" | "no_active_recording" | "capture_source_unavailable" | "tool_error"}` | a capture trigger call to the external tool failed or was rejected; no retry runs automatically |

That is 18 codes. `401` vs `403`: an unauthenticated caller gets `unauthorized`; an authenticated caller lacking the capability gets `forbidden`.

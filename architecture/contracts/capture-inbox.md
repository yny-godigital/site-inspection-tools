# Capture inbox contract

Normative for the REST leg between the external Windows capture tool and the Hub inbox. Source: D-07, D-18, R70. The tool itself is tracked elsewhere; this file fixes only the Hub side.

## Endpoint

```
POST /inbox/capture
Authorization: Bearer <token>
Idempotency-Key: <uuid>
Content-Type: multipart/form-data
```

## Parts

| Part | Required | Notes |
|---|---|---|
| `file` | yes | the screenshot or recording bytes |
| `capture_type` | yes | `screenshot` or `screen_recording` |
| `captured_at` | yes | ISO 8601 UTC |
| `tool_version` | yes | free string, e.g. `1.4.2` |
| `window_title` | no | the captured window, for the engineer's context |
| `note` | no | free text from the tool operator |
| `request_id` | no | present when the capture was triggered by the Hub (`architecture/contracts/capture-trigger.md`); the Hub links the inbox item to the matching request |

## Response

`201 {"inbox_id": "ibx_0193…"}` — the file is stored unattached in the inbox staging area and a row is written with the metadata and the `idem_key`.

## Behaviour

| Case | Result |
|---|---|
| First POST with this key | `201` with a new `inbox_id`; file stored once |
| Repeat POST, same key, same bytes | `201` with the same `inbox_id`; no second file |
| Repeat POST, same key, different bytes | `409 idem_conflict` |
| Missing or wrong bearer token | `401 unauthorized`; the token never appears in a log or an error body |
| File over cap | `413 file_too_large` (before the body is read) |
| Video over 10 minutes | `413 video_too_long` |
| Disallowed media type | `415 unsupported_media` |

## Limits

Same as evidence: screenshot PNG up to 20 MB, image 20 MB, video 500 MB and 10 minutes, MP4/MOV.

## Storage

Inbox files land in a staging folder outside the evidence tree:

```
<EvidenceRoot>/_Inbox/<yyyyMMdd>/<inbox_id>_<sanitised-filename>
```

On attach, the file moves into the evidence tree under the naming rule of `evidence-layout.md` and the row is marked consumed. On discard, the file moves to `_Discarded/` under the inbox staging folder; bytes are kept.

## Attach and discard (engineer side)

- `GET /inbox` — unconsumed items with filename, capture type, captured time, tool version, window title, note, request id (when triggered), received time.
- `POST /inbox/{inboxItemId}/attach` with `{kind, scope, form_id | item_id, captured_at?}` — creates the `evidence` row, moves the file per `evidence-layout.md`, marks the inbox item consumed. Attach to a consumed item returns `409 inbox_consumed`.
- `DELETE /inbox/{inboxItemId}` — discard, bytes kept.

## Validation of references

Attach validates `form_id`/`item_id` against the report hierarchy before moving the file; an unknown reference returns `404 not_found` and the inbox item stays unconsumed.

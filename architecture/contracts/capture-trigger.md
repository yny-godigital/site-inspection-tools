# Capture trigger contract

Normative for the REST leg from the Hub to the external Windows capture tool. Source: R84, D-07 (revised). The tool itself is tracked elsewhere; this file fixes what the Hub sends and what the tool must answer. The tool returns results through the capture inbox (`architecture/contracts/capture-inbox.md`) — the two files together define the whole integration.

## Direction

The engineer triggers from the browser through the Hub. The Hub never auto-triggers: there is no unattended EPO capture, no polling and no request expiry in R1. A request that never receives a file stays `sent` for a screenshot and `recording` for a started recording and is visible in the request history; the tool's recording cap is the only automatic bound.

## Endpoint (on the tool)

```
POST /capture/requests
Authorization: Bearer <tool-issued token>
Content-Type: application/json
```

Body:

| Field | Required | Notes |
|---|---|---|
| `request_id` | yes | the Hub's id, `crq_` prefix plus a UUIDv7; the tool echoes it on the inbox POST |
| `capture_kind` | yes | `screenshot`, `recording_start` or `recording_stop` |
| `requested_at` | yes | ISO 8601 UTC |
| `note` | no | free text from the engineer |

Responses:

| Case | Result |
|---|---|
| Accepted | `202 {"request_id","capture_kind","state"}` — `state` is `sent` for a screenshot, `recording` for a start |
| Missing or wrong bearer token | `401`; the token never appears in a log or an error body |
| `recording_start` while already recording | `409 already_recording` |
| `recording_stop` without an active recording | `409 no_active_recording` |
| Unknown `capture_kind` | `422 validation_error` |
| Tool cannot reach the capture source | `503 capture_source_unavailable` |

The Hub maps every non-202 outcome, and every unreachable tool, to one Hub-side error code: `capture_tool_unavailable` (502) with `details.cause` naming what happened. The engineer sees the cause; no retry runs automatically.

## Recording cap

The tool stops a recording automatically at 10 minutes when the stop request has not arrived. This is the same bound as the video cap (`error-catalogue.md`, `video_too_long`); the posted file obeys the inbox limits.

## Return path

The tool posts the finished file to `POST /inbox/capture` with the triggering `request_id` as a metadata field (`architecture/contracts/capture-inbox.md`). The Hub marks the matching request `arrived` and links the inbox item. Attach and discard behaviour is unchanged: the engineer attaches manually like any inbox file.

## Hub-side route (browser facing)

```
POST /capture-requests
```

Session-authenticated (the `engineer` capability). Request `{capture_kind, scope, form_id | item_id, request_id?}` — `request_id` is required for `recording_stop` (the id the start returned) and omitted otherwise. Success `201 {"request_id","capture_kind","state"}`. Errors: `404 not_found`, `422 validation_error`, `502 capture_tool_unavailable`.

## Configuration

Setup stores the tool base URL and the tool-issued bearer token next to the inbox token (WP-1.1.6). The Hub→tool token is the tool's own credential; the Hub only stores it and never logs it.

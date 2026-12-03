# Interface specification — SAT PoC v1 R1

Normative for routes and payloads. The plan is normative for scope; `architecture/contracts/` is normative for shapes, errors, activity vocabulary, capabilities and dependencies.

Status: R1 rescope, 2026-12-02.

## Conventions

- Ids are a type prefix plus a UUIDv7: `prj_`, `rpt_`, `tpl_`, `tpv_`, `sec_`, `frm_`, `sbf_`, `itm_`, `evd_`, `ibx_`, `crq_`, `act_`, `usr_`. Server-generated except where noted.
- Every error response is `{"error":{"code","message","details"}}` with a code from `architecture/contracts/error-catalogue.md`. No other shape, no stack trace.
- Times are ISO 8601 UTC. Evidence filenames use `yyyyMMdd-HHmmss` local site time (`architecture/contracts/evidence-layout.md`); the docx download filename uses `yyyyMMdd-HHmm`.
- `column_id` is an opaque stable string inside the template payload. It is never renumbered; a removed column is deactivated, not deleted.
- All state-changing routes write one activity row.

## Auth

| Rule | Value |
|---|---|
| Engineer session | `POST /auth/login` sets an `HttpOnly`, `SameSite=Lax` cookie backed by a server-side `session` row. A restart invalidates every session. |
| Role | one `engineer` role, one capability check per route. No handler reads a role directly. |
| Capture tool | bearer token in `Authorization`, stored hashed, checked only on `POST /inbox/capture`. Never logged. The Hub→tool trigger call uses a separate, tool-issued bearer token stored at setup; the engineer session never reaches the tool directly. |

## Routes

### Auth and session

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /auth/login` | sign in | `{username, password}` | `200 {"user_id","display_name"}` + cookie | 401 `invalid_credentials`, 422 `validation_error` |
| `POST /auth/logout` | end session | — | `204` | — |
| `GET /me` | session probe | — | `200 {"user_id","display_name","role"}` | 401 `unauthorized` |

### Templates

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `GET /templates` | list saved templates | — | `200 [{"template_id","name","description","current_version","updated_at"}]` | — |
| `POST /templates` | save a template from the builder (new template) | `{name, description, payload}` | `201 {"template_id","version":1}` | 422 `template_invalid` |
| `GET /templates/{templateId}` | latest version payload + metadata | — | `200 {"template_id","name","description","version","payload","created_by","created_at"}` | 404 `not_found` |
| `GET /templates/{templateId}/versions` | version history | — | `200 [{"version","created_by","created_at"}]` | 404 |
| `POST /templates/preview` | preview the configured structure before generation (O-06); no report exists yet | `{payload}` (pending builder state) | `200 {"sections":[... computed structure ...]}` | 422 `template_invalid` |

The payload validates against `architecture/contracts/template.schema.json` on every save. A save always creates a new immutable version; nothing edits a version.

### Reports

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `GET /reports` | report list | query `project_code`, `code`, `description`, `status` | `200 [{"report_id","project_code","code","description","status","progress"}]` | — |
| `POST /reports` | create a report from a saved template (the create flow calls this after `POST /templates`) | `{project_id, code, description, template_id?}` (`template_id` omitted = empty structure) | `201 {"report_id"}` | 409 `duplicate_report_code`, 404 `not_found`, 422 |
| `GET /reports/{reportId}` | report details | — | `200 {"report_id","project_code","code","description","status","progress","template_id","template_version","sections":[{"section_id","section_no","name","progress"}],"config_changed_at"}` | 404 |
| `POST /reports/{reportId}/template/impact` | impact dry-run of a proposed change | `{payload}` | `200 {"removed_columns":[column_ids],"deactivated_items":[item_ids],"affected_items":[item_ids],"evidence_to_move":[paths]}` | 422 |
| `POST /reports/{reportId}/template/apply` | apply confirmed changes: new version, soft-deactivate removed columns and the items under removed forms/sub-forms, move deactivated item evidence to `_Removed/` | `{base_version, payload}` | `200 {"template_version","removed_columns","deactivated_items"}` | 409 `config_changed` (base version older than current), 422 |
| `GET /reports/{reportId}/version` | cheap change probe for the client poller | — | `200 {"template_version","config_changed_at"}` | 404 |
| `GET /reports/{reportId}/activity` | activity rows for the report | query `limit` | `200 [{"at","actor","entity","entity_id","action","detail"}]` | — |

### Execution navigation

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `GET /reports/{reportId}/sections/{sectionId}` | section detail: its forms in sequence with statuses and progress | — | `200 {"section_id","section_no","name","fields","progress","forms":[{"form_id","form_no","name","status","progress"}]}` | 404 |
| `GET /forms/{formId}` | form detail: headers, columns, remarks/evidence/signature config, sub-forms, items, status | — | `200 {"form_id","form_no","name","headers","columns","remarks_enabled","evidence","signature_enabled","sub_forms","items":[...],"status","progress"}` | 404 |
| `GET /subforms/{subFormId}` | sub-form detail: same shape as a form, scoped to the sub-form's items | — | as `GET /forms/{formId}` | 404 |
| `GET /items/{itemId}` | item detail: source info, columns, saved values, evidence, status, revision | — | `200 {"item_id","item_no","tag","name","description","columns":[{column_id,name,data_type,editable,options,required,value}],"remarks","site_evidence":[...],"scada_evidence":[...],"status","ready","revision","updated_by","updated_at"}` | 404 |
| `PUT /items/{itemId}/values` | save results and remarks | `{expected_revision, values:{column_id:value}, remarks?}` | `200 {"revision","status","ready"}` | 409 `revision_conflict` (with `current`), 409 `config_changed` (item's form since superseded — client then offers the R62 choice), 422 `validation_error` (with the offending `column_ids`) |
| `GET /reports/{reportId}/items/search` | consolidated item search | query `q`, `status`, `section_id`, `form_id`, `sub_form_id` | `200 [{"item_id","item_no","tag","name","description","section_no","form_no","sub_form_no","status"}]` | — |

### Test item rows (builder/execution maintenance)

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /forms/{formId}/items` | add items | `{"items":[{"tag","name","description","values"}]}` | `201 {"items":[{"item_id","item_no"}]}` | 422 |
| `PUT /items/{itemId}` | modify an item (sequence, source fields, values) | `{"tag"?,"name"?,"description"?,"sequence"?}` | `200 {"item_id"}` | 404, 422 |
| `DELETE /items/{itemId}` | soft delete an item (confirmation is a client duty) | — | `200` — item inactive, data kept | 404 |

Test items are report rows, not template content. Columns carry `prefill_required`; the item-rows editor flags an item that lacks a source value for such a column.

### Evidence

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /evidence` | upload site or SCADA evidence | multipart: `file`, `kind` (`site`/`scada`), `scope` (`form`/`item`), `form_id` or `item_id`, `captured_at` | `201 {"evidence_id","path","filename"}` | 413 `file_too_large`, 413 `video_too_long`, 415 `unsupported_media`, 404 `not_found` |
| `GET /evidence/{evidenceId}/file` | preview or download the stored bytes | — | `200` file stream | 404 |
| `DELETE /evidence/{evidenceId}` | soft remove: metadata marked, bytes moved to the nearest `_Removed/` | — | `200` | 404 |

In-tool SCADA screenshot and screen recording capture runs in the browser and uploads through `POST /evidence` with `kind=scada`; no separate recording route exists. The capture API requires a secure context; see the open item in `06`.

### Capture trigger (Hub → external tool)

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /capture-requests` | trigger the external capture tool: screenshot, or start/stop a recording | `{capture_kind}` (`screenshot`/`recording_start`/`recording_stop`), `scope` (`form`/`item`), `form_id` or `item_id`, `request_id` (required for `recording_stop`: the id the start returned) | `201 {"request_id","capture_kind","state"}` — `sent` for a screenshot, `recording` for a start | 404 `not_found`, 422 `validation_error`, 502 `capture_tool_unavailable` (details name the cause: unreachable, bad token, already recording, no active recording, capture source unavailable, tool error) |

The Hub generates the `request_id` (`crq_` prefix), stores a request row, and calls the tool endpoint fixed in `architecture/contracts/capture-trigger.md`. The tool posts the finished file back through `POST /inbox/capture` with the `request_id` metadata; the request becomes `arrived` and the file attaches manually from the inbox like any other. There is no auto-trigger, no polling, no retry and no request expiry; a request with no file stays `sent` for a screenshot and `recording` for a started recording in the request history.

### Form completion

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /forms/{formId}/complete` | mark the form Complete; the gate is computed server-side | — | `200 {"status":"Complete","completed_at"}` | 409 `not_ready` (with `blocking_items`) |
| `POST /forms/{formId}/reopen` | explicitly reopen a Complete form | — | `200 {"status":"Open"}` | 404 |

An edit (values save or evidence change) to any item of a Complete form reopens the form automatically: the response of the write carries `"form_reopened": true`. No separate call is needed.

### Capture inbox

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /inbox/capture` | external tool posts a file | multipart: `file`; fields `capture_type` (`screenshot`/`screen_recording`), `captured_at`, `tool_version`, `window_title`, `note`, `request_id` (when triggered); header `Idempotency-Key` | `201 {"inbox_id"}`; same key returns the same id | 401 `unauthorized`, 409 `idem_conflict`, 413, 415 |
| `GET /inbox` | unconsumed inbox items | — | `200 [{"inbox_id","filename","capture_type","captured_at","tool_version","window_title","note","request_id","received_at"}]` | — |
| `POST /inbox/{inboxItemId}/attach` | attach an inbox file as evidence | `{"kind","scope","form_id" or "item_id","captured_at"?}` | `201 {"evidence_id","path","filename"}` — item marked consumed | 409 `inbox_consumed`, 404 |
| `DELETE /inbox/{inboxItemId}` | discard an inbox file (bytes kept in a `_Discarded/` folder) | — | `204` | 409 `inbox_consumed` |

### Report generation

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `GET /reports/{reportId}/docx` | generate on demand and stream the A4 docx | — | `200` docx stream, `Content-Disposition` filename `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx` | 404 |

## State model

### Item status (computed, except where noted)

| Status | Meaning | Computed or set |
|---|---|---|
| `Not started` | no saved values | computed |
| `In progress` | saved values exist, not yet Ready | computed |
| `Ready` | required editable columns valid AND configured evidence rules satisfied (min one active file where the item level requires evidence) | computed |
| `Complete` | set when the form is marked Complete; cleared when the form reopens | set/cleared |
| `Deleted` | soft-deleted with actor and time; the row and its data stay, excluded from lists, searches, progress and evidence | set |

### Form status

| Status | Meaning |
|---|---|
| `Open` | default; editing allowed |
| `Ready to complete` | every active item of the form is `Ready` — the offer, not the act |
| `Complete` | an engineer marked it Complete; any item edit reopens it |

### Report status (derived)

`Not started` — no item has values. `In progress` — at least one item `In progress`/`Ready` and not every form `Ready to complete`. `Ready to complete` — every form is `Ready to complete` or better and not all `Complete`. `Complete` — every form `Complete`. Progress counts `Ready` or `Complete` items over all active items.

### Template versioning

Every save creates a new immutable `template_version`. The report follows the latest version. The client polls `GET /reports/{reportId}/version`; a newer version triggers the R62 choice. An apply whose `base_version` is older than current returns 409 `config_changed` before touching data; a save that passes the compatibility check is applied, then the client refreshes. Test items are report rows, not template content: a template apply never adds or removes item rows directly; it deactivates the rows under a removed form or sub-form.

## Caps and validation

| Cap | Value | Code |
|---|---|---|
| Image | 20 MB, JPEG/PNG/HEIC (HEIC converted client-side) | `file_too_large`, `unsupported_media` |
| Video | 500 MB, 10 minutes, MP4/MOV | `file_too_large`, `video_too_long`, `unsupported_media` |
| Inbox screenshot | PNG up to 20 MB | same |
| Oversize refusal | before the body is read (declared size) | 413 |
| Item save validation | per column data type, permitted values, required | 422 `validation_error` |

## Idempotency and conflicts

| Mechanism | Where | Behaviour |
|---|---|---|
| `Idempotency-Key` | `POST /inbox/capture` | same key returns the same `inbox_id` with the stored file; same key with different bytes returns 409 `idem_conflict` |
| `expected_revision` | `PUT /items/{itemId}/values` | mismatch returns 409 `revision_conflict` with `current`; a refused save changes nothing |
| `expected` template version | `POST /reports/{reportId}/template/apply` | older base returns 409 `config_changed` |
| Soft delete | items and schema elements | marked inactive with actor and time; data and relationships retained |

## Build order

1. Auth, error shape, setup, schema, repository (P1).
2. Report list, create, template store (P2 start).
3. Builder payload contract, builder routes, template save (P2).
4. Execution navigation, item save, revision conflict (P3).
5. Evidence upload, tree, soft remove (P3).
6. Form completion and progress (P3).
7. Inbox, attach, capture trigger client and request store (P4).
8. Client guards: unsaved changes, connection loss; SCADA trigger controls (P4).
9. Docx generation (P5).
10. Template-change detection, compatibility check, concurrency hardening (P6).

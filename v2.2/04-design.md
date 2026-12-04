# Design

Screens, flows, sequences, states and failure behaviour for R1. The route and payload text is normative in `architecture/architecture-v1-interface-spec.md`; the shapes are normative in `architecture/contracts/`.

## Screens

| # | Screen | Purpose | Routes used |
|---|---|---|---|
| SC1 | Login | Sign in; validation message on failure | `POST /auth/login` |
| SC2 | Report list | List with filters, status, progress; entry to create and open | `GET /reports` |
| SC3 | Create report | Report info + template select (existing or empty); the report row is created after Save Configuration | `GET /templates` |
| SC4 | Schema configuration (builder) | Hierarchy tree; section editor (number, name, sequence, fields, narrative: objectives/procedures/acceptance criteria); form editor (number, name, sequence, headers, columns, remarks, evidence, signature); page setup (default orientation, per-section or per-form landscape override); pending changes retained while navigating | pending client state; `GET /templates/{templateId}`, `POST /templates` |
| SC5 | Structure preview | Computed structure before generation; save the template and create the report; impact dialog on modify | `POST /templates`, `POST /reports`, `POST /templates/preview`, `POST /reports/{id}/template/impact` |
| SC6 | Report details | Code, description, status, progress; sections in sequence; entry to Modify Template, Modify Items, Generate | `GET /reports/{id}`, `GET /reports/{id}/docx` |
| SC7 | Section page | Forms in sequence with status and progress | `GET /reports/{id}/sections/{sectionId}` |
| SC8 | Form page | Sub-form list (if any) or item list; completion controls | `GET /forms/{formId}`, `GET /subforms/{subFormId}`, `POST /forms/{formId}/complete`, `POST /forms/{formId}/reopen` |
| SC9 | Item screen | Source info, editable controls, remarks, Site and SCADA evidence areas, SCADA Start/Stop Recording controls, capture-tool trigger controls, Save, next/previous | `GET /items/{itemId}`, `PUT /items/{itemId}/values`, `POST /evidence`, `DELETE /evidence/{evidenceId}`, `GET /evidence/{evidenceId}/file`, `POST /capture-requests` |
| SC10 | Inbox panel | Unconsumed capture-tool files; attach or discard | `GET /inbox`, `POST /inbox/{inboxItemId}/attach`, `DELETE /inbox/{inboxItemId}` |
| SC11 | Item search | Consolidated search and filter; returns to retained position | `GET /reports/{id}/items/search` |
| SC12 | Test item rows editor | Add, modify, remove, sequence items; `prefill_required` flags | `POST /forms/{formId}/items`, `PUT /items/{itemId}`, `DELETE /items/{itemId}` |
| SC13 | Modify Template | Builder reopened on the current structure; impact preview; confirm; apply with `base_version` | `GET /templates/{templateId}`, `GET /templates/{templateId}/versions`, `POST /reports/{id}/template/impact`, `POST /reports/{id}/template/apply` |
| SC14 | Menu bar | Engineer name, Logout, connection status, config-change banner | `GET /me`, `POST /auth/logout`, `GET /reports/{id}/version` |

## Flows

### F1 — Create a SAT report (S3)

1. From SC2, the engineer opens SC3 and enters Project Code, SAT Report Code, SAT Report Description.
2. Mandatory validation runs first (client) and is re-checked on the server; a duplicate code is refused at create time, after Save Configuration, with 409 `duplicate_report_code`, and the field stays editable.
3. The engineer selects a template (its structure loads into the builder for review) or chooses an empty structure.
4. Proceed to SC4 with the entered values retained; Cancel before Save Configuration returns to SC2 and creates nothing.
5. Save Configuration creates the template version (`POST /templates`); then `POST /reports` creates the report and links it to that version. A new report is created only after Save Configuration.

### F2 — Build the schema and save the template (S4, S5)

1. SC4 shows the hierarchy: sections → forms → (headers, columns, remarks, evidence, signature) plus section narrative and page setup. The engineer adds, modifies, removes and sequences elements; removals with children show the affected child configurations and ask for confirmation.
2. Data types are `text`, `number`, `date`, `boolean`, `select`. A `select` column requires its permitted values. A column or field is marked predefined (fixed value, rendered read-only) or result (execution input), and optionally editable or read-only. Each column carries `required` (needed for Ready) and `prefill_required` (a source value must exist before execution). Section narrative collects objectives, procedures and acceptance criteria; page setup sets portrait by default with an optional landscape override per section or form.
3. Evidence rules are set per form: enabled/disabled for Site and for SCADA, each bound to `form` or `item` level.
4. The signature placeholder is set per form: enabled/disabled with a label. It is layout only.
5. Remarks are set per form: enabled/disabled.
6. Sub-forms may be added under a form when needed; they carry their own item lists.
7. Test item rows are report rows, configured after generation in SC12 against the form's columns (F9). A `prefill_required` column flags items that lack it.
8. Preview (SC5) computes the structure from the pending payload before generation, through `POST /templates/preview`.
9. Save Configuration validates the payload against `architecture/contracts/template.schema.json` and creates a new immutable `template_version` (`POST /templates`). For a new report, `POST /reports` then creates the report and links the version; for an existing report, `POST /reports/{id}/template/apply` applies the change.

### F3 — Modify a template that a report uses (S5)

1. From SC6, Modify Template reopens SC4 on the current version's payload.
2. Changes stay pending until Save Configuration.
3. Before applying, the impact dry-run names removed columns, the items deactivated under removed forms/sub-forms, the affected items and the evidence folders that will move to `_Removed/`.
4. The engineer confirms destructive changes; the apply sends `base_version` and the payload, creates the next version, soft-deactivates removed columns and the items under removed forms/sub-forms, keeps their data, and moves deactivated item evidence folders to `<Form>/_Removed/<ItemNo>_<Tag>/`. A stale base returns 409 `config_changed`.
5. Other engineers working on the report see the version change through the poller (F8 of execution = S12).

### F4 — Execute: navigate and save results (S7)

1. SC6 → SC7 (section) → SC8 (form; sub-form list if present, else item list) → SC9 (item).
2. SC9 renders the item per the confirmed schema: read-only source information (tag, name, description), one control per editable column by data type and permitted values, remarks area if enabled.
3. Save sends the values with `expected_revision`. Valid but incomplete entries save as In Progress. A validation failure returns the offending column ids and changes nothing.
4. A stale revision returns 409 `revision_conflict` with `current`; the client reloads the item, shows both versions of the affected values, and the engineer re-applies and saves again. No claim, no lease.
5. Saving evidence only preserves results; saving results only preserves evidence.
6. A failed save retains the previously saved information and offers retry.
7. Next/previous navigation retains list position and search state.

### F5 — Site evidence (S8)

1. The Site evidence area appears at the configured level (form or item), only when enabled.
2. Camera action opens the device camera through a file input; Upload picks a file. HEIC converts to JPEG client-side before upload.
3. Preview shows before confirm; Cancel discards the pending capture and leaves previously saved evidence untouched.
4. Multiple files are allowed. Each upload carries `kind`, `scope`, and the form or item id.
5. Remove is per file; the bytes move to the nearest `_Removed/` folder and the metadata is marked removed with actor and time.
6. Evidence saves independently of results (F4 rule 5).

### F6 — SCADA evidence and the capture inbox (S9)

1. The SCADA evidence area appears at the configured level, independently of the Site area.
2. Capture Screenshot takes a still of the selected screen or window; Start Recording begins a screen recording and shows a recording indicator; Stop Recording ends it. The recording and the screenshot are previewed with OK/Cancel before upload, then sent through `POST /evidence` with `kind=scada`. The browser capture API requires a secure context (O-11).
3. Where the browser or environment cannot capture the screen, the area says so and keeps Upload and the inbox available; in a remote-desktop session the engineer may capture the SCADA screen externally and upload the file.
4. The engineer may also trigger the external capture tool from the evidence area: Trigger Screenshot, Start Recording, Stop Recording — the same verbs as the in-app controls. The Hub generates a `request_id`, stores a request row (`sent`), and calls `POST /capture/requests` on the tool (`architecture/contracts/capture-trigger.md`). An unreachable or rejecting tool returns `502 capture_tool_unavailable` with the cause; in-app capture and upload stay available.
5. A triggered recording runs until Stop Recording or the tool's 10-minute cap. The tool posts the finished file to the inbox with the `request_id`; the request becomes `arrived` and links the inbox item. There is no auto-trigger, polling, retry or request expiry.
6. The engineer may also receive an untriggered file from the external capture tool and attach it from the inbox (SC10).
7. The inbox lists unconsumed files posted by the external tool, each with capture type, captured time, tool version, window title, note and the request id when triggered.
8. Attach binds the file as SCADA evidence to the configured level and marks the inbox item consumed. Discard moves the bytes to `_Discarded/`.
9. Multiple SCADA files are allowed per form or item; individual files can be removed like site evidence.


### F7 — Form completion (S10)

1. Item `Ready` is computed server-side on every save: required editable columns valid AND configured evidence rules satisfied.
2. When every active item of a form is Ready, the form shows `Ready to complete` (an offer).
3. Marking Complete is an explicit act; the gate is re-checked server-side and refuses with 409 `not_ready` listing `blocking_items` if the state moved.
4. Any values save or evidence change on a Complete form reopens it: the write response carries `form_reopened: true`, the form returns to Open, and its items leave `Complete` (they fall back to Ready or In progress as computed).
5. Progress counts Ready or Complete items; the report status derives from the forms.

### F8 — Template change while working (S12)

1. The client polls `GET /reports/{reportId}/version` on the item and form screens.
2. A newer version triggers a notification scoped to what changed: if it affects the current section, form, item or evidence area, the engineer is told immediately; otherwise the banner stays informational.
3. Sync Changes Now (with a confirmation that unsaved information will be discarded) refreshes to the latest structure; Continue Current Test keeps working with a visible banner.
4. On Save, the server checks compatibility: compatible information saves before the refresh; incompatible information returns 409 `incompatible_save` naming the affected columns, items or evidence, and nothing is overwritten or discarded.
5. A save whose item's form was superseded returns 409 `config_changed`; the client then offers the F8 choice.

### F9 — Configure test-item rows (S6)

1. From SC6, Modify Items opens SC12 on the report's form; items are report rows, not template content.
2. The editor shows the form's columns and the current items. The engineer adds, modifies, removes and sequences rows; each row gets a stable id and its configured evidence areas.
3. A column with `prefill_required` flags an item that lacks a source value; the engineer fills it or accepts the flag.
4. Removing an item with saved results or evidence asks for confirmation; the item is soft-deactivated, its evidence folder moves to `<Form>/_Removed/<ItemNo>_<Tag>/`, and its rows stay in the database.
5. Changes save to the report; they do not create a template version.

## Sequences

The full payload-level sequences live in `presentation/` (S01–S14 HTML), generated from `presentation/sources/`. This table is the map; where a presentation file disagrees with this table, the table wins until the source is fixed.

| # | Sequence | Covers | Screens |
|---|---|---|---|
| S1 | Sign in and sign out | auth, one role, session restart | SC1, SC14 |
| S2 | Open the report list and resume | `R1.3`, `R1.4`, `R1.22` | SC2 |
| S3 | Create a SAT report from a template or from empty | `R1.5–R1.8`, `R1.9` | SC3, SC4 |
| S4 | Build the schema: sections, narrative, fields, forms, headers, columns, remarks, evidence, signature, page orientation | `R1.8`, `R1.10–R1.17` | SC4 |
| S5 | Generate the structure, save the template, modify with impact | `R1.18–R1.20`, `R1.34` | SC5, SC6, SC13 |
| S6 | Configure test-item rows | `R1.21` | SC12 |
| S7 | Execute: navigate, enter results, save and merge | `R1.22–R1.26`, `R1.30` | SC6–SC9 |
| S8 | Site evidence: upload, tree placement, remove | `R1.27`, `R1.29` | SC9 |
| S9 | SCADA capture: record in the app, trigger the tool, or attach from the inbox | `R1.28`, `R70`, `R84` | SC9, SC10 |
| S10 | Form `Ready to complete`, `Complete`, reopen | the state model | SC8, SC9 |
| S11 | Generate the A4 docx and download | the report output | SC6 |
| S12 | Template change while working: detect, sync or continue, compatibility | `R1.33` | SC9, SC14 |
| S13 | Two engineers save the same item: revision conflict and merge | `R1.30.9–12` | SC9 |
| S14 | Install, accounts and tokens (inbox and capture tool) | setup | — |

Flows, not sequences (behaviour, drawn as step lists here, not payload traces):

- F-unsaved: the unsaved-changes guard (`R1.31`) — screen switches, back navigation, item selection, refresh, logout; Stay/Discard; failed save keeps protection on.
- F-offline: temporary connection loss (`R1.32`) — status shown, screen retained, server-dependent navigation prevented, save refused with the message and the edit retained, resume on reconnect without auto-refresh.
- F-softdelete: soft delete with existing data (`R1.34`) — exclude from lists, searches, progress and evidence; relationships retained.
- F-evidence-remove: evidence remove and replace — bytes move to `_Removed/`, metadata marked, other files untouched.
- F-impact: template impact preview — removed columns/items, affected items, evidence to move, then confirm.

## State machines

### Item

```
Not started --save values--> In progress --all required valid + evidence ok--> Ready
Ready --a rule breaks--> In progress
Ready --form marked Complete--> Complete
Complete --edit reopens the form--> Ready (recomputed; may fall back to In progress)
Not started / In progress / Ready / Complete --soft delete--> Deleted
```

### Form

```
Open --every active item Ready--> Ready to complete --engineer marks Complete--> Complete --edit on any item--> Open
Ready to complete --an item loses Ready--> Open
```

### Report (derived)

```
Not started -> In progress -> Ready to complete -> Complete
```

### Evidence file

```
uploaded -> active --(remove)--> removed (bytes in _Removed/)
```

## Rules (invariants)

| # | Rule |
|---|---|
| 1 | A `Save Configuration` always creates a new immutable `template_version`. No version is ever edited. |
| 2 | The report follows the latest template version. Pinning a version to a report is R2. |
| 3 | `column_id` is opaque and stable; removal deactivates, it never renumbers or deletes. |
| 4 | Nothing is physically deleted: soft delete for schema rows and items, `_Removed/` for evidence bytes. |
| 5 | Evidence bytes never enter the database; the row is metadata, the tree is the archive. |
| 6 | Evidence filenames follow `architecture/contracts/evidence-layout.md`; the `S…-F…-item` prefix is globally unique per report; the 8-char hash stops overwrites. |
| 7 | A values save with a stale `expected_revision` is refused with the current revision; no silent overwrite in either direction. |
| 8 | Form completion is a server-side gate; the client cannot mark a form Complete past a failing check. |
| 9 | An edit to any item of a Complete form reopens the form in the same transaction as the edit. |
| 10 | One activity row per state change; vocabulary closed in `architecture/contracts/activity-actions.md`. |
| 11 | `Idempotency-Key` on the inbox: same key + same bytes returns the same inbox id; same key + different bytes is 409. |
| 12 | Oversize uploads are refused before the body is read; media types outside the allowed set return 415. |
| 13 | HEIC converts to JPEG client-side; the server accepts JPEG/PNG/HEIC images and MP4/MOV video only. |
| 14 | The docx is generated on demand and streamed; it is never stored as an artefact. |
| 15 | The report includes every active form in the report; inactive (soft-deleted) content is excluded from the docx, lists, searches and progress. |
| 16 | Test items are report rows, not template content; a template apply deactivates items under removed forms/sub-forms and never creates or removes rows directly. |
| 17 | A column with `prefill_required` flags an item that lacks a source value; `required` is a separate Ready rule. |
| 18 | In-tool SCADA screenshot and screen recording use the browser capture API and require a secure context; when capture is unavailable, upload and inbox remain. |
| 19 | Triggered captures return through the inbox and attach manually; the Hub never auto-attaches, never retries a trigger and runs no request expiry — a request with no file stays `sent` for a screenshot and `recording` for a started recording in the request history. |

## Failure states

| Where | Failure | Behaviour |
|---|---|---|
| Save values | validation | 422 `validation_error` naming `column_ids`; nothing stored; unsaved-changes protection stays on |
| Save values | stale revision | 409 `revision_conflict` with `current`; client reloads and merges |
| Save values | config superseded | 409 `config_changed`; client offers Sync or Continue |
| Save values | incompatible with latest structure | 409 `incompatible_save` naming affected columns/items/evidence; nothing applied |
| Save network | Hub unreachable | connection banner; screen retained; save refused with the message; edit retained; resume on reconnect |
| Evidence upload | oversize | 413 before body read |
| Evidence upload | wrong media | 415 `unsupported_media` |
| Evidence upload | too-long video | 413 `video_too_long` |
| Evidence upload | unknown form/item | 404 `not_found`; nothing stored |
| Screen recording | capture unsupported or permission denied | message; the area keeps Upload and the inbox available |
| Screen recording | secure context missing | message naming the deployment cause; upload and inbox remain |
| Form complete | an item lost Ready state | 409 `not_ready` with `blocking_items` |
| Template apply | base version older | 409 `config_changed`; re-run the impact dry-run on the current version |
| Template apply | payload invalid | 422 `template_invalid` with the schema path |
| Inbox capture | same key, different bytes | 409 `idem_conflict` |
| Inbox attach | already consumed | 409 `inbox_consumed` |
| Trigger | tool unreachable, bad token or tool rejection | 502 `capture_tool_unavailable` with the cause; the request stays `sent` or `recording`; in-app capture and upload remain |
| Trigger | recording start while the tool already records | 502 `capture_tool_unavailable` with cause `already_recording` at press time |
| Trigger | stop without an active recording | 502 `capture_tool_unavailable` with cause `no_active_recording` |
| Any | unexpected exception | the one error shape, `internal_error`, no stack trace |

## Route coverage

| Route | Screen(s) | Sequence |
|---|---|---|
| `POST /auth/login` | SC1 | S1 |
| `POST /auth/logout` | SC14 | S1 |
| `GET /me` | SC14 | S1 |
| `GET /templates` | SC3 | S3 |
| `POST /templates` | SC4, SC5 | S4, S5 |
| `GET /templates/{templateId}` | SC4, SC13 | S4, S5 |
| `GET /templates/{templateId}/versions` | SC13 | S5 |
| `GET /reports` | SC2 | S2 |
| `POST /reports` | SC5 | S5 |
| `GET /reports/{reportId}` | SC6 | S2, S7 |
| `POST /templates/preview` | SC5 | S4, S5 |
| `POST /reports/{reportId}/template/impact` | SC5, SC13 | S5 |
| `POST /reports/{reportId}/template/apply` | SC13 | S5, S12 |
| `GET /reports/{reportId}/version` | SC14 (poller) | S12 |
| `GET /reports/{reportId}/activity` | — (API only) | — |
| `GET /reports/{reportId}/sections/{sectionId}` | SC7 | S7 |
| `GET /forms/{formId}` | SC8 | S7, S10 |
| `GET /subforms/{subFormId}` | SC8 | S7 |
| `GET /items/{itemId}` | SC9 | S7 |
| `PUT /items/{itemId}/values` | SC9 | S7, S12, S13 |
| `GET /reports/{reportId}/items/search` | SC11 | S7 |
| `POST /forms/{formId}/items` | SC12 | S6 |
| `PUT /items/{itemId}` | SC12 | S6 |
| `DELETE /items/{itemId}` | SC12 | S6 |
| `POST /evidence` | SC9 | S8, S9 |
| `GET /evidence/{evidenceId}/file` | SC9 | S8, S9 |
| `DELETE /evidence/{evidenceId}` | SC9 | S8 |
| `POST /forms/{formId}/complete` | SC8 | S10 |
| `POST /forms/{formId}/reopen` | SC8 | S10 |
| `POST /inbox/capture` | external tool | S9 |
| `POST /capture-requests` | SC9 | S9 |
| `GET /inbox` | SC10 | S9 |
| `POST /inbox/{inboxItemId}/attach` | SC10 | S9 |
| `DELETE /inbox/{inboxItemId}` | SC10 | S9 |
| `GET /reports/{reportId}/docx` | SC6 | S11 |

All 35 routes are covered by a screen and a sequence except `GET /reports/{reportId}/activity`, which is read-only API with no screen. It does not appear in the S7 sequence.

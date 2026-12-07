# Design

Screens, flows, sequences, states and failure behaviour for R1. The route and payload text is normative in `§ Interfaces`; the shapes, the payload schema and the seed fixtures are normative in `§ Data shapes`; the error codes are normative in `§ Errors`.

## Screens

| ID | Screen | Purpose | Routes used |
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

Each flow below carries its own payload trace. The step lists stay authoritative; where a diagram and its steps disagree the step list wins. The actors are the engineer, the Hub and the external capture tool; the inbox steps run on the Hub.

### F1 — Create a SAT report (S3)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: GET /templates (SC3 list)
  Hub-->>Engineer: 200 templates
  Engineer->>Hub: GET /templates/{templateId} (load for review)
  Hub-->>Engineer: 200 payload
  Engineer->>Hub: POST /templates (Save Configuration)
  Hub-->>Engineer: 201 template version
  Engineer->>Hub: POST /reports (link version)
  alt duplicate code
    Hub-->>Engineer: 409 duplicate_report_code, field stays editable
  else created
    Hub-->>Engineer: 201 report
  end
```

1. From SC2, the engineer opens SC3 and enters Project Code, SAT Report Code, SAT Report Description.
2. Mandatory validation runs first (client) and is re-checked on the server; a duplicate code is refused at create time, after Save Configuration, with 409 `duplicate_report_code`, and the field stays editable.
3. The engineer selects a template (its structure loads into the builder for review) or chooses an empty structure.
4. Proceed to SC4 with the entered values retained; Cancel before Save Configuration returns to SC2 and creates nothing.
5. Save Configuration creates the template version (`POST /templates`); then `POST /reports` creates the report and links it to that version. A new report is created only after Save Configuration.

### F2 — Build the schema and save the template (S4, S5)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: POST /templates/preview (SC5)
  alt invalid payload
    Hub-->>Engineer: 422 template_invalid with schema_path
  else computed
    Hub-->>Engineer: 200 computed structure
  end
  Engineer->>Hub: POST /templates (Save Configuration)
  alt invalid payload
    Hub-->>Engineer: 422 template_invalid
  else saved
    Hub-->>Engineer: 201 template version
  end
  alt new report
    Engineer->>Hub: POST /reports (link version)
    Hub-->>Engineer: 201 report
  else existing report
    Engineer->>Hub: POST /reports/{id}/template/apply with base_version
    Hub-->>Engineer: 200 new version
  end
```

1. SC4 shows the hierarchy: sections → forms → (headers, columns, remarks, evidence, signature) plus section narrative and page setup. The engineer adds, modifies, removes and sequences elements; removals with children show the affected child configurations and ask for confirmation.
2. Data types are `text`, `number`, `date`, `boolean`, `select`. A `select` column requires its permitted values. A column or field is marked predefined (fixed value, rendered read-only) or result (execution input), and optionally editable or read-only. Each column carries `required` (needed for Ready) and `prefill_required` (a source value must exist before execution). Section narrative collects objectives, procedures and acceptance criteria; page setup sets portrait by default with an optional landscape override per section or form.
3. Evidence rules are set per form: enabled/disabled for Site and for SCADA, each bound to `form` or `item` level.
4. The signature placeholder is set per form: enabled/disabled with a label. It is layout only.
5. Remarks are set per form: enabled/disabled.
6. Sub-forms may be added under a form when needed; they carry their own item lists.
7. Test item rows are report rows, configured after generation in SC12 against the form's columns (F9). A `prefill_required` column flags items that lack it.
8. Preview (SC5) computes the structure from the pending payload before generation, through `POST /templates/preview`.
9. Save Configuration validates the payload against the schema in `§ Data shapes` and creates a new immutable `template_version` (`POST /templates`). For a new report, `POST /reports` then creates the report and links the version; for an existing report, `POST /reports/{id}/template/apply` applies the change.

### F3 — Modify a template that a report uses (S5)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: POST /reports/{id}/template/impact (dry-run)
  Hub-->>Engineer: 200 removed_columns, deactivated_items, evidence_to_move
  Engineer->>Hub: POST /reports/{id}/template/apply with base_version and payload
  alt stale base
    Hub-->>Engineer: 409 config_changed
  else applied
    Hub-->>Engineer: 200 new version, evidence moved to _Removed/
  end
```

1. From SC6, Modify Template reopens SC4 on the current version's payload.
2. Changes stay pending until Save Configuration.
3. Before applying, the impact dry-run names removed columns, the items deactivated under removed forms/sub-forms, the affected items and the evidence folders that will move to `_Removed/`.
4. The engineer confirms destructive changes; the apply sends `base_version` and the payload, creates the next version, soft-deactivates removed columns and the items under removed forms/sub-forms, keeps their data, and moves deactivated item evidence folders to `<Form>/_Removed/<ItemNo>_<Tag>/`. A stale base returns 409 `config_changed`.
5. Other engineers working on the report see the version change through the poller (F8 of execution = S12).

### F4 — Execute: navigate and save results (S7)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: GET /reports/{id}/sections/{sectionId} (SC7)
  Hub-->>Engineer: 200 forms with status
  Engineer->>Hub: GET /forms/{formId} (SC8)
  Hub-->>Engineer: 200 items with status
  Engineer->>Hub: GET /items/{itemId} (SC9)
  Hub-->>Engineer: 200 values, revision
  Engineer->>Hub: PUT /items/{itemId}/values with expected_revision
  alt refused
    Hub-->>Engineer: 422 validation_error, or 409 revision_conflict, config_changed, incompatible_save
  else saved
    Hub-->>Engineer: 200 revision, Ready recomputed
  end
```

1. SC6 → SC7 (section) → SC8 (form; sub-form list if present, else item list) → SC9 (item).
2. SC9 renders the item per the confirmed schema: read-only source information (tag, name, description), one control per editable column by data type and permitted values, remarks area if enabled.
3. Save sends the values with `expected_revision`. Valid but incomplete entries save as In Progress. A validation failure returns the offending column ids and changes nothing.
4. A stale revision returns 409 `revision_conflict` with `current`; the client reloads the item, shows both versions of the affected values, and the engineer re-applies and saves again. No claim, no lease.
5. Saving evidence only preserves results; saving results only preserves evidence.
6. A failed save retains the previously saved information and offers retry.
7. Next/previous navigation retains list position and search state.

### F5 — Site evidence (S8)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Note over Engineer: preview, Cancel discards pending capture
  Engineer->>Hub: POST /evidence kind site with scope and form or item id
  alt refused
    Hub-->>Engineer: 413 file_too_large or video_too_long, or 415 unsupported_media, or 404 not_found
  else stored
    Hub-->>Engineer: 201 evidence path and filename
  end
  Engineer->>Hub: DELETE /evidence/{evidenceId} (remove per file)
  Hub-->>Engineer: 200 bytes to _Removed/, metadata marked removed
```

1. The Site evidence area appears at the configured level (form or item), only when enabled.
2. Camera action opens the device camera through a file input; Upload picks a file. HEIC converts to JPEG client-side before upload.
3. Preview shows before confirm; Cancel discards the pending capture and leaves previously saved evidence untouched.
4. Multiple files are allowed. Each upload carries `kind`, `scope`, and the form or item id.
5. Remove is per file; the bytes move to the nearest `_Removed/` folder and the metadata is marked removed with actor and time.
6. Evidence saves independently of results (F4 rule 5).

### F6 — SCADA evidence and the capture inbox (S9)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  participant Tool as External capture tool
  Engineer->>Hub: POST /evidence kind scada (in-app screenshot or recording)
  Hub-->>Engineer: 201 evidence
  Engineer->>Hub: POST /capture-requests (trigger screenshot or start or stop)
  alt tool failure
    Hub-->>Engineer: 502 capture_tool_unavailable, in-app capture and upload stay available
  else triggered
    Hub->>Tool: POST /capture/requests with request_id
    Tool->>Hub: POST /inbox/capture with request_id
    Hub-->>Engineer: 201 request sent or recording
  end
  Engineer->>Hub: GET /inbox (unconsumed files)
  Hub-->>Engineer: 200 inbox items with request_id when triggered
  Engineer->>Hub: POST /inbox/{inboxItemId}/attach as SCADA evidence
  Hub-->>Engineer: 201 evidence, inbox consumed
  Engineer->>Hub: DELETE /inbox/{inboxItemId} (discard, optional)
  Hub-->>Engineer: 204 bytes to _Discarded/
```

1. The SCADA evidence area appears at the configured level, independently of the Site area.
2. Capture Screenshot takes a still of the selected screen or window; Start Recording begins a screen recording and shows a recording indicator; Stop Recording ends it. The recording and the screenshot are previewed with OK/Cancel before upload, then sent through `POST /evidence` with `kind=scada`. The browser capture API requires a secure context (O11).
3. Where the browser or environment cannot capture the screen, the area says so and keeps Upload and the inbox available; in a remote-desktop session the engineer may capture the SCADA screen externally and upload the file.
4. The engineer may also trigger the external capture tool from the evidence area: Trigger Screenshot, Start Recording, Stop Recording — the same verbs as the in-app controls. The Hub generates a `request_id`, stores a request row (`sent`), and calls the tool's trigger endpoint (`§ Interfaces`, capture trigger). An unreachable or rejecting tool returns `502 capture_tool_unavailable` with the cause; in-app capture and upload stay available.
5. A triggered recording runs until Stop Recording or the tool's 10-minute cap. The tool posts the finished file to the inbox with the `request_id`; the request becomes `arrived` and links the inbox item. There is no auto-trigger, polling, retry or request expiry.
6. The engineer may also receive an untriggered file from the external capture tool and attach it from the inbox (SC10).
7. The inbox lists unconsumed files posted by the external tool, each with capture type, captured time, tool version, window title, note and the request id when triggered.
8. Attach binds the file as SCADA evidence to the configured level and marks the inbox item consumed. Discard moves the bytes to `_Discarded/`.
9. Multiple SCADA files are allowed per form or item; individual files can be removed like site evidence.


### F7 — Form completion (S10)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: POST /forms/{formId}/complete (explicit act)
  alt gate fails
    Hub-->>Engineer: 409 not_ready with blocking_items
  else gate passes
    Hub-->>Engineer: 200 Complete
  end
  Engineer->>Hub: PUT values or POST evidence on Complete form (edit)
  Hub-->>Engineer: 200 with form_reopened true, form returns to Open
```

1. Item `Ready` is computed server-side on every save: required editable columns valid AND configured evidence rules satisfied.
2. When every active item of a form is Ready, the form shows `Ready to complete` (an offer).
3. Marking Complete is an explicit act; the gate is re-checked server-side and refuses with 409 `not_ready` listing `blocking_items` if the state moved.
4. Any values save or evidence change on a Complete form reopens it: the write response carries `form_reopened: true`, the form returns to Open, and its items leave `Complete` (they fall back to Ready or In progress as computed).
5. Progress counts Ready or Complete items; the report status derives from the forms.

### F8 — Template change while working (S12)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: GET /reports/{reportId}/version (poller on item and form screens)
  Hub-->>Engineer: 200 template_version
  alt affects current area
    Note over Engineer: immediate notice
  else unrelated
    Note over Engineer: informational banner
  end
  Note over Engineer: Sync Changes Now discards unsaved info, Continue keeps banner
  Engineer->>Hub: PUT /items/{itemId}/values after change
  alt incompatible or superseded
    Hub-->>Engineer: 409 incompatible_save, or 409 config_changed, nothing overwritten
  else compatible
    Hub-->>Engineer: 200 saved before refresh
  end
```

1. The client polls `GET /reports/{reportId}/version` on the item and form screens.
2. A newer version triggers a notification scoped to what changed: if it affects the current section, form, item or evidence area, the engineer is told immediately; otherwise the banner stays informational.
3. Sync Changes Now (with a confirmation that unsaved information will be discarded) refreshes to the latest structure; Continue Current Test keeps working with a visible banner.
4. On Save, the server checks compatibility: compatible information saves before the refresh; incompatible information returns 409 `incompatible_save` naming the affected columns, items or evidence, and nothing is overwritten or discarded.
5. A save whose item's form was superseded returns 409 `config_changed`; the client then offers the F8 choice.

### F9 — Configure test-item rows (S6)

```mermaid
sequenceDiagram
  participant Engineer as Engineer
  participant Hub as Hub
  Engineer->>Hub: POST /forms/{formId}/items (add rows)
  Hub-->>Engineer: 201 items with stable ids
  Engineer->>Hub: PUT /items/{itemId} (modify or sequence)
  Hub-->>Engineer: 200 item
  Engineer->>Hub: DELETE /items/{itemId} (remove with confirm)
  Hub-->>Engineer: 200 soft-deactivated, evidence to _Removed/, no template version
```

1. From SC6, Modify Items opens SC12 on the report's form; items are report rows, not template content.
2. The editor shows the form's columns and the current items. The engineer adds, modifies, removes and sequences rows; each row gets a stable id and its configured evidence areas.
3. A column with `prefill_required` flags an item that lacks a source value; the engineer fills it or accepts the flag.
4. Removing an item with saved results or evidence asks for confirmation; the item is soft-deactivated, its evidence folder moves to `<Form>/_Removed/<ItemNo>_<Tag>/`, and its rows stay in the database.
5. Changes save to the report; they do not create a template version.

## Sequences

This table is the sequence map; each payload-level trace is the route contract it exercises in `§ Interfaces`.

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

Two of these are graphs a list reads badly: the item machine falls back
(`Ready --> In progress`) and the form machine reopens (`Form complete --> Form open`). The
blocks and the step lists below them are the same transitions in words; where the two disagree
the step list wins, and the block is corrected beside it.

Item:

```mermaid
stateDiagram-v2
  [*] --> Not_started
  Not_started --> In_progress: save values
  In_progress --> Ready: gate met
  Ready --> In_progress: requirement breaks
  Ready --> Complete: form marked Complete
  Complete --> Ready: edit reopens (recomputed)
  Not_started --> Deleted: soft delete
  In_progress --> Deleted: soft delete
  Ready --> Deleted: soft delete
  Complete --> Deleted: soft delete
```

Form:

```mermaid
stateDiagram-v2
  [*] --> Form_open
  Form_open --> Ready_to_complete: all items Ready
  Ready_to_complete --> Form_open: item loses Ready
  Ready_to_complete --> Form_complete: marks Complete
  Form_complete --> Form_open: edit reopens
```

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

A one-way list, so no picture: the report status is computed from its forms and never cycles.

R1 has four report states. Archive, unarchive and template pinning add states in a later
release; they are not part of this delivery and do not appear in the R1 machine.

```
Not started -> In progress -> Ready to complete -> Complete
```

### Evidence file

A one-way list with one exit, so no picture.

```
uploaded -> active --(remove)--> removed (bytes in _Removed/)
```

## Permissions

One `engineer` role, checked once per route. The capture tool is not a user: it holds a
bearer token that only `POST /inbox/capture` accepts. There is no admin role and no per-project
membership in R1.

| Action | anonymous | engineer | capture tool (bearer token) |
|---|---|---|---|
| sign in | yes | — | no |
| report list, report details, execution screens | no | yes | no |
| builder, template save and apply | no | yes | no |
| item values and evidence save | no | yes | no |
| attach or discard an inbox item | no | yes | no |
| trigger a capture through the tool | no | yes | no |
| post a capture file to the inbox | no | no | yes |
| read or change accounts | no | no | no |

## Rules and limits

`Source` is the requirement or contract the rule comes from, so a rule that
cannot cite one is a preference rather than an invariant.

| # | Rule and limit | Source |
|---|---|---|
| 1 | A `Save Configuration` always creates a new immutable `template_version`. No version is ever edited. | R30 |
| 2 | The report follows the latest template version. Pinning a version to a report is R2. | R30, `03 § Pinned decisions` |
| 3 | `column_id` is opaque and stable; removal deactivates, it never renumbers or deletes. | R31, R32 |
| 4 | Nothing is physically deleted: soft delete for schema rows and items, `_Removed/` for evidence bytes. | R34, R47 |
| 5 | Evidence bytes never enter the database; the row is metadata, the tree is the archive. | R47, `03 § Data` |
| 6 | Evidence filenames follow the rule in `§ Data shapes`; the `S…-F…-item` prefix is globally unique per report; the 8-char hash stops overwrites. | R47, `§ Data shapes` |
| 7 | A values save with a stale `expected_revision` is refused with the current revision; no silent overwrite in either direction. | R49 |
| 8 | Form completion is a server-side gate; the client cannot mark a form Complete past a failing check. | R50 |
| 9 | An edit to any item of a Complete form reopens the form in the same transaction as the edit. | R50 |
| 10 | One activity row per state change; the vocabulary is closed in `§ Activity vocabulary`. | R73 |
| 11 | `Idempotency-Key` on the inbox: same key + same bytes returns the same inbox id; same key + different bytes is 409. On `POST /evidence` the same key returns the same evidence id and stores one file. | R70, `§ Interfaces` |
| 12 | Oversize uploads are refused before the body is read; media types outside the allowed set return 415. | R82 |
| 13 | HEIC converts to JPEG client-side; the server accepts JPEG/PNG/HEIC images and MP4/MOV video only. | R82 |
| 14 | The docx is generated on demand and streamed; it is never stored as an artefact. | R72 |
| 15 | The report includes every active form in the report; inactive (soft-deleted) content is excluded from the docx, lists, searches and progress. | R71, A9 |
| 16 | Test items are report rows, not template content; a template apply deactivates items under removed forms/sub-forms and never creates or removes rows directly. | R33 |
| 17 | A column with `prefill_required` flags an item that lacks a source value; `required` is a separate Ready rule. | R33 |
| 18 | In-tool SCADA screenshot and screen recording use the browser capture API and require a secure context; when capture is unavailable, upload and inbox remain. | R46 |
| 19 | Triggered captures return through the inbox and attach manually; the Hub never auto-attaches, never retries a trigger and runs no request expiry — a request with no file stays `sent` for a screenshot and `recording` for a started recording in the request history. | R84, `§ Interfaces` |
| 20 | A triggered capture requires the item's `scada_target`, stored from the imported report; without it the Hub refuses the trigger with 422 `validation_error` naming the item and never calls the tool. | R84, `03 § Data` |
| 21 | A stored template payload is never rewritten. A later schema version adds fields; a reader handles every version it may be handed, and a new save writes the current one. | R30, R31 |


### Activity vocabulary

One `activity` row per state change, with server time, actor, entity, entity id, action and detail JSON. Per-record attribution (`created_by`, `updated_by`, `removed_by` and timestamps) is on the record itself, not only in the log. No audit UI in R1 (R73).

| Entity | Action | When |
|---|---|---|
| `report` | `create` | a SAT report is created |
| `template` | `save` | a `Save Configuration` creates a new immutable version |
| `item` | `save` | values or remarks saved |
| `evidence` | `attach` | a file is uploaded or attached from the inbox |
| `evidence` | `remove` | a file is soft-removed |
| `form` | `complete` | the form is marked Complete |
| `form` | `reopen` | the form is reopened (explicitly or by an edit) |
| `report` | `generate` | the docx is generated |
| `item` | `delete` | an item is soft-deleted |
| `schema` | `delete` | a schema element (section/form/column/sub-form) is soft-deactivated |
| `inbox` | `discard` | an inbox file is discarded |

That is 11 entity/action pairs across 9 actions. The list is closed for R1; a later release
that adds a state change, such as archive, pin or share, extends it with that action when the
release lands. The detail JSON carries what the reviewer needs: for `item.save` the changed `column_id`s and the new revision; for `evidence.attach` the path and filename; for `schema.delete` the affected child ids; for `report.generate` the template version used.

Capture requests (R84) are not activity-logged: the `capture_request` table is their own history (state `sent`/`recording` → `arrived`, `stopped_at`).


## Interfaces

The contract a caller implements against, for every interface this delivery adds. Every error response uses the one shape in `§ Errors`; no other shape, no stack trace. Who may call what is in `03 § Auth`; the state machines are in `§ State machines`; the caps behind the 413/415 refusals are in `03 § NFR numbers` and `§ Rules and limits`.

### Conventions

- Ids are a type prefix plus a UUIDv7: `prj_`, `rpt_`, `tpl_`, `tpv_`, `sec_`, `frm_`, `sbf_`, `itm_`, `evd_`, `ibx_`, `crq_`, `act_`, `usr_`. Server-generated except where noted.
- Every error response is `{"error":{"code","message","details"}}` with a code from `§ Errors`. No other shape, no stack trace.
- Times are ISO 8601 UTC. Evidence filenames use `yyyyMMdd-HHmmss` local site time (`§ Data shapes`); the docx download filename uses `yyyyMMdd-HHmm`.
- `column_id` is an opaque stable string inside the template payload. It is never renumbered; a removed column is deactivated, not deleted.
- All state-changing routes write one activity row.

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
| `POST /templates/preview` | preview the configured structure before generation (O6); no report exists yet | `{payload}` (pending builder state) | `200 {"sections":[... computed structure ...]}` | 422 `template_invalid` |

The payload validates against the payload schema in `§ Data shapes` on every save. A save always creates a new immutable version; nothing edits a version.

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
| `POST /evidence` | upload site or SCADA evidence | multipart: `file`, `kind` (`site`/`scada`), `scope` (`form`/`item`), `form_id` or `item_id`, `captured_at`; header `Idempotency-Key` absorbs a retried upload | `201 {"evidence_id","path","filename"}` | 413 `file_too_large`, 413 `video_too_long`, 415 `unsupported_media`, 404 `not_found`, 409 `idem_conflict` |
| `GET /evidence/{evidenceId}/file` | preview or download the stored bytes | — | `200` file stream | 404 |
| `DELETE /evidence/{evidenceId}` | soft remove: metadata marked, bytes moved to the nearest `_Removed/` | — | `200` | 404 |

In-tool SCADA screenshot and screen recording capture runs in the browser and uploads through `POST /evidence` with `kind=scada`; no separate recording route exists. The capture API requires a secure context; (O11).

### Capture trigger (Hub → external tool)

| Route | Purpose | Request | Success | Errors |
|---|---|---|---|---|
| `POST /capture-requests` | trigger the external capture tool: screenshot, or start/stop a recording; the Hub adds the item's stored `scada_target` to the tool call | `{capture_kind}` (`screenshot`/`recording_start`/`recording_stop`), `scope` (`form`/`item`), `form_id` or `item_id`, `request_id` (required for `recording_stop`: the id the start returned) | `201 {"request_id","capture_kind","state"}` — `sent` for a screenshot, `recording` for a start | 404 `not_found`, 422 `validation_error` (including an item with no `scada_target`), 502 `capture_tool_unavailable` (details name the cause: unreachable, bad token, already recording, no active recording, capture source unavailable, tool error) |

The Hub generates the `request_id` (`crq_` prefix), stores a request row, and calls the tool endpoint fixed under `On the tool` below. The call carries the item's stored `scada_target`; an item with no target is refused with 422 `validation_error` naming the item and the tool is not called. The tool posts the finished file back through the inbox route below with the `request_id` metadata; the request becomes `arrived` and the file attaches manually from the inbox like any other. There is no auto-trigger, no polling, no retry and no request expiry; a request with no file stays `sent` for a screenshot and `recording` for a started recording in the request history.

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

#### On the tool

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
| `scada_target` | yes for `screenshot` and `recording_start` | the screen or tag the tool must open for this item, taken from the item's stored mapping; the tool changes to it and verifies the screen before capturing |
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

#### Recording cap

The tool stops a recording automatically at 10 minutes when the stop request has not arrived. This is the same bound as the video cap (`§ Errors`, `video_too_long`); the posted file obeys the inbox limits.

#### Return path

The tool posts the finished file to `POST /inbox/capture` with the triggering `request_id` as a metadata field (`§ Interfaces`). The Hub marks the matching request `arrived` and links the inbox item. Attach and discard behaviour is unchanged: the engineer attaches manually like any inbox file.

### Idempotency and conflicts

| Mechanism | Where | Behaviour |
|---|---|---|
| `Idempotency-Key` | `POST /inbox/capture` | same key returns the same `inbox_id` with the stored file; same key with different bytes returns 409 `idem_conflict` |
| `Idempotency-Key` | `POST /evidence` | same key returns the same `evidence_id` and one stored file; same key with different bytes returns 409 `idem_conflict` |
| `expected_revision` | `PUT /items/{itemId}/values` | mismatch returns 409 `revision_conflict` with `current`; a refused save changes nothing |
| `expected` template version | `POST /reports/{reportId}/template/apply` | older base returns 409 `config_changed` |
| Soft delete | items and schema elements | marked inactive with actor and time; data and relationships retained |

## Errors

Normative. One shape, closed at these codes. A code used anywhere in the pack or the API that is not here fails the gate (`scripts/validate_pack.py`); a code here that is never returned is harmless but suspicious.

```json
{"error": {"code": "revision_conflict", "message": "human-readable", "details": {}}}
```

`details` carries exactly what the client needs to act. No stack trace, ever.

### Codes

| Code | HTTP | `details` | Raised by |
|---|---|---|---|
| `invalid_credentials` | 401 | `{}` | wrong username or password on login |
| `template_invalid` | 422 | `{schema_path: "..."}` | a template payload fails the schema in `§ Data shapes` |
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
## Data shapes

The shapes a work package implements against. `03 § Data` names each table and its key
fields; this section carries the template payload schema, the seed fixtures the setup
command loads, and the on-disk layouts. The schema and the fixtures are text inside the
pack on purpose, so the seal covers them and the changelog diff shows them.

### Template payload schema

The engineer-built template payload stored as an immutable `template_version`. Built in
the app; never hand-authored (R30). `POST /templates` and `POST /templates/preview`
validate against this schema on every save; a failure is 422 `template_invalid` with the
schema path.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://sit-hub.local/contracts/template.schema.json",
  "title": "SAT template payload",
  "description": "The engineer-built template payload stored as an immutable template_version. Built in the app; never hand-authored.",
  "type": "object",
  "required": ["schema_version", "name", "sections"],
  "additionalProperties": false,
  "properties": {
    "schema_version": { "const": 1 },
    "template_id": { "$ref": "#/$defs/id", "description": "Present after the first save" },
    "name": { "type": "string", "minLength": 1, "maxLength": 120 },
    "description": { "type": "string", "maxLength": 500 },
    "page": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "default_orientation": { "enum": ["portrait", "landscape"] },
        "overrides": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["scope", "scope_id", "orientation"],
            "additionalProperties": false,
            "properties": {
              "scope": { "enum": ["section", "form"] },
              "scope_id": { "type": "string" },
              "orientation": { "enum": ["portrait", "landscape"] }
            }
          }
        }
      }
    },
    "sections": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/section" } }
  },
  "$defs": {
    "id": { "type": "string", "pattern": "^[a-z0-9_-]{1,80}$" },
    "sequence": { "type": "integer", "minimum": 1 },
    "dataType": { "enum": ["text", "number", "date", "boolean", "select"] },
    "field": {
      "type": "object",
      "required": ["id", "name", "data_type", "sequence"],
      "additionalProperties": false,
      "properties": {
        "id": { "$ref": "#/$defs/id" },
        "name": { "type": "string", "minLength": 1, "maxLength": 120 },
        "data_type": { "$ref": "#/$defs/dataType" },
        "sequence": { "$ref": "#/$defs/sequence" },
        "predefined": { "type": "boolean", "default": false },
        "predefined_value": { "type": ["string", "number", "boolean", "null"] },
        "options": {
          "type": "array",
          "description": "Required when data_type is select",
          "items": { "type": "string" }
        }
      },
      "allOf": [
        {
          "if": { "properties": { "predefined": { "const": true } }, "required": ["predefined"] },
          "then": { "required": ["predefined_value"] }
        },
        {
          "if": { "properties": { "data_type": { "const": "select" } }, "required": ["data_type"] },
          "then": { "required": ["options"] }
        }
      ]
    },
    "column": {
      "type": "object",
      "required": ["id", "name", "data_type", "sequence", "role"],
      "additionalProperties": false,
      "properties": {
        "id": { "$ref": "#/$defs/id" },
        "name": { "type": "string", "minLength": 1, "maxLength": 120 },
        "data_type": { "$ref": "#/$defs/dataType" },
        "sequence": { "$ref": "#/$defs/sequence" },
        "role": { "enum": ["predefined", "result"], "description": "predefined = source/read-only content; result = execution input" },
        "editable": { "type": "boolean", "default": true, "description": "Applies to result columns during execution" },
        "required": { "type": "boolean", "default": false, "description": "Required for the item to reach Ready" },
        "prefill_required": { "type": "boolean", "default": false, "description": "A source value must exist for this column before execution; the item-rows editor flags items that lack it" },
        "default_value": { "type": ["string", "number", "boolean", "null"] },
        "options": { "type": "array", "items": { "type": "string" } }
      },
      "allOf": [
        {
          "if": { "properties": { "data_type": { "const": "select" } }, "required": ["data_type"] },
          "then": { "required": ["options"] }
        }
      ]
    },
    "evidence_rule": {
      "type": "object",
      "required": ["enabled", "level"],
      "additionalProperties": false,
      "properties": {
        "enabled": { "type": "boolean" },
        "level": { "enum": ["form", "item"], "description": "Where the evidence area lives" },
        "required_for_ready": { "type": "boolean", "default": false, "description": "At least one active file needed for the item/form to reach Ready" }
      }
    },
    "signature": {
      "type": "object",
      "required": ["enabled"],
      "additionalProperties": false,
      "properties": {
        "enabled": { "type": "boolean" },
        "label": { "type": "string", "maxLength": 120 },
        "lines": { "type": "integer", "minimum": 1, "maximum": 8, "default": 2 }
      }
    },
    "remarks": {
      "type": "object",
      "required": ["enabled"],
      "additionalProperties": false,
      "properties": {
        "enabled": { "type": "boolean" }
      }
    },
    "form_like": {
      "type": "object",
      "required": ["id", "form_no", "name", "sequence", "columns"],
      "additionalProperties": false,
      "properties": {
        "id": { "$ref": "#/$defs/id" },
        "form_no": { "type": "string", "minLength": 1, "maxLength": 20 },
        "name": { "type": "string", "minLength": 1, "maxLength": 120 },
        "sequence": { "$ref": "#/$defs/sequence" },
        "headers": { "type": "array", "items": { "$ref": "#/$defs/field" } },
        "columns": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/column" } },
        "remarks": { "$ref": "#/$defs/remarks" },
        "evidence": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "site": { "$ref": "#/$defs/evidence_rule" },
            "scada": { "$ref": "#/$defs/evidence_rule" }
          }
        },
        "signature": { "$ref": "#/$defs/signature" },
        "sub_forms": { "type": "array", "items": { "$ref": "#/$defs/form_like" } }
      }
    },
    "section": {
      "type": "object",
      "required": ["id", "section_no", "name", "sequence"],
      "additionalProperties": false,
      "properties": {
        "id": { "$ref": "#/$defs/id" },
        "section_no": { "type": "string", "minLength": 1, "maxLength": 20 },
        "name": { "type": "string", "minLength": 1, "maxLength": 120 },
        "sequence": { "$ref": "#/$defs/sequence" },
        "fields": { "type": "array", "items": { "$ref": "#/$defs/field" } },
        "narrative": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "objectives": { "type": "string" },
            "procedures": { "type": "string" },
            "acceptance_criteria": { "type": "string" }
          }
        },
        "forms": { "type": "array", "items": { "$ref": "#/$defs/form_like" } }
      }
    }
  }
}
```

### Seed template fixture

The pilot sample template the setup command seeds (R81, WP-1.1.6): two sections, one form
with a sub-form, one form without; item-level and form-level evidence rules; one signature
placeholder; section narrative; a landscape override on `frm_cx3_functional`; one
`prefill_required` column. Used by schema validation (WP-1.2.5), builder round-trip and
docx rendering (WP-1.5.1). Reference data: the real pilot sample replaces this fixture
without a code change.

```json
{
  "schema_version": 1,
  "name": "Pilot sample SAT template",
  "description": "Seeded pilot sample: two sections, one form with a sub-form, one form without. Editable by the engineer after seeding.",
  "page": {
    "default_orientation": "portrait",
    "overrides": [
      { "scope": "form", "scope_id": "frm_cx3_functional", "orientation": "landscape" }
    ]
  },
  "sections": [
    {
      "id": "sec_general",
      "section_no": "1",
      "name": "General Information",
      "sequence": 1,
      "fields": [
        { "id": "fld_project", "name": "Project Name", "data_type": "text", "sequence": 1, "predefined": true, "predefined_value": "Pilot Site Revamp" },
        { "id": "fld_date", "name": "Test Date", "data_type": "date", "sequence": 2, "predefined": false },
        { "id": "fld_engineer", "name": "Test Engineer", "data_type": "text", "sequence": 3, "predefined": false }
      ],
      "narrative": {
        "objectives": "Record the general information of the site acceptance test.",
        "procedures": "Fill in the test date and the responsible engineer before execution starts.",
        "acceptance_criteria": "All general fields are completed."
      },
      "forms": []
    },
    {
      "id": "sec_commissioning",
      "section_no": "3",
      "name": "Commissioning",
      "sequence": 2,
      "fields": [],
      "narrative": {
        "objectives": "Demonstrate that the commissioned instruments and loops behave as specified.",
        "procedures": "Execute each instrument check and loop test in sequence and record results with evidence.",
        "acceptance_criteria": "Every instrument check passes or carries an approved remark."
      },
      "forms": [
        {
          "id": "frm_cx2_instrument",
          "form_no": "3.2",
          "name": "Cx2 Instrument Check",
          "sequence": 1,
          "headers": [
            { "id": "hdr_unit", "name": "Unit", "data_type": "text", "sequence": 1, "predefined": true, "predefined_value": "Area 100" },
            { "id": "hdr_loop", "name": "Loop Reference", "data_type": "text", "sequence": 2, "predefined": false }
          ],
          "columns": [
            { "id": "col_tag", "name": "Instrument Tag", "data_type": "text", "sequence": 1, "role": "predefined", "editable": false, "required": false },
            { "id": "col_desc", "name": "Description", "data_type": "text", "sequence": 2, "role": "predefined", "editable": false, "required": false },
            { "id": "col_reading", "name": "Reading", "data_type": "number", "sequence": 3, "role": "result", "editable": true, "required": true },
            { "id": "col_unit", "name": "Unit", "data_type": "select", "sequence": 4, "role": "result", "editable": true, "required": true, "prefill_required": true, "options": ["bar", "degC", "m3/h"] },
            { "id": "col_result", "name": "Result", "data_type": "select", "sequence": 5, "role": "result", "editable": true, "required": true, "options": ["Pass", "Fail"] }
          ],
          "remarks": { "enabled": true },
          "evidence": {
            "site": { "enabled": true, "level": "item", "required_for_ready": true },
            "scada": { "enabled": true, "level": "item", "required_for_ready": false }
          },
          "signature": { "enabled": true, "label": "Engineer signature", "lines": 2 }
        },
        {
          "id": "frm_cx3_functional",
          "form_no": "3.3",
          "name": "Cx3 Functional Loop Test",
          "sequence": 2,
          "headers": [
            { "id": "hdr_system", "name": "System", "data_type": "text", "sequence": 1, "predefined": true, "predefined_value": "Wellhead Control" }
          ],
          "columns": [
            { "id": "col_step", "name": "Step", "data_type": "text", "sequence": 1, "role": "predefined", "editable": false, "required": false },
            { "id": "col_expected", "name": "Expected", "data_type": "text", "sequence": 2, "role": "predefined", "editable": false, "required": false },
            { "id": "col_observed", "name": "Observed", "data_type": "text", "sequence": 3, "role": "result", "editable": true, "required": true },
            { "id": "col_status", "name": "Status", "data_type": "select", "sequence": 4, "role": "result", "editable": true, "required": true, "options": ["OK", "Not OK"] }
          ],
          "remarks": { "enabled": true },
          "evidence": {
            "site": { "enabled": true, "level": "form", "required_for_ready": false },
            "scada": { "enabled": true, "level": "form", "required_for_ready": false }
          },
          "signature": { "enabled": false },
          "sub_forms": [
            {
              "id": "sbf_valve",
              "form_no": "3.3.1",
              "name": "Valve Stroking",
              "sequence": 1,
              "headers": [],
              "columns": [
                { "id": "col_sbf_travel", "name": "Travel %", "data_type": "number", "sequence": 1, "role": "result", "editable": true, "required": true },
                { "id": "col_sbf_pass", "name": "Pass", "data_type": "boolean", "sequence": 2, "role": "result", "editable": true, "required": true }
              ],
              "remarks": { "enabled": false },
              "evidence": {
                "site": { "enabled": true, "level": "item", "required_for_ready": false },
                "scada": { "enabled": false, "level": "item" }
              }
            }
          ]
        }
      ]
    }
  ]
}
```

### Sample report fixture

A sample report instantiated from the seed template: two items in the Cx2 form, one item
in the valve sub-form, one item directly under Cx3 with form-level evidence binding, and
five evidence rows of which one is already soft-removed (its folder under `_Removed/`).
Used by execution and progress tests (P3) and docx content tests (P5). The evidence paths
follow the filename rule below.

```json
{
 "description": "Sample report instantiated from template-fixture.json: two items in the Cx2 form, one item in the valve sub-form, one item directly under Cx3 (form-level evidence binding).",
 "project": {
  "code": "PRJ01",
  "name": "Pilot Site Revamp"
 },
 "report": {
  "code": "SAT-2026-001",
  "description": "Commissioning SAT for the pilot unit",
  "template": "Pilot sample SAT template",
  "template_version": 1
 },
 "items": [
  {
   "id": "itm_019300000001",
   "form_id": "frm_cx2_instrument",
   "item_no": "012",
   "tag": "PT-101",
   "name": "Pressure transmitter check",
   "description": "5-point check against the calibrated reference",
   "values": {
    "col_reading": 4.2,
    "col_unit": "bar",
    "col_result": "Pass"
   },
   "remarks": "Reference gauge cert GA-118 carried on site.",
   "status": "Ready"
  },
  {
   "id": "itm_019300000002",
   "form_id": "frm_cx2_instrument",
   "item_no": "013",
   "tag": "TT-102",
   "name": "Temperature transmitter check",
   "description": "Cross-check against the DCS indication",
   "values": {
    "col_reading": null,
    "col_unit": null,
    "col_result": null
   },
   "remarks": null,
   "status": "Not started"
  },
  {
   "id": "itm_019300000003",
   "sub_form_id": "sbf_valve",
   "item_no": "001",
   "tag": "XV-201",
   "name": "Valve full stroke",
   "description": "Open and close stroke timing",
   "values": {
    "col_sbf_travel": 100,
    "col_sbf_pass": true
   },
   "remarks": null,
   "status": "Ready"
  },
  {
   "id": "itm_019300000004",
   "form_id": "frm_cx3_functional",
   "item_no": "002",
   "tag": "ESD-1",
   "name": "ESD level-1 trip test",
   "description": "Verify shutdown sequence from the DCS",
   "values": {
    "col_step": "Close ESD-1",
    "col_expected": "All wells ramp down",
    "col_observed": null,
    "col_status": null
   },
   "remarks": null,
   "status": "In progress"
  }
 ],
 "evidence": [
  {
   "id": "evd_019300000001",
   "item_id": "itm_019300000001",
   "kind": "site",
   "path": "PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/012_PT-101/Site/S03-F3.2-012_PT-101_SITE_20261202-143000_a1b2c3d4.jpg"
  },
  {
   "id": "evd_019300000002",
   "item_id": "itm_019300000001",
   "kind": "scada",
   "path": "PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/012_PT-101/SCADA/S03-F3.2-012_PT-101_SCADA_20261202-150500_9c8d7e6f.png"
  },
  {
   "id": "evd_019300000003",
   "form_id": "frm_cx3_functional",
   "kind": "site",
   "path": "PRJ01/SAT-2026-001/03_Commissioning/3.3_Cx3_Functional_Loop_Test/_FormEvidence/Site/S03-F3.3_SITE_20261202-160000_7f6e5d4c.jpg"
  },
  {
   "id": "evd_019300000005",
   "item_id": "itm_019300000003",
   "kind": "site",
   "path": "PRJ01/SAT-2026-001/03_Commissioning/3.3_Cx3_Functional_Loop_Test/3.3.1_Valve_Stroking/001_XV-201/Site/S03-F3.3.1-001_XV-201_SITE_20261202-153000_5a6b7c8d.jpg"
  },
  {
   "id": "evd_019300000004",
   "item_id": "itm_019300000002",
   "kind": "site",
   "removed": true,
   "path": "PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/_Removed/013_TT-102/Site/S03-F3.2-013_TT-102_SITE_20261201-090000_b2c3d4e5.jpg"
  }
 ]
}
```

### Template-change fixture

A modify payload case for the impact dry-run and apply tests (WP-1.2.8) and the
sync/continue tests (WP-1.6.1): removes one column (`col_unit`) and one sub-form
(`sbf_valve`). Test items are report rows; the items under the removed sub-form are
deactivated, not deleted. Applied via `POST /reports/{id}/template/apply` with
`base_version`; direct item removal is the separate `DELETE /items/{itemId}` action.
In a real call the builder sends the whole pending payload with the column and the
sub-form absent; the Hub diffs it against the current version to compute the impact.

```json
{
  "description": "Template-change case: removes one column (col_unit) and one sub-form (sbf_valve). Test items are report rows; the items under the removed sub-form are deactivated, not deleted. Applied via POST /reports/{id}/template/apply with base_version. Direct item removal is a separate DELETE /items/{itemId} action.",
  "base_template_version": 1,
  "payload_delta_note": "In a real call this is the full pending payload with the column and the sub-form absent. The builder sends the whole payload; the Hub diffs it against the current version to compute the impact.",
  "impact_expected": {
    "removed_columns": ["col_unit"],
    "deactivated_items": ["itm_019300000003"],
    "affected_items": ["itm_019300000001"],
    "evidence_to_move": ["PRJ01/SAT-2026-001/03_Commissioning/3.3_Cx3_Functional_Loop_Test/_Removed/001_XV-201/"]
  },
  "apply_expected": {
    "template_version": 2,
    "removed_columns": ["col_unit"],
    "deactivated_items": ["itm_019300000003"]
  }
}
```

### Evidence tree

```
<EvidenceRoot>/
  <ProjectCode>/
    <SATReportCode>/
      <SectionNo>_<SectionName>/
        <FormNo>_<FormName>/
          _FormEvidence/
            Site/
            SCADA/
          <SubFormNo>_<SubFormName>/          (only if sub-forms exist)
            <ItemNo>_<Tag>/
              Site/
              SCADA/
              _Removed/
          _Removed/
            <ItemNo>_<Tag>/                   (a removed item folder moves here)
              Site/
              SCADA/
```

- `<EvidenceRoot>` is a Hub configuration constant (e.g. `data/evidence`).
- `Site/` and `SCADA/` keep the two evidence types apart.
- `_FormEvidence/` holds both types when the evidence rule is bound to the form level (O3).
- `_Removed/` sits in the nearest folder that can hold it: an item's folder, or the form folder for a removed item folder, or the form folder for removed form-level files.

### Filename rule

```
S<section>-F<form>-<item>_<tag>_<TYPE>_<yyyyMMdd-HHmmss>_<sha256-first-8>.<ext>
```

- `<section>` is the section number as configured, zero padded to two digits (`3` → `03`); dots are kept when the number carries them. The same padding applies to the `<SectionNo>_<SectionName>` folder.
- `<form>` is the form number as configured (`3.2`); an item under a sub-form uses the sub-form number (`3.3.1`).
- `<item>` is the item number as configured (`012`).
- `<tag>` is the instrument tag or item short name, sanitised.
- `<TYPE>` is `SITE` or `SCADA`.
- Timestamp is local site time at capture/attach.
- `sha256-first-8` is the first 8 hex characters of the file's SHA-256; it stops overwrites.
- `<ext>` is the original extension, lowercased.

Example:

```
PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/012_PT-101/Site/S03-F3.2-012_PT-101_SITE_20261202-143000_a1b2c3d4.jpg
```

Form-level evidence drops the item part:

```
PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/_FormEvidence/SCADA/S03-F3.2_SCADA_20261202-150500_9c8d7e6f.png
```

### Path sanitisation

- ASCII only: letters, digits, `-`, `_`, `.`.
- No spaces; replace with `_`.
- No Windows-reserved characters: `< > : " / \ | ? *`.
- No Windows-reserved names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`).
- Each path segment is capped at 80 characters; overflow is truncated and the hash suffix still disambiguates.
- The full path is validated against this rule before any file is written; a failure returns `validation_error` with the offending segment.

### Soft removal

- Removing an evidence file: metadata row marked `removed_at`/`removed_by`; the file moves to the nearest `_Removed/` folder under its current location.
- Removing a test item: its whole folder moves to `<FormNo>_<FormName>/_Removed/<ItemNo>_<Tag>/`, preserving the `Site/` and `SCADA/` subfolders.
- Nothing is ever deleted from disk in R1 (R47).

### Evidence metadata (the `evidence` row)

`id`, project code and SAT report code, associated section/form/sub-form/item, category (`site`/`scada`), capturing or uploading engineer, capture time where available, `sha256`, `mime`, `bytes`, `path`, `filename`, `removed_at`, `removed_by`.

The relation between the file and its SAT record is kept in the row, independent of the filename or physical path (R47, WP-1.3.5).


### Inbox staging

Inbox files land in a staging folder outside the evidence tree:

```
<EvidenceRoot>/_Inbox/<yyyyMMdd>/<inbox_id>_<sanitised-filename>
```

On attach, the file moves into the evidence tree under the filename rule above and the row
is marked consumed. On discard, the file moves to `_Discarded/` under the inbox staging
folder; bytes are kept (O10 fixes the folder location). Attach validates `form_id` /
`item_id` against the report hierarchy before moving the file; an unknown reference
returns 404 `not_found` and the inbox item stays unconsumed.

## Failure and empty states

### Empty, partial and slow

| State | Where | What the engineer sees |
|---|---|---|
| Empty | Report list, first run | "No SAT reports yet" with Create Report; the seeded sample report means this only appears on a cleared database |
| Empty | Item search, no match | the no-results message, the query retained, Clear All available |
| Empty | Inbox panel, nothing posted | "No captures waiting"; Attach and Discard are not offered |
| Empty | Site or SCADA evidence area, nothing captured | the capture and upload controls, plus the evidence rule for the level |
| Partial | Evidence upload partially completed | a per-file remove leaves the other files in place; the item is Ready only when its evidence rule is met |
| Partial | One of the two evidence types missing | the missing type shows its own empty area; the form gate names the blocking item |
| Slow | Item save past the latency target | the save control stays disabled with a busy state; the edit is retained; no second write is issued |
| Slow | Docx generation over a large report | the download control shows progress; two requests are allowed and both stream |
| Slow | Report list at 2,000 items | filtered and paged, never blocked behind a full render |

### Failures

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

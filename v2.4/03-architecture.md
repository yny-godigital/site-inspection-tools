# Architecture

Scope: contracts and boundaries. Internal structure is delegated — see `06`.

## Context

One Hub on the site intranet, always connected, serving a browser app and a JSON API. An external Windows capture tool on the SCADA side is triggered by the Hub over REST (screenshot, start/stop recording) and posts the finished screenshots and recordings to the Hub's capture inbox; the tool itself is tracked elsewhere. Evidence bytes live in a human-readable tree on the Hub. The engineer generates the docx and bundles the evidence files by hand.

```mermaid
flowchart LR
  bc["Browser client"] -->|"HTTP, session cookie, 35 routes"| hub["Hub web service"]
  hub --> repo["Repository module"]
  repo --> rec["Record store"]
  hub --> ev["Evidence store"]
  hub --> tpl["Template store"]
  tpl --> repo
  hub --> docx["Docx generator"]
  hub --> inbox["Capture inbox"]
  hub --> trig["Capture trigger client"]
  ev -->|"files the docx names"| eng["Engineer bundling"]
  trig -->|"POST /capture/requests"| tool["External capture tool"]
  tool -->|"POST /inbox/capture"| inbox
  setup["Setup command"] --> repo
  setup --> ev
```

There is no cloud path, no tablet local store, no sync, no offline session. Scope is one site intranet, one project row, many SAT reports.

## Components

| Component | Responsibility | Owns data | New or existing |
|---|---|---|---|
| Hub web service | Serves the browser app and the JSON API; enforces the one role check per route | none directly | new |
| Record store | Reports, templates, versions, items, evidence metadata, inbox, activity, auth | the tables in §Data | new |
| Evidence store | Bytes in the human-readable tree under the project code; sha256 kept per file; `_Removed/` for soft-removed items | the tree in `04 § Data shapes` | new |
| Repository module | The only place SQL exists; runs multi-row transitions in a transaction | none | new |
| Template store | Template and version logic behind the template routes; the payload JSON is the builder's stored output | none; operates on `template`, `template_version` through the repository | new |
| Docx generator | Renders an A4 docx from the latest template version and the saved data, on demand | none (streams) | new |
| Capture inbox | Token-protected multipart endpoint for the external tool; inbox list and attach | `inbox_item` | new |
| Capture trigger client | Sends screenshot and start/stop requests to the external tool; tracks request state; maps tool failures to one error code | `capture_request` | new |
| Setup command | Migrates the schema, seeds one project, local accounts, the inbox token, and the pilot sample fixture | initial rows | new |
| External capture tool | Out of scope; a .NET 10 Windows tool shipped as one API dll plus one app exe; triggered by the Hub over REST and posts screenshot/recording files to the inbox | its own files | existing, elsewhere |
| Browser client | Report list, builder screens (including narrative and page orientation), execution navigation, item screen, evidence areas, SCADA Start/Stop recording, inbox attach, unsaved-changes guard | in-page state only, never the record | new |

Removed from the previous architecture: queue worker, compile worker, ACC adapter, cloud service, tablet local database, instrument-list importer, CLI format import.

## External contracts

| System | Direction | Operation and payload shape | Auth | Failure mode | Limits |
|---|---|---|---|---|---|
| Engineer browser | in | 35 routes; JSON bodies; evidence and inbox attach as multipart; SCADA screen capture and recording in the browser; capture trigger via `POST /capture-requests`; one error shape `{"error":{"code","message","details"}}` | session cookie, `HttpOnly`, `SameSite=Lax`; invalid on restart | 401 on expired session; one error shape from the closed catalogue | image 20 MB, video 500 MB / 10 min |
| External capture tool | in | `POST /inbox/capture` multipart: file + `capture_type`, `captured_at`, `tool_version`, `window_title`, `note`, `request_id` (when triggered); `Idempotency-Key` header; returns `201 {"inbox_id"}` | bearer token, stored hashed, checked only on `POST /inbox/capture` | 401 bad token; 409 same key different bytes; 413 oversize; 415 wrong media | image 20 MB, PNG screenshot up to 20 MB, video 500 MB / 10 min |
| External capture tool (trigger) | out | `POST /capture/requests` on the tool: `{request_id, capture_kind, scada_target, requested_at, note?}`; returns `202`; shape in `04 § Interfaces` | tool-issued bearer token stored at setup, never logged | unreachable or rejected → `502 capture_tool_unavailable` surfaced in the app with the cause; no retry; an item with no `scada_target` is refused before the call | recording auto-stops at 10 minutes when no stop arrives |
| Engineer bundling | out | a person downloads the docx and copies the evidence tree by hand; no API call from the system | — | a person corrects the bundle by hand | — |

## Data

| Table | Key fields | Owner | Retention | Personal data | Notes |
|---|---|---|---|---|---|
| `project` | id, code, name | Hub | kept; nothing is deleted | no | one row seeded in R1; the schema is ready for more projects in a later release |
| `sat_report` | id, project_id, code, description, template_id, status, created_by, updated_at | Hub | kept; nothing is deleted | no | status derived (`Not started` / `In progress` / `Ready to complete` / `Complete`) |
| `template` | id, project_id, name, description, current_version_id | Hub | kept; versions are immutable | no | created by the builder, never hand-authored |
| `template_version` | id, template_id, version, payload (JSON), created_by, created_at | Hub | kept; immutable once written | no | the payload is the builder's stored output |
| `section` | id, report_id, section_no, name, sequence, properties | Hub | kept; soft-deleted only | no | instantiated structure rows read from the payload; stable ids |
| `form` | id, section_id, form_no, name, sequence, properties | Hub | kept; soft-deleted only | no | same; `properties` carry headers/columns/remarks/evidence/signature references by `column_id` |
| `sub_form` | id, form_id, sub_form_no, name, sequence | Hub | kept; soft-deleted only | no | sub-forms are supported (R1.23, evidence paths) |
| `test_item` | id, form_id or sub_form_id, item_no, tag, name, description, sequence, values (JSON), scada_target, status, active, removed_at, removed_by | Hub | kept; soft-deleted only | yes — free-text result values | values keyed by `column_id`; `scada_target` is the screen or tag the capture tool must open, read from the imported report and required for a triggered capture |
| `evidence` | id, item_id or form_id, kind (`site`/`scada`), path, filename, sha256, mime, bytes, captured_at, received_at, uploaded_by, idem_key, removed_at, removed_by | Hub | bytes kept; `_Removed/` on removal | yes — site photos and SCADA screens | metadata only; bytes never enter the database; `received_at` is the Hub's clock, `idem_key` absorbs a retried upload |
| `inbox_item` | id, path, filename, sha256, capture_type, captured_at, tool_version, window_title, note, request_id, received_at, consumed_at, idem_key | Hub | bytes kept; `_Discarded/` on discard | yes — captured screens | consumed on attach; `request_id` links a triggered capture |
| `capture_request` | id (`crq_`), report_id, form_id or item_id, capture_kind, state (`sent`/`recording` → `arrived`), requested_at, stopped_at, inbox_id | Hub | kept; no expiry in R1 | no | `sent` (screenshot) or `recording` (started recording) has no timeout; `arrived` links the inbox item |
| `activity` | at, actor, entity, entity_id, action, detail | Hub | kept | yes — the actor's name | vocabulary in `04 § Activity vocabulary` |
| `user` | id, username, display_name, role, password_hash, active | Hub | kept | yes — display name and password hash | local accounts, one role |
| `session` | id, user_id, created_at | Hub | ends on logout or restart | no | server-side; restart invalidates all |
| `service_principal` | id, label, token_hash, active | Hub | kept; token hash only | no | the capture tool's bearer token |

Rules:

- No per-field database columns. `column_id` is an opaque stable key inside the template payload.
- Item values are stored as JSON keyed by `column_id`. This is the proposed default; the receiving team may normalise later without changing the external contract.
- Template versions are immutable. A report follows the latest version of its template.
- Evidence bytes never enter the database; the tree is the archive.
- Nothing is physically deleted. Soft-deleted schema rows and `_Removed/` evidence stay.

## Known limitations

- One project row and one engineer role in R1; multi-project and more roles are seams the schema already carries for a later release.
- No backup or restore command in the install package; recovery is the SQLite file plus the evidence tree, copied by hand (R80).
- Item values are stored as JSON keyed by `column_id`; normalising later is allowed but is a data migration the receiver owns (see `Data`).
- The docx carries evidence filenames only, no images or video; the engineer bundles files by hand (R71).
- In-tool screen recording needs a secure context (HTTPS) on the site intranet; the developer machine runs HTTP (O11).
- The report output carries no seal, edition or amendment; the state machine stops at Complete (see `01 § Deferred`).

## Alternatives considered

- Values as normalised rows instead of JSON keyed by `column_id`: normalising lost — it adds a schema change to every save for a contract-neutral gain, and normalisation stays open as a later migration that touches no external contract (A4, O2).
- Claim and lease on items instead of save, merge and revision check: claim lost — it would block the second engineer for no benefit, and two engineers may hold one item (02 § Requirement notes, R48, R49).
- Report-scoped structure preview instead of template-scoped `POST /templates/preview`: lost — a preview cannot run before the report exists, and a draft report has no delete path (pinned decisions, R29).

## Auth and activity

- Local accounts (password hashing, team picks the .NET lib, `O13`), one `engineer` role, server-side session cookie. A restart invalidates every session, which is planned behaviour.
- The external capture tool holds a bearer token issued by the setup command, stored hashed, checked only on `POST /inbox/capture`, never logged. For the trigger direction the Hub stores a tool-issued token at setup; the engineer session never reaches the tool.
- One capability check per route; no handler reads a role directly.
- Minimal activity: one row per state change using the closed vocabulary in `04 § Activity vocabulary` (11 pairs, 9 actions) — plus per-record `created_by`, `updated_by`, `removed_by` and timestamps. No audit UI.

```mermaid
flowchart LR
  E["Engineer browser"] -->|"session cookie"| H["Hub"]
  T["External capture tool"] -->|"bearer token"| H
  S["Setup command"] -->|"stores both tokens hashed"| H
  H -->|"tool-issued token"| T
```

One capability check per route, and the engineer session never reaches the tool.

### Route map

| Principal | Credential | Routes |
|---|---|---|
| `engineer` (the only user role) | local account, session cookie (`HttpOnly`, `SameSite=Lax`) | every route except the inbox POST |
| `capture` (external tool) | bearer token, stored hashed in `service_principal` | `POST /inbox/capture` only |

`POST /auth/login` and `POST /auth/logout` are open; `GET /me` needs a session. The token never appears in a log or an error body. No admin UI and no admin role in R1; accounts are seeded by the setup command.

## NFR numbers

| Property | Target | Source |
|---|---|---|
| Report list, item screen | p95 under 300 ms at 2,000 active items | R83 |
| Concurrency | 10 engineers | R83 |
| Image caps | 20 MB JPEG/PNG/HEIC; HEIC converted client-side | R82, R83 |
| Video caps | 500 MB, 10 minutes, MP4/MOV | R82, R83 |
| Inbox caps | same; screenshot PNG up to 20 MB | R82, R83 |
| Pixel cap | none | R82, R83 |
| Screen capture | browser screen-capture API and MediaRecorder; secure context required (O11) | R46 |
| Recording caps | same as video caps (500 MB, 10 minutes, MP4/MOV) | R82, R83 |
| Availability | single process on the site machine; a restart is a planned interruption and logs everyone out | A1 |
| Retention | nothing physically deleted | R34, R47 |

## Environments

| Environment | Purpose | Data | Who deploys |
|---|---|---|---|
| Developer machine | Build and tests | fixtures | each developer |
| Site machine (Hub) | The pilot itself, fixed intranet address | real site data, seeded by setup | the install and run package from WP-1.1.7, run on the site machine |

There is no staging environment and no cloud environment.

## Pinned decisions

Pinned means expensive to reverse. Every row cites the requirement, document section or
assumption it rests on; a row that cannot cite one is an `A#` in `01`, not a decision. The
third column is why it is expensive to reverse, which is the only reason a row belongs here.

| Decision | Source | Why it stays |
|---|---|---|
| Standalone product, outside Project SCALE; no SSM identifiers | `01 § Constraints` | SCALE has design documents but no running platform. |
| R1 outputs a docx SAT report; the ACC bundle is a later release | R71; Summary row 21 is wrong | The WBS summary row listing generation under Release 2 is wrong; the bundle needs seal/edition, which is a later release. |
| Hub-only, always connected on the site intranet; the Hub keeps the database and evidence files; no tablet local store, no sync, no cloud | A1 | The WBS says "Always Connected"; offline clauses are later or unscheduled. |
| No seal, edition or amendment in R1; deferred to a later release with a design seam so that release adds tables and routes without a rewrite | `01 § Deferred` | No capacity for it in the pilot; the state machine already stops at Complete. |
| The engineer defines the report format in the builder; the builder is R1 | R14-R28; WBS `R1.5–R1.21` | WBS `R1.5–R1.21` is a build-time flow; "standard format" is not a fixed master record. |
| The JSON template is the builder's stored output, never hand-authored | R30 | Every `Save Configuration` creates a new immutable version. |
| SCADA capture is manual or engineer-triggered in R1; the Hub triggers the external Windows tool over REST and the tool posts results to a Hub inbox; the tool itself is tracked elsewhere | R84 (revised 2.2) | The R1 architecture keeps unattended capture out; the inbox keeps the tool decoupled from the report structure, and the trigger contract keeps the tool's side to one endpoint. |
| No claim or lease; shared contribution; independent save and merge; a revision check stops lost updates | R48, R49 | The WBS has no claim feature; two engineers may hold the same item. |
| One project row, multiple SAT reports; schema ready for more; R1 seeds one | `01 § Constraints` | Multi-project hosting is a later release; the schema costs nothing now. |
| Evidence is soft-removed; bytes are kept in `_Removed/`; a removed item folder moves to `<Form>/_Removed/<ItemNo>_<Tag>/` | R47 | Nothing is physically deleted in the pilot. |
| Minimal activity log; per-record attribution; no 34-action audit vocabulary, no audit UI | R73 | The audit trail existed to serve seal/edition; the minimal log covers traceability. |
| No images or video embedded in the report; the evidence tree is the archive | R71 | Embedding re-introduces size and layout problems the rescope removed; the engineer bundles files by hand anyway. |
| Evidence hierarchy and naming per `04 § Data shapes`; `Site/` and `SCADA/` keep the types apart | `04 § Data shapes` | A human-readable tree is the archive the engineer walks. |
| The report lists evidence filenames per item; the `S…-F…-item` prefix makes them globally unique; no evidence index | R71 | The filename is the join between the docx and the tree. |
| Form completion is explicit and gated by `Ready to complete`; item `Ready` is computed; an edit after `Complete` reopens the form | R50 | The gate is honest: a form cannot be completed with a failing item, and a late edit cannot hide behind Complete. |
| Signature is a layout placeholder only | R28 | The WBS mentions signature areas without a requirement; a later release owns the real answer. |
| One engineer role, local accounts, bearer token for the capture tool, no admin UI | R3 | One role does not justify RBAC. |
| Inbox uses multipart, metadata, bearer token, `Idempotency-Key`, and returns `201` with an inbox id | R70 | Idempotent, inspectable, and decoupled from the report structure. |
| Upload, evidence and inbox caps (20 MB image, 500 MB / 10 min video) are enforced in one place | R82, R83 | the caps decide what the capture and upload paths must refuse, and a later change moves three code paths |
| The report follows the latest template version; pinning is a later release | R30 | On-demand generation from the latest version needs no edition bookkeeping in R1. |
| A template change soft-deactivates removed columns and schema elements, keeps their data, deactivates items under removed forms/sub-forms and moves their evidence to `_Removed/` | R32 | R1.34 requires logical deletion; data loss on a template edit is unacceptable. |
| Progress counts Ready or Complete items; report status is the four-value set | R51 | The agreed progress calculation. |
| The pilot has a demo target; it is not a full delivery; dates, team size and capacity stay out of the plan documents | `00 § Status` | Recorded for context; dates stay out of the plan documents. |
| The plan is technical only; dates, budget, capacity, site logistics and sign-off are removed | `00` pack frame | Separates engineering truth from commercial planning. |
| Minimal install/run package; backup and restore cut | R80 | The pilot has no retention or recovery commitment; the evidence tree is itself the artefact. |
| The docx is generated on demand; no stored report artefact in R1 | A5 | a stored artefact would need edition pinning to stay true, so the choice is the later seam |
| Form-level evidence lives at the form level in `_FormEvidence/`, one folder for both evidence kinds | O3 | the evidence tree nests a level deeper, so removing it later is a path migration |
| Item values are stored as JSON keyed by `column_id` | A4 | the stored shape is what every save and every report reads |
| Evidence bytes stay out of the database; the metadata row carries the path and the docx names the file | R47 | evidence paths are written to disk and named in the docx |
| No record or evidence file is hard-deleted in R1; a removal is soft | R34 | retention is promised to the site, so deletion later needs a policy change |
| The report includes every active form; there is no per-form selection step | A9 | a form-selection step would change the builder, the report and the docx together |
| The structure is instantiated as `section`/`form`/`test_item` rows read from the template payload, with stable ids | `03 § Data` | moving items back into the payload later rewrites the template schema and every stored version |
| Template apply carries `base_version`; a stale base returns 409 `config_changed` | R32 | The client already reads the report's `template_version`; optimistic concurrency matches `expected_revision`. |
| Structure preview is template-scoped (`POST /templates/preview`); `POST /reports` creates the report after Save Configuration | R29 | A report-scoped preview cannot run before the report exists, and a draft report has no delete path. |
| In-tool SCADA screenshot and Start/Stop screen recording are R1; the external tool adds engineer-triggered capture on top | R46 (revised 2.2) | The BA confirmed the recording controls stay in R1; the browser capture path needs a secure context (O11). |
| Section narrative and page orientation are builder configuration, stored in the payload | R15 | `R71` and the docx fixture already require them; the schema has the fields. |
| Columns carry `prefill_required`; the item-rows editor flags missing source values | R33 | `R33` and WBS `R1.21` item 6 require the flag; `required` is a separate Ready rule. |
| Activity log is API-only, with no audit UI; vocabulary is 11 pairs / 9 actions | R73 | `R73` and the contract both say no audit UI; the contract's delete and discard pairs are the closed set. |
| Setup seeds one fixture template and one sample report with items | A6, A7 | the seed is what the receiving team's first run depends on |
| All SQL lives in the one repository module | `03 § Data` | one SQL seam is what keeps the store swappable; scattering it later is a rewrite |
| Routes and payloads are normative in `04 § Interfaces`; shapes and fixtures in `04 § Data shapes` | `00` | the wire text is design, not a second source, and the seal covers it |
| The evidence filename format (the `S…-F…-item` prefix) is shared by the tree and the docx | R71 | ids travel in evidence filenames and in the docx, so the format is externally visible |

### Pinned package set

.NET 10 on Windows. No commercial licence, no cloud service, no queue or compile dependency.

| Package | Purpose | Note |
|---|---|---|
| `ASP.NET Core (.NET 10)` | HTTP framework, multipart support | wire contract pinned in `04 § Interfaces`; internals per `D3` |
| `SQLite driver for .NET` | SQLite driver | WAL + busy timeout; single process keeps the v2.2 store |
| built-in `HttpClient` | the capture trigger calls the external tool (`04 § Interfaces`) | .NET built in; no extra HTTP package; token from the config module, never logged |
| built-in `Guid` | id generation | UUIDv7 via a small helper if needed |
| any light framework (decision `D6`) | client screens | the wire contract is pinned, not the framework; bundled, served by the Hub |
| `heic2any` (or equivalent, `O9`) | HEIC → JPEG client-side conversion | test one real HEIC photo before P3 ends |
| `hash-wasm` | client-side sha256 for the filename suffix | HTTP on the developer machine means no secure context, so no `crypto.subtle`; if the pilot uses HTTPS (`O11`), `crypto.subtle` is also available |
| browser `getDisplayMedia` / `MediaRecorder` | in-tool SCADA screenshot and screen recording | built in, no package; requires a secure context (`O11`) |
| `C#` | language for the Hub | build and toolchain for the Hub |
| `dotnet test` runner or equivalent (`D2`) | tests for the Hub | build and toolchain for the Hub |

## Delegated

Module and file layout, internal interfaces, test strategy, CI wiring, logging, client component structure, docx layout constants and user-facing copy are handed to the receiving team. See `06`. They are not restated here.

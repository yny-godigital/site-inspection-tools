# Architecture

Scope: contracts and boundaries. Internal structure is delegated — see `06`.

## Context

One Hub on the site intranet, always connected, serving a browser app and a JSON API. An external Windows capture tool on the SCADA side posts screenshots and screen recordings to the Hub's capture inbox over REST; the tool itself is tracked elsewhere. Evidence bytes live in a human-readable tree on the Hub. The engineer generates the docx and bundles the evidence files by hand.

```
  engineer browser (tablet or desktop, no install)
        |  HTTP, session cookie, 34 routes
        v
  +---------------------------------+   REST, bearer token, multipart   +----------------------+
  |  SIT Hub  (Node 22, Windows)    | <------ POST /inbox/capture ----- |  external capture    |
  |  - web app + API                |                                    |  tool (Windows)      |
  |  - record store (SQLite)        |                                    |  tracked elsewhere   |
  |  - evidence store (tree)        |                                    +----------------------+
  |  - template store + versions    |
  |  - docx generator               |
  |  - capture inbox                |
  +---------------------------------+
        |
        |  docx download; evidence files copied by hand
        v
  engineer bundles the report and evidence outside the system
```

There is no cloud path, no tablet local store, no sync, no offline session. Scope is one site intranet, one project row, many SAT reports.

## Components

| Component | Responsibility | Owns data | New or existing |
|---|---|---|---|
| Hub web service | Serves the browser app and the JSON API; enforces the one role check per route | none directly | new |
| Record store | Reports, templates, versions, items, evidence metadata, inbox, activity, auth | the tables in §Data | new |
| Evidence store | Bytes in the human-readable tree under the project code; sha256 kept per file; `_Removed/` for soft-removed items | the tree in `contracts/evidence-layout.md` | new |
| Repository module | The only place SQL exists; runs multi-row transitions in a transaction | none | new |
| Template store | Templates and immutable template versions; the payload JSON is the builder's stored output | `template`, `template_version` | new |
| Docx generator | Renders an A4 docx from the latest template version and the saved data, on demand | none (streams) | new |
| Capture inbox | Token-protected multipart endpoint for the external tool; inbox list and attach | `inbox_item` | new |
| Setup command | Migrates the schema, seeds one project, local accounts, the inbox token, and the pilot sample fixture | initial rows | new |
| External capture tool | Out of scope; posts screenshot/recording files to the inbox over REST | its own files | existing, elsewhere |
| Browser client | Report list, builder screens (including narrative and page orientation), execution navigation, item screen, evidence areas, SCADA Start/Stop recording, inbox attach, unsaved-changes guard | in-page state only, never the record | new |

Removed from the previous architecture: queue worker, compile worker, ACC adapter, cloud service, tablet local database, instrument-list importer, CLI format import.

## External contracts

| System | Direction | Operation and payload shape | Auth | Failure mode | Limits |
|---|---|---|---|---|---|
| Engineer browser | in | 34 routes; JSON bodies; evidence and inbox attach as multipart; SCADA screen capture and recording in the browser; one error shape `{"error":{"code","message","details"}}` | session cookie, `HttpOnly`, `SameSite=Lax`; invalid on restart | 401 on expired session; one error shape from the closed catalogue | image 20 MB, video 500 MB / 10 min |
| External capture tool | in | `POST /inbox/capture` multipart: file + `capture_type`, `captured_at`, `tool_version`, `window_title`, `note`; `Idempotency-Key` header; returns `201 {"inbox_id"}` | bearer token, stored hashed, checked only on `POST /inbox/capture` | 401 bad token; 409 same key different bytes; 413 oversize; 415 wrong media | image 20 MB, PNG screenshot up to 20 MB, video 500 MB / 10 min |
| Engineer bundling | out | a person downloads the docx and copies the evidence tree by hand; no API call from the system | — | a person corrects the bundle by hand | — |

## Data

| Table | Key fields | Notes |
|---|---|---|
| `project` | id, code, name | one row seeded in R1; the schema is ready for more projects in R2 |
| `sat_report` | id, project_id, code, description, template_id, status, created_by, updated_at | status derived (`Not started` / `In progress` / `Ready to complete` / `Complete`) |
| `template` | id, project_id, name, description, current_version_id | created by the builder, never hand-authored |
| `template_version` | id, template_id, version, payload (JSON), created_by, created_at | immutable once written |
| `section` | id, report_id, section_no, name, sequence, properties | instantiated structure rows read from the payload; stable ids |
| `form` | id, section_id, form_no, name, sequence, properties | same; `properties` carry headers/columns/remarks/evidence/signature references by `column_id` |
| `sub_form` | id, form_id, sub_form_no, name, sequence | sub-forms are supported (R1.23, evidence paths) |
| `test_item` | id, form_id or sub_form_id, item_no, tag, name, description, values (JSON), status, active, removed_at, removed_by | values keyed by `column_id` |
| `evidence` | id, item_id or form_id, kind (`site`/`scada`), path, filename, sha256, mime, bytes, captured_at, uploaded_by, removed_at, removed_by | metadata only; bytes never enter the database |
| `inbox_item` | id, path, filename, sha256, capture_type, captured_at, tool_version, window_title, note, received_at, consumed_at, idem_key | consumed on attach |
| `activity` | at, actor, entity, entity_id, action, detail | minimal vocabulary in `contracts/activity-actions.md` |
| `user` | id, username, display_name, role, password_hash, active | local accounts, one role |
| `session` | id, user_id, created_at | server-side; restart invalidates all |
| `service_principal` | id, label, token_hash, active | the capture tool's bearer token |

Rules:

- No per-field database columns. `column_id` is an opaque stable key inside the template payload.
- Item values are stored as JSON keyed by `column_id`. This is the proposed default; the receiving team may normalise later without changing the external contract.
- Template versions are immutable. A report follows the latest version of its template.
- Evidence bytes never enter the database; the tree is the archive.
- Nothing is physically deleted. Soft-deleted schema rows and `_Removed/` evidence stay.

## Auth and activity

- Local accounts (`argon2`), one `engineer` role, server-side session cookie. A restart invalidates every session, which is planned behaviour.
- The external capture tool holds a bearer token issued by the setup command, stored hashed, checked only on `POST /inbox/capture`, never logged.
- One capability check per route; no handler reads a role directly.
- Minimal activity: one row per state change using the closed vocabulary in `contracts/activity-actions.md` (11 pairs, 9 actions) — plus per-record `created_by`, `updated_by`, `removed_by` and timestamps. No audit UI.

## NFR numbers

| Property | Target | Source |
|---|---|---|
| Report list, item screen | p95 under 300 ms at 2,000 active items | R83 |
| Concurrency | 10 engineers | R83 |
| Image caps | 20 MB JPEG/PNG/HEIC; HEIC converted client-side | R82, D-19 |
| Video caps | 500 MB, 10 minutes, MP4/MOV | R82, D-19 |
| Inbox caps | same; screenshot PNG up to 20 MB | R82, D-19 |
| Pixel cap | none | D-19, R82 |
| Screen capture | browser screen-capture API and MediaRecorder; secure context required (O-11) | D-30 |
| Recording caps | same as video caps (500 MB, 10 minutes, MP4/MOV) | R82, D-19 |
| Availability | single process on the site machine; a restart is a planned interruption and logs everyone out | D-02 |
| Retention | nothing physically deleted | R34, D-09 |

## Environments

| Environment | Purpose | Data |
|---|---|---|
| Developer machine | Build and tests | fixtures |
| Site machine (Hub) | The pilot itself, fixed intranet address | real site data, seeded by setup |

There is no staging environment and no cloud environment.

## Pinned decisions

| Decision | Source |
|---|---|
| R1 outputs a docx SAT report; the ACC bundle is R2 | D-01; Summary row 21 is wrong |
| Hub-only, always connected on the site intranet; the Hub keeps the database and evidence files; no tablet local store, no sync, no cloud | D-02 |
| No seal, edition or amendment in R1; deferred to R2 with a design seam so R2 adds tables and routes without a rewrite | D-03 |
| The engineer defines the report format in the builder; the builder is R1 | D-04; WBS `R1.5–R1.21` |
| The JSON template is the builder's stored output, never hand-authored | D-05 |
| SCADA evidence is manual in R1; an external Windows tool posts to a Hub inbox over REST; the tool is tracked elsewhere | D-06 |
| No claim or lease; shared contribution; independent save and merge; a revision check stops lost updates | D-07 |
| One project row, multiple SAT reports; schema ready for more; R1 seeds one | D-08 |
| Evidence is soft-removed; bytes are kept | D-09 |
| Minimal activity log; per-record attribution; no 34-action audit vocabulary, no audit UI | D-10 |
| No images or video embedded in the report; the evidence tree is the archive | D-11 |
| Evidence hierarchy and naming per `contracts/evidence-layout.md`; `Site/` and `SCADA/` keep the types apart | D-12 |
| Removed evidence moves to `_Removed/`; a removed item folder moves to `<Form>/_Removed/<ItemNo>_<Tag>/` | D-13 |
| The report lists evidence filenames per item; the `S…-F…-item` prefix makes them globally unique; no evidence index | D-14 |
| Form completion is explicit and gated by `Ready to complete`; item `Ready` is computed; an edit after `Complete` reopens the form | D-15 |
| Signature is a layout placeholder only | D-16 |
| One engineer role, local accounts, bearer token for the capture tool, no admin UI | D-17 |
| Inbox uses multipart, metadata, bearer token, `Idempotency-Key`, and returns `201` with an inbox id | D-18 |
| Limits per the NFR table | D-19 |
| The report follows the latest template version; pinning is R2 | D-20 |
| A template change soft-deactivates removed columns and schema elements, keeps their data, deactivates items under removed forms/sub-forms and moves their evidence to `_Removed/` | D-21 |
| Progress counts Ready or Complete items; report status is the four-value set | D-22 |
| The docx is generated on demand, not stored | A5 |
| Sub-forms are supported | A3 |
| Item values are JSON keyed by `column_id`; items and evidence are normalised rows | A4, O-02 |
| Form-level evidence uses `_FormEvidence` for both types | O-03 |
| A report cannot be deleted or archived in R1 | O-05 |
| The report includes every active form in the report | A9 |
| Test items are report rows; the template payload holds the format only | D-27 |
| Template apply carries `base_version`; a stale base returns 409 `config_changed` | D-28 |
| Structure preview is template-scoped (`POST /templates/preview`); `POST /reports` creates the report after Save Configuration | D-29 |
| In-tool SCADA screenshot and Start/Stop screen recording are R1; the external tool remains for automated/other capture | D-30 |
| Section narrative and page orientation are builder configuration, stored in the payload | D-31 |
| Columns carry `prefill_required`; the item-rows editor flags missing source values | D-32 |
| Activity log is API-only, with no audit UI; vocabulary is 11 pairs / 9 actions | D-33 |
| Test items are configured on the report (SC12); the pilot sample is seeded by setup | R1.35, R1.36, O-07 |
| SQLite behind a repository module; no SQL in route handlers; WAL and a busy timeout | carried from v1.1 |
| The contract pack in `architecture/contracts/` is normative for shapes, errors, activity, capabilities and dependencies; the interface spec is normative for routes and payloads | plan 1.1 convention |
| Ids are one format: a type prefix plus a UUIDv7, e.g. `itm_0193…`, `evd_0193…` | carried from v1.1 |

## Delegated

Module and file layout, internal interfaces, test strategy, CI wiring, logging, client component structure, docx layout constants and user-facing copy are handed to the receiving team. See `06`. They are not restated here.

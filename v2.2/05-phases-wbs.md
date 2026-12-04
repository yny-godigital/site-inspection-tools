# Phases and work breakdown

No estimates and no capacity tables in this plan; estimation is developer work (D-25). Every work package carries a machine-checkable acceptance test — a check an agent can run: a command, an HTTP assertion or a grep.

## Phases

| Phase | Outcome | Exit criteria |
|---|---|---|
| P1 | Platform: repo, schema, repository, auth, error shape, setup, install/run | Sign in works, restart logs out, every error uses the one shape, setup seeds the project/accounts/token, the app runs from the install folder on a clean Windows machine |
| P2 | Report management: report list, create report, template store and versions, builder, structure generation, template modify with impact, item rows, soft delete, activity log | A template built in the app saves as an immutable version; a report is created from it; a modify impact preview and apply soft-deactivate removed content |
| P3 | Execution: navigation, search, item save with revision conflict, site evidence with the tree, SCADA screenshot and screen recording, form completion and progress | Two engineers save one item without loss; evidence lands in the named tree; Start/Stop recording produces SCADA evidence; Ready/Complete/reopen behave per the state machine |
| P4 | SCADA inbox, capture trigger and client guards: inbox endpoint, attach, trigger client and controls, unsaved-changes guard, connection loss | A posted file attaches as SCADA evidence; a triggered capture returns through the inbox and links to its request; guards behave per F-unsaved and F-offline |
| P5 | Report output: docx generator and download | The generated docx opens in Word and LibreOffice with the required content and filenames |
| P6 | Concurrency and template-change hardening: change detection, sync/continue, save-time compatibility check | The R62 acceptance passes against a live template change |

## WBS

```
1 SAT PoC v1 R1
  1.1 Platform
    WP-1.1.1 Repository, build and toolchain            [ENABLER]
    WP-1.1.2 Configuration constants module             [ENABLER]
    WP-1.1.3 Schema and migrations                      [ENABLER]
    WP-1.1.4 Repository module and transactions         [ENABLER]
    WP-1.1.5 Local accounts, sessions and role check
    WP-1.1.6 Setup and seed command
    WP-1.1.7 Minimal install and run package
  1.2 Report management
    WP-1.2.1 Error catalogue and response shape
    WP-1.2.2 Report list and filters
    WP-1.2.3 Create report flow
    WP-1.2.4 Template store and immutable versions
    WP-1.2.5 Builder API and payload contract
    WP-1.2.6 Builder client screens
    WP-1.2.7 Structure generation, preview and template save
    WP-1.2.8 Template modify with impact and apply
    WP-1.2.9 Test item rows configuration
    WP-1.2.10 Soft delete for schema and items
    WP-1.2.11 Activity log
  1.3 Execution
    WP-1.3.1 Execution navigation read models
    WP-1.3.2 Item search and filters
    WP-1.3.3 Item detail screen and result save
    WP-1.3.4 Site evidence upload and preview
    WP-1.3.5 Evidence store, tree and soft remove
    WP-1.3.6 Form completion and reopen
    WP-1.3.7 Progress computation
    WP-1.3.8 SCADA screenshot and screen recording capture
  1.4 SCADA inbox, trigger and client guards
    WP-1.4.1 Capture inbox endpoint
    WP-1.4.2 Inbox list, attach and discard
    WP-1.4.3 Unsaved-changes guard and connection-loss handling
    WP-1.4.4 Capture trigger client and request store
    WP-1.4.5 SCADA trigger controls and states
  1.5 Report output
    WP-1.5.1 Docx generator
    WP-1.5.2 Report download and streaming
  1.6 Concurrency and change hardening
    WP-1.6.1 Template-change detection and sync/continue
    WP-1.6.2 Save-time compatibility check
    WP-1.6.3 Revision conflict hardening
```

## Work packages

Acceptance tests are runnable by an agent. `curl`-shaped tests assume a running Hub seeded by WP-1.1.6.

| WP | Done when | Acceptance test | Traces to |
|---|---|---|---|
| WP-1.1.1 [ENABLER] | The repo builds, lints and runs tests on Windows and Linux from one command | `npm ci && npm run build && npm test` exits 0 on a clean clone | all |
| WP-1.1.2 [ENABLER] | Every limit, cap and path constant lives in the configuration module | A grep test finds no numeric literal above 60 outside the config module | R82, R83 |
| WP-1.1.3 [ENABLER] | The schema in `03 § Data` exists as migrations with `active`/`removed_*` columns where required | Running migrations on an empty database creates every table; `npm test -- schema` exits 0 | all |
| WP-1.1.4 [ENABLER] | All SQL sits in the repository module; multi-row transitions are transactional | A grep test finds no SQL outside the repository module; a forced mid-transition failure leaves the database unchanged | R48, R49 |
| WP-1.1.5 | Local accounts, session cookie, one role check per route, restart invalidation | Wrong password → 401 with the one error shape; correct → 200 and `GET /me` returns the engineer's name; restart → next request 401; grep test fails on a role read outside the auth module | R1, R2, R3, R4 |
| WP-1.1.6 | Setup migrates, seeds one project, accounts, the inbox token, the capture-tool connection (base URL and tool-issued token), the pilot sample template and one sample report with items | Running setup twice leaves one project row and the same account set; the fixture template appears in `GET /templates`; the sample report appears in `GET /reports` with its items; the token authenticates `POST /inbox/capture`; the tool base URL and token are stored and never logged | R81, R70, R84 |
| WP-1.1.7 | Minimal install and run package; no backup/restore command | Copy the folder to a clean Windows machine, run the install script, reach the app over HTTP; the package contains no backup or restore command | R80 |
| WP-1.2.1 | The closed error catalogue is enforced | A test enumerates every code in `architecture/contracts/error-catalogue.md` with its status; a forced exception returns `internal_error` in the one shape with no stack trace | R74 |
| WP-1.2.2 | Report list with the four filters and clear | The seeded report shows code, description, status and progress; a status filter hides others; Clear Filters restores the list | R10, R11 |
| WP-1.2.3 | Create report: mandatory validation, duplicate refusal, retention across navigation, cancel; the report row is created after Save Configuration | Missing code → 422 naming the field; duplicate code → 409 `duplicate_report_code`; values survive navigating to the builder and back; Cancel creates no report; `POST /reports` runs after `POST /templates` | R12, R13 |
| WP-1.2.4 | Template store; every save creates an immutable version | Two saves produce two versions; the earlier payload is byte-identical after the second save; `POST /templates` with an invalid payload returns 422 `template_invalid` | R30 |
| WP-1.2.5 | Builder API and payload contract; payload validates against `architecture/contracts/template.schema.json` | The template fixture validates; sections/narrative/page orientation/fields/forms/headers/columns/remarks/evidence/signature CRUD through the builder payload round-trips | R15, R20–R28 |
| WP-1.2.6 | Builder screens: hierarchy, narrative, page setup, navigation with pending changes, removal confirmation with affected children | Two sections configured with narrative; unsaved edits survive navigating between them; a landscape override renders landscape; removing a section with two forms lists both and requires confirmation | R14, R15, R20–R28 |
| WP-1.2.7 | Structure generation and preview | `POST /templates/preview` lists the sections, forms and columns in sequence before generation; `POST /templates` then `POST /reports` creates the report; `GET /reports/{id}` shows the generated structure; the item screen renders one control per column by data type | R29, R14, R15 |
| WP-1.2.8 | Template modify: pending changes, impact dry-run, confirm, apply with `base_version`, soft-deactivation and evidence moves | Impact on a payload removing a column and a sub-form names the column, the deactivated items and the affected items; apply with the current `base_version` creates the next version, keeps the values, moves the deactivated item's folder under `<Form>/_Removed/<ItemNo>_<Tag>/`, and leaves active items unchanged; a stale base returns 409 `config_changed` | R31, R32 |
| WP-1.2.9 | Test item rows: add, modify, remove, sequence, stable ids, `prefill_required` flags, removal confirmation | Two added items keep stable ids across a reload; a `prefill_required` column flags a lacking item; removing an item with saved values asks for confirmation and moves its evidence folder to `_Removed/` | R33 |
| WP-1.2.10 | Soft delete: marked inactive with actor/time, excluded from lists, searches, progress and evidence; relationships retained | After delete the item is absent from the item list and progress; its values and evidence rows remain; its evidence folder moves to `_Removed/`; a stale cached screen refreshes to the deleted state | R34 |
| WP-1.2.11 | Activity log: one row per state change; per-record attribution | One item driven end to end yields ordered rows for create, save, complete, reopen, delete and discard; each entity row names actor and time | R73 |
| WP-1.3.1 | Navigation read models: report → section → form → sub-form → item | A form with two sub-forms opens the sub-form list; one without opens the item list; back retains position | R40, R41, R43 |
| WP-1.3.2 | Item search and filters with retained state | Searching a tag returns the item with its section/form/status; returning retains the search; Clear All empties it; a no-results message shows | R42 |
| WP-1.3.3 | Item screen and result save: validation, incomplete saves, independent merge, retry | Values-only save leaves evidence unchanged; evidence-only save leaves values unchanged; invalid value → 422 naming the column; failed save retains prior state and retries | R44, R48 |
| WP-1.3.4 | Site evidence: multiple files, camera/upload, preview, OK/Cancel, per-file remove, limits | Two photos persist on one item; Cancel discards only the new capture; removing one leaves the other; a 20 MB image uploads and a larger one is refused 413 before the body is read; an 11-minute video returns `video_too_long` | R45, R82 |
| WP-1.3.5 | Evidence store, tree and soft remove | An upload lands at `<ProjectCode>/<SATReportCode>/<SectionNo>_<Name>/<FormNo>_<Name>/<ItemNo>_<Tag>/Site/` with a convention filename; a second upload reuses the folder; a remove moves the bytes to the nearest `_Removed/` and marks the row | R47 |
| WP-1.3.6 | Form completion gate and reopen | Complete refused with `blocking_items` when an item is not Ready; a valid Complete sets the form; an edit afterwards reopens it in the same transaction (`form_reopened: true`) | R50 |
| WP-1.3.7 | Progress computation and report status | One of three items Ready → report `In progress`; all forms Ready → `Ready to complete`; all forms Complete → `Complete`; timing test p95 < 300 ms on list and item screens at 2,000 active items; 10 concurrent saves complete without 5xx | R51, R83 |
| WP-1.3.8 | SCADA screenshot and screen recording: Capture Screenshot, Start/Stop Recording, indicator, preview/OK/Cancel, associate to form/item, caps | Start Recording then Stop Recording produces a video associated with the item and stored as SCADA evidence with metadata; a screenshot capture uploads the same way; an unsupported browser or denied permission shows the message and leaves Upload and the inbox available; an 11-minute recording returns `video_too_long` | R46, R82 |
| WP-1.4.1 | Capture inbox endpoint: multipart, metadata, bearer token, `Idempotency-Key`, 201 | Correct POST → 201 with id; same key twice → same id, one file; wrong token → 401; same key different bytes → 409 `idem_conflict`; oversize → 413 | R70, R82 |
| WP-1.4.2 | Inbox list, attach, discard | A posted file appears in `GET /inbox`; attach creates SCADA evidence at the configured level and marks the item consumed; a second attach returns 409 `inbox_consumed`; discard moves bytes to `_Discarded/` | R46 |
| WP-1.4.3 | Client guards: unsaved changes and connection loss | Editing then navigating prompts; Stay keeps the edit; Discard drops it; Hub stopped → banner shows, save refused, edit retained; Hub restarted → save succeeds | R60, R61 |
| WP-1.4.4 | Capture trigger client and request store: `POST /capture-requests`, request rows (`sent` → `arrived`, `stopped_at`), calls to the tool per `architecture/contracts/capture-trigger.md`, `request_id` threading into inbox metadata | Against the mock capture tool: a screenshot trigger returns 201 with a request id and the tool's inbox POST links to it (`arrived`); an unreachable tool keeps the request `sent` and returns 502 `capture_tool_unavailable` with the cause; a stop reuses the start's request id | R84 |
| WP-1.4.5 | SCADA trigger controls and states: Trigger Screenshot, Start/Stop Recording via the tool, recording indicator, cause messages | Each control drives the mock capture tool; a triggered recording shows the indicator until stop or the 10-minute cap; error causes show inline with Upload and in-app capture available | R84, R46 |
| WP-1.5.1 | Docx generator: A4, orientation overrides, sections with narrative, forms with headers/columns/rows/remarks, evidence filenames, signature lines, repeated table headers, whole rows | The fixture report generates a docx that opens in Word and LibreOffice with no repair prompt; every active form appears with rows, remarks, statuses and evidence filenames; a landscape form renders landscape; no image is embedded | R71 |
| WP-1.5.2 | Download and streaming, filename pattern, no stored artefact | `GET /reports/{id}/docx` streams with `Content-Disposition` `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx`; two requests both succeed; no docx file appears in the evidence store | R72 |
| WP-1.6.1 | Change detection and sync/continue | Engineer B applies a template change; engineer A's screen is notified and offers Sync (with discard confirmation) or Continue with a visible banner; Sync refreshes and discards unsaved changes only after confirmation | R62 |
| WP-1.6.2 | Save-time compatibility check | A save writing a removed column's value returns 409 `incompatible_save` naming the column and is not applied; a compatible save succeeds and then refreshes | R62 |
| WP-1.6.3 | Revision conflict hardening | A and B load one item; A saves; B saves at the old revision → 409 `revision_conflict` with `current`; B reloads, re-applies, saves again successfully; neither party's data is lost | R49 |

## Trace summary

- Requirements: `50` (R1–R4, R10–R15, R20–R34, R40–R51, R60–R62, R70–R74, R80–R84) · all covered
- Work packages: `36` · enablers: `4` (WP-1.1.1–WP-1.1.4)
- Every requirement traces to at least one WP; every WP traces to a requirement or is `[ENABLER]`
- WBS corrections stay visible for the BA (`architecture/decisions-and-open-items.md § WBS corrections open with the BA`)

## Dependencies

| Phase | Depends on |
|---|---|
| P2 | P1 (platform, error shape, setup) |
| P3 | P2 (report, structure, items exist to execute) |
| P4 | P3 (evidence paths exist for attach) |
| P5 | P3 (statuses, progress and evidence filenames exist to render) |
| P6 | P3 (save path exists to harden) |

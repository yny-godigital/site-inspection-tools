# Phases and work breakdown

No estimates and no capacity tables in this plan; estimation is developer work (`00` no-estimate rule). Every work package carries a machine-checkable acceptance test — a check an agent can run: a command, an HTTP assertion or a grep.

## Phases

| Phase | Outcome | Exit criteria | Includes |
|---|---|---|---|
| P1 | Platform: repo, schema, repository, auth, error shape, setup, install/run | Sign in works, restart logs out, every error uses the one shape, setup seeds the project/accounts/token, the app runs from the install folder on a clean Windows machine | WP-1.1.1–WP-1.1.7 |
| P2 | Report management: report list, create report, template store and versions, builder, structure generation, template modify with impact, item rows, soft delete, activity log | A template built in the app saves as an immutable version; a report is created from it; a modify impact preview and apply soft-deactivate removed content | WP-1.2.1–WP-1.2.11 |
| P3 | Execution: navigation, search, item save with revision conflict, site evidence with the tree, SCADA screenshot and screen recording, form completion and progress | Two engineers save one item without loss; evidence lands in the named tree; Start/Stop recording produces SCADA evidence; Ready/Complete/reopen behave per the state machine | WP-1.3.1–WP-1.3.8 |
| P4 | SCADA inbox, capture trigger and client guards: inbox endpoint, attach, trigger client and controls, unsaved-changes guard, connection loss | A posted file attaches as SCADA evidence; a triggered capture returns through the inbox and links to its request; guards behave per F-unsaved and F-offline | WP-1.4.1–WP-1.4.5 |
| P5 | Report output: docx generator and download | The generated docx opens in Word and LibreOffice with the required content and filenames | WP-1.5.1, WP-1.5.2 |
| P6 | Concurrency and template-change hardening: change detection, sync/continue, save-time compatibility check | The R62 acceptance passes against a live template change | WP-1.6.1–WP-1.6.3 |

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

## WBS dictionary

One row per leaf package. `Spec` is the column that turns this into a delegation sheet:
it names where the design for the package lives, so a receiver reads two sections instead of
seven documents. Acceptance tests are runnable by an agent. `curl`-shaped tests assume a running Hub seeded by WP-1.1.6.

| WP | Title | Traces | Owner | Depends on | Phase | Acceptance | Spec | Consumes | Produces |
|---|---|---|---|---|---|---|---|---|---|
| WP-1.1.1 | Repository, build and toolchain | [ENABLER] for WP-1.1.5 | platform | — | P1 | `dotnet restore && dotnet build && dotnet test` exits 0 on a clean clone | 03 § Components | — | .NET build, test runner, repository layout |
| WP-1.1.2 | Configuration constants module | [ENABLER] for WP-1.3.4 | platform | WP-1.1.1 | P1 | A grep test finds no numeric literal above 60 outside the config module; R82 and R83 caps are read from one place | 03 § NFR numbers | repository, build | configuration module, cap constants |
| WP-1.1.3 | Schema and migrations | [ENABLER] for WP-1.1.5 | hub developer | WP-1.1.1 | P1 | Running migrations on an empty database creates every table; `dotnet test --filter schema` exits 0 | 03 § Data | configuration module | schema, migrations, tables |
| WP-1.1.4 | Repository module and transactions | [ENABLER] for WP-1.3.3 | hub developer | WP-1.1.3 | P1 | A grep test finds no SQL outside the repository module; a forced mid-transition failure leaves the database unchanged | 03 § Data | schema, tables, migrations | repository module, transactions |
| WP-1.1.5 | Local accounts, sessions and role check | R1, R2, R3, R4 | hub developer | WP-1.1.4 | P1 | Wrong password → 401 with the one error shape; correct → 200 and `GET /me` returns the engineer's name; restart → next request 401; grep test fails on a role read outside the auth module | 03 § Auth and activity | repository module, transactions, configuration module | session auth, password hashing, role check |
| WP-1.1.6 | Setup and seed command | R81, R70, R84 | hub developer | WP-1.1.5 | P1 | Running setup twice leaves one project row and the same account set; the fixture template appears in `GET /templates`; the sample report appears in `GET /reports` with its items; the token authenticates `POST /inbox/capture`; the tool base URL and token are stored and never logged | 03 § Data | session auth, password hashing, repository module | setup command, seeded project, fixture template, sample report, capture tool token |
| WP-1.1.7 | Minimal install and run package | R80 | platform | WP-1.1.6 | P1 | Copy the folder to a clean Windows machine, run the install script, reach the app over HTTP; the package contains no backup or restore command | 03 § Environments | setup command, seeded project, sample report | install package, run package |
| WP-1.2.1 | Error catalogue and response shape | R74 | hub developer | WP-1.1.5 | P1 | A test enumerates every code in `04 § Errors` with its status; a forced exception returns `internal_error` in the one shape with no stack trace | 03 § External contracts | repository module, transactions | error catalogue, response shape |
| WP-1.2.2 | Report list and filters | R10, R11 | client developer | WP-1.2.1 | P1 | The seeded report shows code, description, status and progress; a status filter hides others; Clear Filters restores the list | 04 § Screens, 04 § Route coverage | error catalogue, response shape, repository module, sample report | report list read model, status filters |
| WP-1.2.3 | Create report flow | R12, R13 | client developer | WP-1.2.2 | P1 | Missing code → 422 naming the field; duplicate code → 409 `duplicate_report_code`; values survive navigating to the builder and back; Cancel creates no report; `POST /reports` runs after `POST /templates` | 04 §F1 | report list read model, error catalogue | create report flow, duplicate code check |
| WP-1.2.4 | Template store and immutable versions | R30 | hub developer | WP-1.2.3 | P1 | Two saves produce two versions; the earlier payload is byte-identical after the second save; `POST /templates` with an invalid payload returns 422 `template_invalid` | 04 §F2 | create report flow, repository module | template store, immutable versions |
| WP-1.2.5 | Builder API and payload contract | R15, R20-R28 | hub developer | WP-1.2.4 | P1 | The seed fixture validates against the payload schema (`04 § Data shapes`); sections/narrative/page orientation/fields/forms/headers/columns/remarks/evidence/signature CRUD through the builder payload round-trips | 04 §F2, 03 § Data, 04 § Data shapes | template store, immutable versions, error catalogue | builder API, template payload contract |
| WP-1.2.6 | Builder client screens | R14, R15, R20-R28 | client developer | WP-1.2.5 | P1 | Two sections configured with narrative; unsaved edits survive navigating between them; a landscape override renders landscape; removing a section with two forms lists both and requires confirmation | 04 §F2, 04 § Screens | builder API, template payload contract | builder screens, unsaved edit retention |
| WP-1.2.7 | Structure generation, preview and template save | R29, R14, R15 | hub developer | WP-1.2.6 | P1 | `POST /templates/preview` lists the sections, forms and columns in sequence before generation; `POST /templates` then `POST /reports` creates the report; `GET /reports/{id}` shows the generated structure; the item screen renders one control per column by data type | 04 §F2 | builder API, template payload contract, builder screens | structure generation, structure preview, template save |
| WP-1.2.8 | Template modify with impact and apply | R31, R32 | hub developer | WP-1.2.7 | P1 | Impact on a payload removing a column and a sub-form names the column, the deactivated items and the affected items; apply with the current `base_version` creates the next version, keeps the values, moves the deactivated item's folder under `<Form>/_Removed/<ItemNo>_<Tag>/`, and leaves active items unchanged; a stale base returns 409 `config_changed` | 04 §F3, 04 § State machines | structure generation, template store, immutable versions | template impact preview, template apply |
| WP-1.2.9 | Test item rows configuration | R33 | hub developer | WP-1.2.8 | P1 | Two added items keep stable ids across a reload; a `prefill_required` column flags a lacking item; removing an item with saved values asks for confirmation and moves its evidence folder to `_Removed/` | 04 §F9 | template apply, repository module | test item rows editor, prefill flags |
| WP-1.2.10 | Soft delete for schema and items | R34 | hub developer | WP-1.2.9 | P1 | After delete the item is absent from the item list and progress; its values and evidence rows remain; its evidence folder moves to `_Removed/`; a stale cached screen refreshes to the deleted state | 04 § State machines | test item rows editor, template apply | soft delete, removed folder moves |
| WP-1.2.11 | Activity log | R73 | hub developer | WP-1.2.7 | P1 | One item driven end to end yields ordered rows for create, save, complete, reopen, delete and discard; each entity row names actor and time | 03 § Auth and activity | repository module, response shape | activity log, action vocabulary |
| WP-1.3.1 | Execution navigation read models | R40, R41, R43 | hub developer | WP-1.2.7 | P1 | A form with two sub-forms opens the sub-form list; one without opens the item list; back retains position | 04 §F4 | template payload contract, repository module | execution read models, form navigation |
| WP-1.3.2 | Item search and filters | R42 | hub developer | WP-1.3.1 | P1 | Searching a tag returns the item with its section/form/status; returning retains the search; Clear All empties it; a no-results message shows | 04 §F4 | execution read models, repository module | item search, status filters |
| WP-1.3.3 | Item detail screen and result save | R44, R48 | client developer | WP-1.3.2 | P1 | Values-only save leaves evidence unchanged; evidence-only save leaves values unchanged; invalid value → 422 naming the column; failed save retains prior state and retries | 04 §F4 | item search, execution read models, error catalogue | item screen, values save and merge |
| WP-1.3.4 | Site evidence upload and preview | R45, R82 | client developer | WP-1.3.3 | P1 | Two photos persist on one item; Cancel discards only the new capture; removing one leaves the other; a 20 MB image uploads and a larger one is refused 413 before the body is read; an 11-minute video returns `video_too_long`; the same `Idempotency-Key` sent twice stores one file | 04 §F5 | item screen, values save and merge, configuration module | site evidence upload, image preview |
| WP-1.3.5 | Evidence store, tree and soft remove | R47 | hub developer | WP-1.3.4 | P1 | An upload lands at `<ProjectCode>/<SATReportCode>/<SectionNo>_<Name>/<FormNo>_<Name>/<ItemNo>_<Tag>/Site/` with a convention filename; a second upload reuses the folder; a remove moves the bytes to the nearest `_Removed/` and marks the row | 04 §F5, 03 § Data | site evidence upload, image preview, repository module | evidence tree, evidence paths, soft remove |
| WP-1.3.6 | Form completion and reopen | R50 | hub developer | WP-1.3.5 | P1 | Complete refused with `blocking_items` when an item is not Ready; a valid Complete sets the form; an edit afterwards reopens it in the same transaction (`form_reopened: true`) | 04 §F7 | item screen, values save and merge | form completion, form reopen |
| WP-1.3.7 | Progress computation | R51, R83 | hub developer | WP-1.3.6 | P1 | One of three items Ready → report `In progress`; all forms Ready → `Ready to complete`; all forms Complete → `Complete`; timing test p95 < 300 ms on list and item screens at 2,000 active items; 10 concurrent saves complete without 5xx | 04 § State machines, 03 § NFR numbers | form completion, form reopen, repository module | progress computation, report status |
| WP-1.3.8 | SCADA screenshot and screen recording capture | R46, R82 | client developer | WP-1.3.3 | P1 | Start Recording then Stop Recording produces a video associated with the item and stored as SCADA evidence with metadata; a screenshot capture uploads the same way; an unsupported browser or denied permission shows the message and leaves Upload and the inbox available; an 11-minute recording returns `video_too_long` | 04 §F6 | item screen, configuration module, error catalogue | screen recording, screenshot capture, scada evidence |
| WP-1.4.1 | Capture inbox endpoint | R70, R82 | hub developer | WP-1.1.6 | P1 | Correct POST → 201 with id; same key twice → same id, one file; wrong token → 401; same key different bytes → 409 `idem_conflict`; oversize → 413 | 03 § External contracts | setup command, capture tool token, error catalogue | inbox capture endpoint, idempotency key check |
| WP-1.4.2 | Inbox list, attach and discard | R46 | hub developer | WP-1.4.1 | P1 | A posted file appears in `GET /inbox`; attach creates SCADA evidence at the configured level and marks the item consumed; a second attach returns 409 `inbox_consumed`; discard moves bytes to `_Discarded/` | 04 §F6 | inbox capture endpoint, repository module | inbox list, attach, discard |
| WP-1.4.3 | Unsaved-changes guard and connection-loss handling | R60, R61 | client developer | WP-1.3.3 | P1 | Editing then navigating prompts; Stay keeps the edit; Discard drops it; Hub stopped → banner shows, save refused, edit retained; Hub restarted → save succeeds | 04 § Failure and empty states | item screen | unsaved changes guard, connection loss handling |
| WP-1.4.4 | Capture trigger client and request store | R84 | hub developer | WP-1.4.1 | P1 | Against the mock capture tool: a screenshot trigger returns 201 with a request id, the tool call carries the item's `scada_target`, and the tool's inbox POST links to it (`arrived`); an item with no target returns 422 naming the item and the tool is not called; an unreachable tool keeps the request `sent` and returns 502 `capture_tool_unavailable` with the cause; a stop reuses the start's request id | 03 § External contracts | configuration module, error catalogue, repository module | capture trigger client, capture request store |
| WP-1.4.5 | SCADA trigger controls and states | R84, R46 | client developer | WP-1.4.4 | P1 | Each control drives the mock capture tool; a triggered recording shows the indicator until stop or the 10-minute cap; error causes show inline with Upload and in-app capture available | 04 §F6, 04 § Failure and empty states | capture trigger client, screen recording, scada evidence | trigger controls, recording indicator |
| WP-1.5.1 | Docx generator | R71 | hub developer | WP-1.3.7 | P1 | The fixture report generates a docx that opens in Word and LibreOffice with no repair prompt; every active form appears with rows, remarks, statuses and evidence filenames; a landscape form renders landscape; no image is embedded | 03 § Data, 04 § Rules and limits | progress computation, template payload contract | docx generator |
| WP-1.5.2 | Report download and streaming | R72 | hub developer | WP-1.5.1 | P1 | `GET /reports/{id}/docx` streams with `Content-Disposition` `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx`; two requests both succeed; no docx file appears in the evidence store | 03 § External contracts | docx generator | report download, docx streaming |
| WP-1.6.1 | Template-change detection and sync/continue | R62 | client developer | WP-1.2.8 | P1 | Engineer B applies a template change; engineer A's screen is notified and offers Sync (with discard confirmation) or Continue with a visible banner; Sync refreshes and discards unsaved changes only after confirmation | 04 §F8 | template apply, values save and merge | template change detection, sync and continue |
| WP-1.6.2 | Save-time compatibility check | R62 | hub developer | WP-1.2.8 | P1 | A save writing a removed column's value returns 409 `incompatible_save` naming the column and is not applied; a compatible save succeeds and then refreshes | 04 §F8 | template apply, values save and merge, error catalogue | save time compatibility check |
| WP-1.6.3 | Revision conflict hardening | R49 | hub developer | WP-1.3.3 | P1 | A and B load one item; A saves; B saves at the old revision → 409 `revision_conflict` with `current`; B reloads, re-applies, saves again successfully; neither party's data is lost | 04 §F4, 04 § State machines | values save and merge, error catalogue | revision conflict check, merge |

## Trace summary

- Requirements: `50` (R1–R4, R10–R15, R20–R34, R40–R51, R60–R62, R70–R74, R80–R84) · all covered
- Work packages: `36` · enablers: `4` (WP-1.1.1–WP-1.1.4)
- Every requirement traces to at least one WP; every WP traces to a requirement or is `[ENABLER]`
- Bug: nine WBS rows are still open with the BA and nothing is traced to them: Summary row 21,
  the EPO release, the R2 year, the offline clauses, the R2 template overlap, missing acceptance
  criteria, missing NFRs, signature without a requirement, and the `RXXXX` placeholder. The
  recording scope is closed. Dropping a row from this list is a plan change.

## Sequence

Order only, never calendar dates. The picture is the dependency graph from the dictionary;
the table above it is the record, and a package drawn here that no row holds is a defect.

```mermaid
flowchart LR
  subgraph P1["P1"]
    direction TB
    n___1_1_1["WP-1.1.1"]
    n___1_1_2["WP-1.1.2"]
    n___1_1_3["WP-1.1.3"]
    n___1_1_4["WP-1.1.4"]
    n___1_1_5["WP-1.1.5"]
    n___1_1_6["WP-1.1.6"]
    n___1_1_7["WP-1.1.7"]
    n___1_2_1["WP-1.2.1"]
    n___1_2_2["WP-1.2.2"]
    n___1_2_3["WP-1.2.3"]
    n___1_2_4["WP-1.2.4"]
    n___1_2_5["WP-1.2.5"]
    n___1_2_6["WP-1.2.6"]
    n___1_2_7["WP-1.2.7"]
    n___1_2_8["WP-1.2.8"]
    n___1_2_9["WP-1.2.9"]
    n___1_2_10["WP-1.2.10"]
    n___1_2_11["WP-1.2.11"]
    n___1_3_1["WP-1.3.1"]
    n___1_3_2["WP-1.3.2"]
    n___1_3_3["WP-1.3.3"]
    n___1_3_4["WP-1.3.4"]
    n___1_3_5["WP-1.3.5"]
    n___1_3_6["WP-1.3.6"]
    n___1_3_7["WP-1.3.7"]
    n___1_3_8["WP-1.3.8"]
    n___1_4_1["WP-1.4.1"]
    n___1_4_2["WP-1.4.2"]
    n___1_4_3["WP-1.4.3"]
    n___1_4_4["WP-1.4.4"]
    n___1_4_5["WP-1.4.5"]
    n___1_5_1["WP-1.5.1"]
    n___1_5_2["WP-1.5.2"]
    n___1_6_1["WP-1.6.1"]
    n___1_6_2["WP-1.6.2"]
    n___1_6_3["WP-1.6.3"]
  end
  n___1_1_1 --> n___1_1_2
  n___1_1_1 --> n___1_1_3
  n___1_1_3 --> n___1_1_4
  n___1_1_4 --> n___1_1_5
  n___1_1_5 --> n___1_1_6
  n___1_1_6 --> n___1_1_7
  n___1_1_5 --> n___1_2_1
  n___1_2_1 --> n___1_2_2
  n___1_2_2 --> n___1_2_3
  n___1_2_3 --> n___1_2_4
  n___1_2_4 --> n___1_2_5
  n___1_2_5 --> n___1_2_6
  n___1_2_6 --> n___1_2_7
  n___1_2_7 --> n___1_2_8
  n___1_2_8 --> n___1_2_9
  n___1_2_9 --> n___1_2_10
  n___1_2_7 --> n___1_2_11
  n___1_2_7 --> n___1_3_1
  n___1_3_1 --> n___1_3_2
  n___1_3_2 --> n___1_3_3
  n___1_3_3 --> n___1_3_4
  n___1_3_4 --> n___1_3_5
  n___1_3_5 --> n___1_3_6
  n___1_3_6 --> n___1_3_7
  n___1_3_3 --> n___1_3_8
  n___1_1_6 --> n___1_4_1
  n___1_4_1 --> n___1_4_2
  n___1_3_3 --> n___1_4_3
  n___1_4_1 --> n___1_4_4
  n___1_4_4 --> n___1_4_5
  n___1_3_7 --> n___1_5_1
  n___1_5_1 --> n___1_5_2
  n___1_2_8 --> n___1_6_1
  n___1_2_8 --> n___1_6_2
  n___1_3_3 --> n___1_6_3
```

- P1 exits before P2 starts, P2 before P3. P4, P5 and P6 all start once P3's save path exists.
- WP-1.4.1 waits on the setup-seeded inbox token (WP-1.1.6), not on P3.
- WP-1.6.1 and WP-1.6.2 wait on the template-apply path (WP-1.2.8); they do not wait for P3.

## Dependencies

| Phase | Depends on |
|---|---|---|---|
| P2 | P1 (platform, error shape, setup) |
| P3 | P2 (report, structure, items exist to execute) |
| P4 | P3 (evidence paths exist for attach) |
| P5 | P3 (statuses, progress and evidence filenames exist to render) |
| P6 | P3 (save path exists to harden) |

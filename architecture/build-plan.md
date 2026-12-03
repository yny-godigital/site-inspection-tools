# Build plan

Task-level done-when checks. Every check is runnable by an agent: a command, an HTTP assertion or a grep. Phases and work-package ids come from `../05-phases-wbs.md`; this file is the execution order and the test text.

## Global definition of done

- `npm ci && npm run build && npm test` exits 0 on a clean clone.
- No SQL outside the repository module (grep test).
- No numeric literal above 60 outside the configuration module (grep test).
- No role read outside the auth module (grep test).
- Every error path returns the one shape from `architecture/contracts/error-catalogue.md`.
- Every state-changing route writes its activity row.

## Phase A — Platform (P1)

| Order | Task | Done when (check) |
|---|---|---|
| A1 | Repo, toolchain, lint, test runner | clean clone builds and tests green |
| A2 | Configuration constants module | grep test passes |
| A3 | Schema and migrations | migration run on an empty DB creates every table in `03 § Data` |
| A4 | Repository module and transactions | grep test passes; forced mid-transition failure leaves no partial row |
| A5 | Auth: accounts, sessions, role check, restart invalidation | wrong password → 401 `invalid_credentials`; correct → 200 + `GET /me` returns the name; restart → 401 |
| A6 | Setup and seed command | two runs → one project, same accounts, fixture template in `GET /templates`, sample report with items in `GET /reports`, token works on `POST /inbox/capture`, tool base URL and token stored |
| A7 | Install and run package | install script on a clean Windows machine serves the app; no backup command exists |

## Phase B — Report management (P2)

| Order | Task | Done when (check) |
|---|---|---|
| B1 | Error catalogue enforcement | enumerated-code test passes; forced exception returns `internal_error` |
| B2 | Report list and filters | seeded report shows all five columns; filter + clear behave |
| B3 | Create report | missing field → 422; duplicate → 409 `duplicate_report_code`; retention + Cancel behave |
| B4 | Template store | two saves → two versions; earlier payload unchanged; invalid payload → 422 `template_invalid` |
| B5 | Builder API + payload contract | fixture validates against `architecture/contracts/template.schema.json`; payload round-trip preserves ids, sequences, narrative and page orientation |
| B6 | Builder screens | pending changes survive navigation; narrative and page setup save; removal confirmation lists affected children |
| B7 | Structure generation and preview | preview lists sections/forms/columns in sequence; generated report details match; item controls match data types |
| B8 | Template modify with impact | impact names removed columns/items/evidence moves; apply soft-deactivates and moves folders; base-version mismatch → 409 `config_changed` |
| B9 | Test item rows | stable ids; `prefill_required` flags; removal confirmation; evidence folder moves to `_Removed/` |
| B10 | Soft delete | deleted item excluded from lists/progress; rows retained; cached screen refreshes |
| B11 | Activity log | end-to-end item run yields the ordered rows |

## Phase C — Execution (P3)

| Order | Task | Done when (check) |
|---|---|---|
| C1 | Navigation read models | sub-form list vs item list routing; back retains position |
| C2 | Search and filters | tag search returns location+status; state retained; Clear All |
| C3 | Item screen and save | values-only save preserves evidence and vice versa; 422 names columns; failed save retains state |
| C4 | Site evidence upload | two files persist; Cancel discards only the new; limits per `architecture/contracts/error-catalogue.md` |
| C5 | Evidence store and tree | path matches `architecture/contracts/evidence-layout.md`; folder reuse; remove moves bytes to `_Removed/` |
| C6 | Form completion and reopen | `not_ready` names blockers; edit after Complete reopens in-transaction |
| C7 | Progress computation | status derivation test; p95 < 300 ms at 2,000 active items; 10 concurrent saves green |
| C8 | SCADA screenshot and screen recording | Start/Stop produces SCADA evidence; unsupported capture leaves upload and inbox available; video caps enforced |

## Phase D — Inbox and guards (P4)

| Order | Task | Done when (check) |
|---|---|---|
| D1 | Inbox endpoint | idempotent POST; 401/409/413/415 paths per `architecture/contracts/capture-inbox.md` |
| D2 | Attach and discard | attach creates evidence and consumes; second attach → 409; discard keeps bytes |
| D3 | Unsaved-changes guard | prompt on navigate-away; Stay/Discard; failed save keeps protection |
| D4 | Connection-loss handling | Hub down: banner, retained screen, refused save, retained edit; Hub back: save succeeds |
| D5 | Capture trigger client and request store | against the mock capture tool: trigger returns 201 with the request row `sent` for a screenshot and `recording` for a start (the tool leg answers 202), the tool's inbox POST carries the `request_id` and the request becomes `arrived`; unreachable tool → 502 `capture_tool_unavailable` with the cause, request stays `sent` or `recording` |
| D6 | SCADA trigger controls | Trigger Screenshot and Start/Stop Recording drive the mock tool; recording indicator; cause messages with in-app capture and upload available |

## Phase E — Report output (P5)

| Order | Task | Done when (check) |
|---|---|---|
| E1 | Docx generator | fixture report generates; opens in Word and LibreOffice without repair; content matches R71; landscape override renders |
| E2 | Download and streaming | filename pattern; two requests succeed; no stored artefact |

## Phase F — Concurrency and change hardening (P6)

| Order | Task | Done when (check) |
|---|---|---|
| F1 | Change detection and sync/continue | live template change notifies the working engineer; Sync discards only after confirmation |
| F2 | Save-time compatibility | removed-column save → 409 `incompatible_save`, nothing applied; compatible save then refreshes |
| F3 | Revision conflict hardening | two-engineer scenario per WP-1.6.3; no data loss in either direction |

## Dependencies between phases

A → B → C → {D, E, F}. D, E and F can start once C's save and evidence paths exist; F needs C3 and B8.

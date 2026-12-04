# Scope statement

Technical only. Dates, budget, team capacity, site logistics and sign-off are out of this plan (D-23, D-24).

## Problem

A site acceptance test is recorded today on paper and in scattered phone photos, with SCADA screenshots taken by hand at the control room. The R1 pilot replaces that with a site-local SIT Hub: one browser application where an engineer defines the SAT report format, executes the report on tablets, captures site and SCADA evidence with a governed file tree, and generates the A4 docx report.

## Outcome

After R1, an engineer can:

- sign in and work from a report list with status and progress;
- create a SAT report from a saved template or by building the format in the app: sections, section narrative, section fields, forms, form headers, columns, remarks, site/SCADA evidence rules, signature placeholders, page orientation and test-item rows;
- execute the report on tablets over the site intranet: record results and remarks, capture site photos, upload site videos, start and stop SCADA screen recording in the app, attach SCADA screenshots and recordings (including files posted by the external capture tool), and save results and evidence independently without losing either;
- see item, form and report status computed per the agreed rules, and mark each form complete when it is ready;
- keep evidence in a human-readable tree on the Hub, soft-removed rather than deleted;
- download an A4 docx containing results, remarks, evidence filenames, status and signature placeholders, and bundle the evidence files by hand.

## In scope

- A Hub on a site machine: web service, SQLite record store, evidence tree store, template store with immutable versions, docx generator, capture inbox, capture trigger client.
- A browser app served by the Hub: report list, create report, schema builder (including section narrative and page orientation), execution navigation, item screen, site/SCADA evidence areas, Start/Stop screen recording controls, inbox panel, guards.
- The capture inbox REST contract for the external Windows capture tool (multipart, metadata, bearer token, `Idempotency-Key`), and the capture trigger REST contract the Hub calls on the tool (screenshot, start/stop recording, request id, tool-issued token).
- One engineer role, local accounts, session restart invalidation, minimal activity log.
- Soft delete for schema and test items; soft removal for evidence.
- Minimal install and run package for a clean Windows machine.

## Out of scope

| Not doing | Reason |
|---|---|
| ACC bundle, manifest, compile, upload | R2 (D-02) |
| Seal, edition, amendment, content hashing, report version pinning | R2 (D-04, D-20); the design seam stays so R2 adds tables and routes without a rewrite |
| Cloud, SIT Cloud, sync, offline sessions, tablet local database | Always connected on the site intranet (D-03) |
| Claim, lease, 12-hour expiry | Not in the WBS; shared contribution with a revision check instead (D-08) |
| Unattended EPO-triggered capture; streamed/chunked upload; auto-attach of triggered captures; request expiry or retry automation; joint conformance test with the real tool | Capture is manual or engineer-triggered; the Hub triggers the external tool over REST and the tool posts results to the inbox for manual attach; conformance testing with the real tool stays with the tool team (D-07, revised) |
| AI/OCR extraction, AI-assisted setup, model calls | R3 / R2 (Summary sheet) |
| Admin, RBAC, project membership, WhatsApp, share progress | R2 / future |
| Report deletion or archiving | R2 (O-05) |
| Backup and restore | Cut (D-26) |
| Images or video embedded in the report | The evidence tree is the archive (D-12) |
| Signature capture or e-signature | Layout placeholder only (D-16) |
| Instrument-list importer, CLI standard-format import | Items are configured in the builder or seeded (D-05, A6) |
| Multi-project hosting (more than the one seeded project row) | R2; schema ready, data not (D-09) |
| Dates, budget, capacity, site logistics, sign-off | Non-technical (D-24) |

## Deferred

| Deferred | Revisit when |
|---|---|
| ACC bundle: manifest, compile job, upload, acceptance | R2 |
| Seal, edition, amendment, template pinning to a report | R2 |
| Multi-project, end-user template expansion, AI-assisted setup | R2 |
| EPO automated capture, other SCADA tools | R2 |
| Admin/RBAC, share progress | R2 |
| AI extraction of readings | R3 |
| QA/QC, dashboard, planning/scheduling, FAT, video | future |
| Report delete/archive, retention policy beyond "nothing is deleted" | R2 |

## Constraints

| Kind | Value |
|---|---|
| Platform | Node 22 LTS on Windows, HTTP or HTTPS on the site intranet (O-11 fixes the screen-capture secure context), no internet at run time |
| Store | SQLite behind a repository module, single process |
| Runtime dependencies | pinned in `architecture/contracts/dependencies.md` |
| Network | site intranet connectivity across all SAT locations (WBS Notes assumption 1) |
| External tool | a Windows capture tool the Hub triggers over REST and that posts screenshots/recordings to the inbox; owned and tracked outside this plan |
| Screen capture | in-tool SCADA screenshot and screen recording use the browser capture API; a secure context (HTTPS or a trusted intranet origin) is required (O-11) |

## Assumptions

| ID | Assumption | If wrong |
|---|---|---|
| A1 | The site intranet is available and reachable from tablets and the control room throughout the pilot | The pilot cannot run; there is no offline fallback |
| A2 | The external capture tool implements the trigger contract in `architecture/contracts/capture-trigger.md` and posts results to the inbox contract in `architecture/contracts/capture-inbox.md` | The engineer falls back to in-tool capture and manual upload; the trigger controls show the tool as unreachable and the inbox stays unused but harmless |
| A3 | Sub-forms are supported in the sample SAT structure | Sub-form rows and routes stay unused; no schema change |
| A4 | Item values stored as JSON keyed by `column_id` are acceptable | The receiving team may normalise rows later without changing the external contract |
| A5 | The docx generated on demand is sufficient; no stored report artefact | R2 adds pinning and stored editions |
| A6 | The pilot sample structure and test items are seeded by the solution team | Setup runs without the fixture; the engineer builds the template from empty |
| A7 | The sample SAT report, Trigger Tag Mapping and test data are provided by the solution team; the engineer may edit the format in the builder | SCADA screenshots are captured manually against whichever screen the engineer opens |
| A8 | Every `Save Configuration` creates a new immutable template version; the report follows the latest version | R2 adds pinning; the report would follow the latest version without a stored edition |
| A9 | The report includes every active form; inactive content is excluded from the docx, lists, searches and progress | The docx would need an explicit form-selection step |

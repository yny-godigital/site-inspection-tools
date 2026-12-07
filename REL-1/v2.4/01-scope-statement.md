# Scope statement

Technical only. Dates, budget, team capacity, site logistics and sign-off are out of this plan; the pack states what must exist, never how long it takes, what it costs, or who is available.

## Problem

A site acceptance test is recorded today on paper and in scattered phone photos, with SCADA screenshots taken by hand at the control room. The R1 pilot replaces that with a site-local SIT Hub: one browser application where an engineer defines the SAT report format, executes the report on tablets, captures site and SCADA evidence with a governed file tree, and generates the A4 docx report.

## Current state

- Who uses it today: the site engineer records a site acceptance test on paper forms, takes SCADA screenshots by hand at the control room, and keeps phone photos on the device.
- What exists today: no shared record store, no governed evidence tree, no template reuse; the A4 report is assembled by hand from those pieces.
- What must keep working: the paper process stays as the fallback until the pilot is accepted; R1 replaces the paper record only for reports executed in the tool, and nothing else on site depends on the Hub.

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
| ACC bundle, manifest, compile, upload | a release after the multi-project release (R71) |
| Seal, edition, amendment, content hashing, report version pinning | a release after the multi-project release, with the ACC bundle (R30); the design seam stays so that release adds tables and routes without a rewrite |
| Cloud, SIT Cloud, sync, offline sessions, tablet local database | Always connected on the site intranet (A1) |
| Claim, lease, 12-hour expiry | Not in the WBS; shared contribution with a revision check instead (R48, R49) |
| Unattended EPO-triggered capture; streamed/chunked upload; auto-attach of triggered captures; request expiry or retry automation; joint conformance test with the real tool | Capture is manual or engineer-triggered; the Hub triggers the external tool over REST and the tool posts results to the inbox for manual attach; conformance testing with the real tool stays with the tool team (R84, revised in 2.2) |
| AI reading evidence photos or screenshots; AI-designed or AI-suggested templates; model calls for anything else | Out of every release: AI reads source SAT documents only, and the engineer builds the template (see Deferred) |
| Admin, RBAC, project membership, WhatsApp, share progress | a later release |
| Report deletion or archiving | a later release (O5) |
| Backup and restore | Cut (R80) |
| Images or video embedded in the report | The evidence tree is the archive (R71) |
| Signature capture or e-signature | Layout placeholder only (R28) |
| Instrument-list importer, CLI standard-format import | Items are configured in the builder or seeded (R14-R28, A6) |
| Multi-project hosting (more than the one seeded project row) | a later release; schema ready, data not |
| Dates, budget, capacity, site logistics, sign-off | Non-technical: the pack states scope, not a schedule, a budget or a team |

## Deferred

| Deferred | Revisit when |
|---|---|
| ACC bundle: manifest, compile job, upload, acceptance | a release after the multi-project release |
| Seal, edition, amendment, template pinning to a report | the same release as the ACC bundle |
| Multi-project and end-user template expansion | the release after the pilot |
| EPO and other SCADA tools | a later release, engineer-triggered |
| Admin/RBAC, share progress | a later release |
| Extraction of item and reading data from source SAT documents (Excel, Word, PDF, scans, diagrams) | after the multi-project release; the engineer confirms every extracted value |
| Video recording from the capture tool | after the multi-project release |
| QA/QC inspection | future |
| Dashboard | future |
| Planning and scheduling | future |
| FAT | future |
| Report delete/archive, retention policy beyond "nothing is deleted" | a later release |

## Constraints

| Kind | Value |
|---|---|
| Platform | .NET 10 on Windows, HTTP or HTTPS on the site intranet (O11 fixes the screen-capture secure context), no internet at run time |
| Store | SQLite behind a repository module, single process |
| Runtime dependencies | pinned in `03 § Pinned decisions` |
| Network | site intranet connectivity across all SAT locations (WBS Notes assumption 1) |
| External tool | a Windows capture tool on .NET 10, shipped as one API dll plus one app exe, that the Hub triggers over REST and that posts screenshots/recordings to the inbox; owned and tracked outside this plan |
| Screen capture | in-tool SCADA screenshot and screen recording use the browser capture API; a secure context (HTTPS or a trusted intranet origin) is required (O11) |

## Assumptions

| ID | Assumption | If wrong |
|---|---|---|
| A1 | The site intranet is available and reachable from tablets and the control room throughout the pilot | The pilot cannot run; there is no offline fallback |
| A2 | The external capture tool implements the trigger contract and the inbox contract in `04 § Interfaces` | The engineer falls back to in-tool capture and manual upload; the trigger controls show the tool as unreachable and the inbox stays unused but harmless |
| A3 | Sub-forms are supported in the sample SAT structure | Sub-form rows and routes stay unused; no schema change |
| A4 | Item values stored as JSON keyed by `column_id` are acceptable | The receiving team may normalise rows later without changing the external contract |
| A5 | The docx generated on demand is sufficient; no stored report artefact | a later release adds pinning and stored editions |
| A6 | The pilot sample structure and test items are seeded by the solution team | Setup runs without the fixture; the engineer builds the template from empty |
| A7 | The sample SAT report, Trigger Tag Mapping and test data are provided by the solution team; the engineer may edit the format in the builder | SCADA screenshots are captured manually against whichever screen the engineer opens |
| A8 | Every `Save Configuration` creates a new immutable template version; the report follows the latest version | a later release adds pinning; the report would follow the latest version without a stored edition |
| A9 | The report includes every active form; inactive content is excluded from the docx, lists, searches and progress | The docx would need an explicit form-selection step |

## Authority

Scope change and delivery acceptance are not decided in this pack: the plan states what must
exist, and the receiving team sizes and delivers it. The change path after the seal is in
`06 § Change control`.

| Role | Person | Power |
|---|---|---|
| Accepts delivery | Chew | signs off each phase's exit criteria |
| Approves scope change | Chew | sole authority after the seal |

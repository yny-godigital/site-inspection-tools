---
pack: sat-poc-v1
title: SAT PoC v1 — R1 pilot, site-local SIT Hub
status: handed-off
version: 2.3
date: 2026-12-04
requester: not named yet — see 06 § Open, O12
tech_lead: delegated — the receiving team owns the technical shape, per 06 § Delegated
questions_asked: 5 answered by the requester, 6 answered "default" in the migration run
---

# SAT PoC v1 — R1 pilot, site-local SIT Hub

**This pack is:** the agreed boundary, the requirement set, the solution shape, and the work breakdown.
**This pack is not:** an execution plan, a schedule, or a cost baseline.

**Summary (30 seconds):** One site-local SIT Hub with a browser app and a docx report generator. An engineer signs in, creates a SAT report, and either selects a saved template or builds the format in the app: sections, section narrative, section fields, forms, form headers, columns, remarks, site/SCADA evidence rules, signature placeholders, page orientation and test-item rows. Engineers execute the report on tablets over the site intranet: record results and remarks, capture site photos, upload site videos, start and stop SCADA screen recording in the app, trigger the external capture tool for a screenshot or a start/stop recording, and attach the tool's screenshots/recordings from the inbox. Results and evidence save independently and merge; progress is computed; the engineer marks each form complete when it is ready. Evidence lives in a human-readable tree on the Hub. The engineer downloads an A4 docx with results, remarks, evidence filenames, status and signature placeholders, and bundles the evidence files by hand.

## What this delivery is not

The boundary a reader needs before reading any other document. `01 § Out of scope` carries the
reasons; this list is what the reader must not plan for.

- No ACC bundle, manifest, compile or upload; no seal, edition, amendment, content hashing or
  report-version pinning (R2).
- No cloud, sync, offline session or tablet local database. The Hub is always connected on the
  site intranet.
- No claim or lease; two engineers share contribution with a revision check instead.
- No unattended EPO capture, streamed or chunked upload, auto-attach, request expiry or retry
  automation, and no joint conformance test against the real capture tool.
- No OCR, AI extraction or AI-assisted setup.
- No admin, RBAC, project membership or multi-project hosting beyond the one seeded project row.
- No report deletion or archiving; no backup or restore; nothing is physically deleted.
- No images or video embedded in the report; no signature capture or e-signature.
- No instrument-list importer and no CLI format import.
- No dates, budget, capacity, site logistics or sign-off. The pack states scope; the receiving
  team sizes the work.

## Phases

Six phases, each demonstrably working on its own. Order only, never a calendar: the pack states
no dates. The full exit criteria are in `05 § Phases`.

| Phase | Outcome | Work packages |
|---|---|---|
| P1 | Platform: repo, schema, repository, auth, error shape, setup, install | WP-1.1.1–WP-1.1.7 |
| P2 | Report management: list, create, template store, builder, structure, modify, items, soft delete, activity | WP-1.2.1–WP-1.2.11 |
| P3 | Execution: navigation, search, save and merge, evidence tree, SCADA capture, completion, progress | WP-1.3.1–WP-1.3.8 |
| P4 | SCADA inbox, capture trigger, client guards | WP-1.4.1–WP-1.4.5 |
| P5 | Report output: docx generator and download | WP-1.5.1, WP-1.5.2 |
| P6 | Concurrency and template-change hardening | WP-1.6.1–WP-1.6.3 |

## Trace summary

- Requirements: `50` · covered: `50` · uncovered: `0`
- Work packages: `36` · enablers: `4`
- Open items: see `06` — none blocks P1
- Routes: `35` · Error codes: see `04 § Errors` (18) · Activity actions: 11 pairs (9 actions)
- Authority: this pack is the record. It states every fact once, and the exact wire text (`04 § Interfaces`), the error catalogue (`04 § Errors`) and the shapes and fixtures (`04 § Data shapes`) are inside it; where a drawing disagrees with the table beside it, the table wins.

## Read this if you are

The last two columns say what a reader is on the hook for and what they must leave alone.
Without them a delegating human reads all seven documents to find out, or reads none and asks.

| Role | Read | You decide | You build or accept | You must not decide |
|---|---|---|---|---|
| Requester | this file, `01`, `02`, `06` | the boundary, and any change after the seal | the outcome | module layout (`D1`), library choices (`D2`) |
| Spec-generating agent | this file, `01`–`06` | only the delegated decisions `D1`–`D8` | one spec file per phase | anything else: a plan change, raise it |
| Developer starting P1 | this file, `03`, `04`, `05 § WBS dictionary`, `06 § Delegated` | how long each package takes, and everything inside its `Spec` section | each work package | anything in `01 § Out of scope` |
| Reviewer | this file, `06`, the gate below | whether the pack is complete | the gate result | scope |

## Decisions

What a reader owns before they hand anything on. Anything not listed here is decided, and a
default means the pack moves without them. The delegated decisions themselves are `D1`–`D8`
in `06`.

| # | Decision or acceptance | Who owns it | Default if unanswered | Where |
|---|---|---|---|---|
| 1 | the R1 boundary: what stays out of this delivery | requester | the boundary in `01 § Out of scope` stands | `01 § Out of scope` |
| 2 | `D1`–`D8`: internal structure and file layout, test strategy and coverage, HTTP framework internals, docx layout constants, log format and metric names, client component structure and CSS, CI wiring and packaging, user-facing copy | receiving developers | they choose inside the pinned contracts | `D1`–`D8` |
| 3 | which docx library on .NET and which HEIC conversion library | hub developer, client developer | .NET docx lib (team picks, `O8`) and `heic2any` unless the build finds a blocker | `O8`, `O9` |
| 4 | whether in-tool screen recording runs over HTTPS on the site intranet | platform | HTTPS with a site certificate; HTTP on the developer machine | `O11` |
| 5 | the sample structure and the seeded test items | solution team | setup seeds the fixture; the engineer may edit | `A6`, `O7` |
| 6 | one acceptance per work package | receiving developers | the `Acceptance` cell is the check | `05 § WBS dictionary` |

## Hand this to an agent

```
Read 00-index.md, then 04-design.md, then WP-1.2.5 in 05-phases-wbs.md.
Build only WP-1.2.5. Its spec is 04 §F2 and 03 §Data.
Done means: acceptance cell passes, and you show the command output.
Do not touch 01 §Out of scope. Stop and ask if a fact you need is in neither 03 nor 04.
```

## Wire contract, shapes and fixtures

The prose in this pack says what must be true; `04` says exactly what shape it takes. These
sections are normative, and the seal covers them like the rest of the pack:

| Section | What it fixes |
|---|---|
| `04 § Interfaces` | all 35 routes: purpose, request, success, errors; the Hub→tool trigger leg; idempotency and conflicts |
| `04 § Errors` | every error code, HTTP status and `details` shape (18 codes) |
| `04 § Data shapes` | the template payload schema, the seed fixtures, the evidence tree and filename rule, the inbox staging layout |
| `04 § Activity vocabulary` | the minimal activity vocabulary (11 pairs, 9 actions) |
| `03 § Auth` | the engineer role, the capture token and the route map |
| `03 § Pinned decisions` | the pinned runtime and build set |

The seed fixtures are reference data: the real pilot sample replaces the seed template
without a code change. Binary test media are receiver-owned; the pack states the caps and
`06 § Proof of handoff` verifies them.


## Specification handoff

The next consumer is a spec-generating agent; the receiving developers consume the spec.

**The gate — all must be true before a spec is generated:**

1. `python3 scripts/validate_pack.py v2.3` exits `0`: pack structure, pictures, route parity, error-code closure, fixture validation, counts, references and git hygiene in one gate.
2. Every `R#` has at least one `WP-`; every `WP-` traces to an `R#` or is marked `[ENABLER]`.
3. `pack.json` records the document hashes and they match the version folder.
4. Every route, state, error code and activity action has one definition, in one place.
5. The shape checks pass: the payload schema parses, the seed fixture validates against it, the evidence-layout examples match the naming rule, and every error code used in the docs appears in `04 § Errors`.
6. No open `O#` blocks P1. Every other open item has an owner in `06`.
7. The consistency families pass: every linked or quoted path resolves, every `R`/`WP`/`D`/`O`/`A`/`S`/`P` mention exists in its registry, prose counts match the table recounts, and no retired terms appear.

**What the spec agent may decide:** only the delegated decisions `D1`–`D8` in `06`. Anything else is a plan change: raise it, do not invent it.

**Spec shape:** `spec/` in the implementation repo, one file per phase, one section per `WP-`, each section carrying the `WP-` acceptance test verbatim, the routes and tables it touches, and the contract files it must satisfy.

## Status

This pack is at version `2.3`, retargeted from Node to .NET 10 on 2026-12-04. It keeps the v2.2 scope, routes, errors and data shapes; only the Hub runtime, toolchain and lib defaults change.

## What changed in 2.0

The 1.1 pack described a claim/lease/seal/bundle architecture. The R1 rescope replaces it:

- **Cut:** seal, edition, amendment; ACC bundle, manifest, compile; claim, lease, expiry; 34-action audit; daily summary; backup/restore; site-day planning; OCR/ingestion; instrument-list importer; estimates and capacity.
- **Changed:** the workbook engine is now a docx A4 generator; evidence moves from a content-addressed flat store to a human-readable tree; the screenshot queue is now a capture inbox with manual attach; the grid and step read models are now report list/details and execution navigation.
- **Added:** the engineer-defined template builder with immutable versions; test-item rows; multiple evidence files per slot-less scope; soft delete; unsaved-changes guard; connection-loss handling; template-change detection with sync/continue; the minimal activity log.
- The requirement set uses a new `R` numbering (49 requirements, ids `R1–R83` with gaps); the earlier numbering is retired.

## What changed in 2.1

- Test items are report rows, not template payload; a template apply deactivates items under removed forms/sub-forms and never removes rows directly (R33).
- Template apply carries `base_version` (R32).
- Structure preview is `POST /templates/preview`; `POST /reports` creates the report after Save Configuration (R29).
- In-tool SCADA screenshot and Start/Stop screen recording are R1 (R46).
- The builder configures section narrative and page orientation (R15).
- Columns carry `prefill_required` (R33).
- The activity log is API-only; vocabulary is 11 pairs / 9 actions (R73).

## What changed in 2.2

The capture-tool integration is in scope end to end: the Hub triggers the external Windows capture tool (R84, revised in 2.2), the tool posts results to the inbox, and the engineer attaches them manually as before.

- **Added:** the trigger contract in `04 § Interfaces` (the Hub calls the tool's `POST /capture/requests` endpoint); the browser route `POST /capture-requests`; the `capture_request` table (`sent` → `arrived`, `stopped_at`, no expiry); `request_id` as inbox metadata linking a triggered file to its request; R84; WP-1.4.4 and WP-1.4.5; a mock capture tool as a test fixture; setup stores the tool base URL and token (WP-1.1.6).
- **Changed:** R84 and R46 wording; A2 now assumes the tool implements both contracts; one error code added (`capture_tool_unavailable`, 502); routes 34 → 35; requirements 49 → 50; work packages 34 → 36.
- **Still out:** unattended EPO capture, streamed upload, auto-attach, retry/expiry automation, joint conformance test with the real tool (tracked with the tool team).

## What changed in 2.3

The Hub moves from Node 22 to .NET 10. Scope, routes, errors and data shapes do not change.

- **Changed:** `01 § Constraints` platform is now .NET 10 on Windows; `03 § Pinned decisions` package set is now ASP.NET Core, SQLite driver for .NET, HttpClient, Guid, C#, dotnet test runner; client rows stay; `03 § Auth` now names password hashing with `O13` instead of `argon2`; `06 D3` now names ASP.NET Core internals; `O8` is now a .NET docx lib picked by the team; new `O13` covers the .NET password hashing lib; `00` decision 3, `05` WP-1.1.1, WP-1.1.3, WP-1.1.5, WP-1.1.6 and `06` PROOF-1 now use dotnet commands and neutral hashing terms.
- **External tool note:** the capture tool is a .NET 10 Windows tool shipped as one API dll plus one app exe; owned and tracked outside this plan; Hub contracts unchanged (`01 § Constraints`, `03 § Components`).
- **Still out:** same as v2.2. No route, table or cap changes.

## Start here

WP-1.1.1 first: the repo, build and toolchain. Its acceptance is `dotnet restore && dotnet build &&
dotnet test` exiting 0 on a clean clone. Everything in P1 depends on it.

---
pack: sat-poc-v1
title: SAT PoC v1 — R1 pilot, site-local SIT Hub
status: ready
version: 2.2
date: 2026-12-03
source_artifacts:
  - architecture/README.md (decisions, structure)
  - architecture/architecture-v1-interface-spec.md (routes, payloads, states, build order)
  - architecture/build-plan.md (task-level done-when checks)
  - architecture/decisions-and-open-items.md (decisions and open items register)
  - architecture/contracts/ (template schema, evidence layout, capture inbox, capture trigger, activity actions, error catalogue, capabilities, dependencies)
  - architecture/fixtures/ (template fixture, sample report, sample evidence, change case)
---

# SAT PoC v1 — R1 pilot, site-local SIT Hub

**Summary (30 seconds):** One site-local SIT Hub with a browser app and a docx report generator. An engineer signs in, creates a SAT report, and either selects a saved template or builds the format in the app: sections, section narrative, section fields, forms, form headers, columns, remarks, site/SCADA evidence rules, signature placeholders, page orientation and test-item rows. Engineers execute the report on tablets over the site intranet: record results and remarks, capture site photos, upload site videos, start and stop SCADA screen recording in the app, trigger the external capture tool for a screenshot or a start/stop recording, and attach the tool's screenshots/recordings from the inbox. Results and evidence save independently and merge; progress is computed; the engineer marks each form complete when it is ready. Evidence lives in a human-readable tree on the Hub. The engineer downloads an A4 docx with results, remarks, evidence filenames, status and signature placeholders, and bundles the evidence files by hand.

## Trace summary

- Requirements: `50` · covered: `50` · uncovered: `0`
- Work packages: `36` · enablers: `4`
- Open items: see `06` — none blocks P1
- Routes: `35` · Error codes: see `architecture/contracts/error-catalogue.md` (18) · Activity actions: 11 pairs (9 actions)
- Authority: this plan is the single source of truth. On scope this plan applies; on routes and payloads the interface spec's wire text applies; on the shapes in `architecture/contracts/` those files apply.

## Read this if you are

| Role | Read |
|---|---|
| The spec-generating agent | this file and `01`–`06`, `architecture/architecture-v1-interface-spec.md`, `architecture/contracts/`, `architecture/fixtures/` |
| A developer starting P1 | this file, `03`, `04`, `05 § P1`, `architecture/build-plan.md` |
| A reviewer checking completeness | this file, `06`, and the gate below |

## Contract pack

The prose in this pack says what must be true. These files say exactly what shape it takes.

| File | What it fixes |
|---|---|
| `architecture/contracts/template.schema.json` | the engineer-built template: sections, narrative, page orientation, fields, forms, headers, columns, remarks, evidence rules, signature placeholder, sub-forms |
| `architecture/contracts/evidence-layout.md` | the evidence tree, filename rule, sanitisation, `_Removed/` |
| `architecture/contracts/capture-inbox.md` | the multipart contract, metadata (including `request_id`), idempotency, errors |
| `architecture/contracts/capture-trigger.md` | the Hub→tool trigger contract: request body, tool responses, recording cap, return path |
| `architecture/contracts/activity-actions.md` | the minimal activity vocabulary |
| `architecture/contracts/error-catalogue.md` | every error code, HTTP status and `details` shape |
| `architecture/contracts/capabilities.md` | the engineer role, the capture token and the route map |
| `architecture/contracts/dependencies.md` | the pinned runtime and build set |
| `architecture/fixtures/` | the template fixture, a sample report, sample evidence and the template-change case |

The contract files are normative. The fixtures are reference data: the real pilot sample replaces the template fixture without a code change.

## Specification handoff

The next consumer is a spec-generating agent; the receiving developers consume the spec.

**The gate — all must be true before a spec is generated:**

1. `scripts/validate_pack.py` exits `0`.
2. Every `R#` has at least one `WP-`; every `WP-` traces to an `R#` or is marked `[ENABLER]`.
3. Every file named in `source_artifacts` exists, and `pack.json` records the document hashes.
4. Every route, state, error code and activity action has one definition, in one place.
5. The contract pack checks pass: the JSON Schema parses, the template fixture validates, the evidence-layout examples match the naming rule, and every error code used in the docs appears in `architecture/contracts/error-catalogue.md`.
6. No open `O#` blocks P1. Every other open item has an owner in `06`.
7. `presentation/scripts/gen_sequences.py` reproduces every committed sequence source, so the generated set can be rebuilt from the tree.
8. The consistency families pass: every linked or quoted path resolves, every `R`/`WP`/`D`/`DD`/`O`/`A`/`S`/`P` mention exists in its registry, prose counts match the table recounts, and no retired terms appear.

**What the spec agent may decide:** only the delegated decisions `DD-1`–`DD-8` in `06`. Anything else is a plan change: raise it, do not invent it.

**Spec shape:** `spec/` in the implementation repo, one file per phase, one section per `WP-`, each section carrying the `WP-` acceptance test verbatim, the routes and tables it touches, and the contract files it must satisfy.

## Status

This pack is at version `2.2`, rescoped from the 1.1 bundle/seal architecture to the R1 pilot scope on 2026-12-02, tightened on 2026-12-03, and extended with the capture-tool trigger integration on 2026-12-03.

## What changed in 2.0

The 1.1 pack described a claim/lease/seal/bundle architecture. The R1 rescope replaces it:

- **Cut:** seal, edition, amendment; ACC bundle, manifest, compile; claim, lease, expiry; 34-action audit; daily summary; backup/restore; site-day planning; OCR/ingestion; instrument-list importer; estimates and capacity.
- **Changed:** the workbook engine is now a docx A4 generator; evidence moves from a content-addressed flat store to a human-readable tree; the screenshot queue is now a capture inbox with manual attach; the grid and step read models are now report list/details and execution navigation.
- **Added:** the engineer-defined template builder with immutable versions; test-item rows; multiple evidence files per slot-less scope; soft delete; unsaved-changes guard; connection-loss handling; template-change detection with sync/continue; the minimal activity log.
- The requirement set uses a new `R` numbering (49 requirements, ids `R1–R83` with gaps); the old `R1–R68` numbering is retired.

## What changed in 2.1

- Test items are report rows, not template payload; a template apply deactivates items under removed forms/sub-forms and never removes rows directly (D-27).
- Template apply carries `base_version` (D-28).
- Structure preview is `POST /templates/preview`; `POST /reports` creates the report after Save Configuration (D-29).
- In-tool SCADA screenshot and Start/Stop screen recording are R1 (D-30).
- The builder configures section narrative and page orientation (R15, D-31).
- Columns carry `prefill_required` (D-32).
- The activity log is API-only; vocabulary is 11 pairs / 9 actions (D-33).

## What changed in 2.2

The capture-tool integration is in scope end to end: the Hub triggers the external Windows capture tool (D-07 revised), the tool posts results to the inbox, and the engineer attaches them manually as before.

- **Added:** the trigger contract `architecture/contracts/capture-trigger.md` (the Hub calls `POST /capture/requests` on the tool); the browser route `POST /capture-requests`; the `capture_request` table (`sent` → `arrived`, `stopped_at`, no expiry); `request_id` as inbox metadata linking a triggered file to its request; R84; WP-1.4.4 and WP-1.4.5; a mock capture tool as a test fixture; setup stores the tool base URL and token (WP-1.1.6).
- **Changed:** D-07 and D-30 wording; A2 now assumes the tool implements both contracts; one error code added (`capture_tool_unavailable`, 502); routes 34 → 35; requirements 49 → 50; work packages 34 → 36.
- **Still out:** unattended EPO capture, streamed upload, auto-attach, retry/expiry automation, joint conformance test with the real tool (tracked with the tool team).

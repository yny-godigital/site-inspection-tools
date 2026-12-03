---
pack: sat-poc-v1
title: SAT PoC v1 — R1 pilot, site-local SIT Hub
status: ready
version: 2.1
date: 2026-12-03
source_artifacts:
  - architecture/README.md (decisions, structure)
  - architecture/architecture-v1-interface-spec.md (routes, payloads, states, build order)
  - architecture/build-plan.md (task-level done-when checks)
  - architecture/decisions-and-open-items.md (decisions and open items register)
  - architecture/contracts/ (template schema, evidence layout, capture inbox, activity actions, error catalogue, capabilities, dependencies)
  - architecture/fixtures/ (template fixture, sample report, sample evidence, change case)
---

# SAT PoC v1 — R1 pilot, site-local SIT Hub

**Summary (30 seconds):** One site-local SIT Hub with a browser app and a docx report generator. An engineer signs in, creates a SAT report, and either selects a saved template or builds the format in the app: sections, section narrative, section fields, forms, form headers, columns, remarks, site/SCADA evidence rules, signature placeholders, page orientation and test-item rows. Engineers execute the report on tablets over the site intranet: record results and remarks, capture site photos, upload site videos, start and stop SCADA screen recording in the app, pull SCADA screenshots/recordings from the external capture tool's inbox, and attach evidence. Results and evidence save independently and merge; progress is computed; the engineer marks each form complete when it is ready. Evidence lives in a human-readable tree on the Hub. The engineer downloads an A4 docx with results, remarks, evidence filenames, status and signature placeholders, and bundles the evidence files by hand.

## Trace summary

- Requirements: `49` · covered: `49` · uncovered: `0`
- Work packages: `34` · enablers: `4`
- Open items: see `06` — none blocks P1
- Routes: `34` · Error codes: see `contracts/error-catalogue.md` (17) · Activity actions: 11 pairs (9 actions)
- Authority: this plan is the single source of truth. On scope this plan applies; on routes and payloads the interface spec's wire text applies; on the shapes in `architecture/contracts/` those files apply.

## Read this if you are

| Role | Read |
|---|---|
| The spec-generating agent | this file, `02`, `03`, `04`, `05`, `06`, `architecture/architecture-v1-interface-spec.md`, `architecture/contracts/`, `architecture/fixtures/` |
| A developer starting P1 | this file, `03`, `04`, `05 § P1`, `architecture/build-plan.md` |
| A reviewer checking completeness | this file, `06`, `07`, and the gate below |

## Contract pack

The prose in this pack says what must be true. These files say exactly what shape it takes.

| File | What it fixes |
|---|---|
| `architecture/contracts/template.schema.json` | the engineer-built template: sections, narrative, page orientation, fields, forms, headers, columns, remarks, evidence rules, signature placeholder, sub-forms |
| `architecture/contracts/evidence-layout.md` | the evidence tree, filename rule, sanitisation, `_Removed/` |
| `architecture/contracts/capture-inbox.md` | the multipart contract, metadata, idempotency, errors |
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
5. The contract pack checks pass: the JSON Schema parses, the template fixture validates, the evidence-layout examples match the naming rule, and every error code used in the docs appears in `error-catalogue.md`.
6. No open `O#` blocks P1. Every other open item has an owner in `06`.

**What the spec agent may decide:** only the delegated decisions `D1`–`Dn` in `06`. Anything else is a plan change: raise it, do not invent it.

**Spec shape:** `spec/` in the implementation repo, one file per phase, one section per `WP-`, each section carrying the `WP-` acceptance test verbatim, the routes and tables it touches, and the contract files it must satisfy.

## Status

This pack is at version `2.1`, rescoped from the 1.1 bundle/seal architecture to the R1 pilot scope on 2026-12-02 and tightened on 2026-12-03. Rescope handoff: `../../../.ai/plans/2026-12-02-sat-poc-v1-r1-rescope-handoff.md`.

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

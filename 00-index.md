---
pack: sat-poc-v1
title: SAT PoC v1 — site capture to uploadable bundle
status: ready
version: 1.1
date: 2026-11-26
source_artifacts:
  - architecture/README.md (decisions D1-D20, estimate, deferred list)
  - architecture/architecture-v1-interface-spec.md (routes, payloads, schema, build order)
  - architecture/build-plan.md (task-level done-when checks)
  - architecture/decisions-and-open-items.md (twelve items deferred to v2)
  - architecture/contracts/ (form-schema, manifest, bundle layout, content-sha, error catalogue, audit vocabulary, capabilities, dependencies)
  - architecture/fixtures/ (two reference master records, a 30-row instrument list, two bad fixtures)
  - Prior inputs (scope interview, developer estimate V2) retired; content folded into 01, 02 and 05
  - Standard SAT format (A11) and spreadsheet-first instrument list (A12), agreed 2026-11-26
---

# SAT PoC v1 — site capture to uploadable bundle

**Summary (30 seconds):** One site, one SAT, the Cx2 and Cx3 forms. An engineer on a tablet signs in to a Hub on the site LAN, claims a step, takes a site photo, asks the control room for a SCADA screenshot, types the readings, and submits. When every step of a form is submitted a person seals that form; a compile then packages the sealed forms, the workbooks and the evidence into one bundle a person uploads to ACC by hand. It proves the workflow with no internet and no AI in the loop.

## Trace summary

- Requirements: `68` · covered: `68` · uncovered: `0`
- Work packages: `51` · enablers: `3` · estimates: `65.5–105` dev-days (about `85`), of which `17–25` is conditional P6 work; the core commitment is `48.5–80` (about `64`), plus `8.5–10` engineer-days and `7–12` platform-days
- Capacity: 2.0 developer FTE gives about 40 dev-days in the 25 working days available. Even the core low band needs 6.1 weeks, so the date is not reachable at 2.0 FTE. See `05 § Capacity check` and `O15`
- Assumptions: `11` · Open questions: `13` · Delegated decisions: `8`
- Routes: `26` · Error codes: `47` · Audit actions: `34`
- Authority: this plan is the single source of truth. On scope, schedule and estimates this plan applies; on routes and payloads the interface spec's wire text applies; on the shapes in `architecture/contracts/` those files apply.

## Read this if you are

| Role | Read |
|---|---|
| The spec-generating agent | this file, `02`, `03`, `04`, `05`, `architecture/architecture-v1-interface-spec.md`, `architecture/contracts/`, `architecture/fixtures/` |
| A developer starting P1 | this file, `03`, `04`, `05 § P1`, `architecture/build-plan.md § A-B` |
| The client or the signer | `01`, `00 § What this pack does not claim` |
| A reviewer checking completeness | this file, `06`, and the gate below |

## Contract pack

The prose in this pack says what must be true. These files say exactly what shape it takes, so a spec agent does not have to invent one.

| File | What it fixes |
|---|---|
| `architecture/contracts/form-schema.schema.json` | the master-record shape: sections, columns, types, slots, layout |
| `architecture/contracts/manifest.schema.json` | the manifest inside every bundle |
| `architecture/contracts/bundle.layout.json` | the bundle tree, file naming and archive form |
| `architecture/contracts/content-sha.md` | the canonical `content_sha` form and three acceptance vectors |
| `architecture/contracts/error-catalogue.md` | every error code, HTTP status and `details` shape |
| `architecture/contracts/audit-actions.md` | the audit entity/action vocabulary |
| `architecture/contracts/capabilities.md` | the principals, capability names and route map |
| `architecture/contracts/dependencies.md` | the pinned runtime and build set, including native modules |
| `architecture/fixtures/` | two reference master records, a 30-row instrument list and two bad fixtures |

The contract files are normative. The fixtures are reference data: the real master record (WP-1.5.4) and the client's real instrument list replace them without a code change.

## Specification handoff

The next consumer is a spec-generating agent; the receiving developers consume the spec. The plan is the contract; the spec is derived from it.

**The gate — all six must be true before a spec is generated:**

1. `validate_pack.py` exits `0`.
2. Every `R#` has at least one `WP-`; every `WP-` traces to an `R#` or is marked `[ENABLER]`.
3. Every file named in `source_artifacts` exists, and `pack.json` records the seven numbered documents' hashes.
4. Every route, state, error code and audit action has one definition, in one place.
5. The contract pack checks pass: the JSON Schema files parse, both fixture master records validate, the three `content_sha` vectors match, and every error code used in the docs appears in `error-catalogue.md`.
6. No open `O#` blocks P1. Every other open item has an owner and a date in `06`.

**What the spec agent may decide:** only `D1`–`D8` in `06`. Anything else is a plan change: raise it, do not invent it. A spec that resolves a contract question by choosing an answer is wrong even when the answer is sensible.

**Spec shape:** `spec/` in the implementation repo, one file per phase (`spec/P1.md` … `spec/P6.md`), one section per `WP-`, each section carrying the `WP-` acceptance test verbatim, the routes and tables it touches, and the contract files it must satisfy. No new contract decisions. The spec is regenerated from the plan, not hand-edited.

**Dry run:** after the first spec is generated, inspect it for invented decisions and for a requirement it cannot trace. The dry run is a sanity check, not the gate.

## Status

This pack is gate-clean at version `1.1` and spec-ready. It is **not sealed**. `O1` and `O2` are still unnamed, and the pack's own rule says a seal over unnamed change authority turns the seal into a suggestion. Sealing is required for handoff, not for spec generation; `06 § Change control` carries the rule.

## What changed in 1.1

The 1.0 pack described the contract but left several mechanisms unstated. 1.1 closes them in place, without adding scope:

- `content_sha` has a canonical form and three test vectors (`contracts/content-sha.md`).
- The seal writes an `edition_step` snapshot, so a sealed edition can be re-rendered and "the image at that edition" is unambiguous.
- Amendments gain a drop route and read routes; reopening and re-submit semantics are stated.
- Screenshot evidence is bound to a slot, and the tool payload encoding is fixed.
- `satId` and the form list are discoverable from `/me` and `GET /sat/{satId}/forms`.
- The error catalogue, audit vocabulary, capabilities and dependency set are enumerated.
- Ids are one format; repeat seal is one status; compile restart and bundle selection are stated.
- The master record, manifest, bundle layout and fixtures exist as files.
- `O13`'s conflict rule is decided; the real instrument list remains a swap-in.

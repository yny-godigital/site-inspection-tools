# SAT PoC v1: architecture package

> Reference annex to the plan pack. The plan (`../00-index.md`) is the single source of truth: on scope the plan applies; on routes and payloads the interface spec in this folder applies.

One folder: five diagrams (context, deployment, components, logical, item/form states) plus the interface spec, the build plan, the decisions register, the contract pack and the fixtures.

Built 24 November 2026 from the architecture alignment interview; revised 25–26 November 2026 (web-first, HTTP screenshot flow, contract pack); rescoped 2 December 2026 to the R1 pilot scope; tightened 3 December 2026 (2.1: report rows, base version, template-scoped preview, in-tool recording, narrative, prefill flag, API-only log); extended 3 December 2026 (2.2: capture-trigger integration) — the claim/lease/seal/bundle architecture is retired and the engineer-defined template builder, the capture inbox with trigger client, and the docx generator replace it.

Scope is the R1 pilot: one site intranet, one project row, many SAT reports, always connected, no AI in the loop.

Audience: the two developers splitting the build, and anyone reviewing the technical plan. This pack contains no dates, budgets or capacity figures.

## The honest claim

> R1 proves the execution loop: define the format, execute on tablets, capture governed evidence, complete forms, and generate the A4 docx. It does not prove seal/edition, the ACC bundle, offline work, or AI extraction. Those are R2 and R3, and the design seams for seal/edition and multi-project are kept.

## Read in this order

**Structure**

1. [Who touches it](context.html): actors, external systems, and the boundary.
2. [Deployment on site](deployment.html): the Hub machine, the evidence tree, the capture tool's trigger call and inbox POST.
3. [Components and the one seam](components.html): browser client, Hub API, stores, docx generator, inbox.
4. [Logical architecture](logical.html): Hub internals, the only place with SQL, the one evidence writer.
5. [Item and form states](step-states.html): Not started → In progress → Ready → Complete, form Open/Ready to complete/Complete, reopen on edit.

**Sequences**

6. [Presentation set](../presentation/index.html): S01 to S14, with payloads and branch cards, derived from `04-design.md`. Where they disagree, that document wins.

**Text**

7. [Plan pack](../00-index.md): scope, requirements, phases. Single source of truth.
8. [Interface spec](architecture-v1-interface-spec.md): routes, payloads, states, caps, conflicts, build order.
9. [Build plan](build-plan.md): tasks, dependencies, and the test that says each is done.

## Decisions

| # | Decision | Why |
|---|---|---|
| D-01 | Standalone product, outside Project SCALE. No SSM identifiers. | SCALE has design documents but no running platform. |
| D-02 | R1 outputs a docx SAT report. The ACC bundle is R2. | The WBS summary row listing generation under Release 2 is wrong; the bundle needs seal/edition which is R2. |
| D-03 | Hub-only, always connected on the site intranet. The Hub keeps the database and evidence files. No tablet local store, no sync, no cloud. | The WBS says "Always Connected"; offline clauses are R2 or later. |
| D-04 | No seal, edition or amendment in R1. The design seam stays: R2 adds tables and routes without a rewrite. | No capacity for it in the pilot; the state machine already stops at Complete. |
| D-05 | The engineer defines the report format in the builder. The builder is R1, not R2. | WBS `R1.5–R1.21` is a build-time flow; "standard format" is not a fixed master record. |
| D-06 | The JSON template is the builder's stored output. It is never hand-authored. | Every `Save Configuration` creates a new immutable version. |
| D-07 | SCADA evidence is manual or engineer-triggered in R1. The Hub triggers the external Windows capture tool over REST and the tool posts results to a Hub inbox; the engineer attaches in the app. The tool is tracked elsewhere. (Revised in 2.2 to add the trigger direction.) | The R1 architecture keeps unattended capture out; the inbox keeps the tool decoupled from the report structure, and the trigger contract keeps the tool's side to one endpoint. |
| D-08 | No claim or lease. Engineers share contribution. Results and evidence save independently and merge; a revision check stops lost updates. | The WBS has no claim feature; two engineers may hold the same item. |
| D-09 | One project row, multiple SAT reports. The schema is ready for more projects; R1 seeds one. | Multi-project hosting is R2; the schema costs nothing now. |
| D-10 | Evidence is soft-removed. Bytes are kept in `_Removed/`. | Nothing is physically deleted in the pilot. |
| D-11 | Minimal activity log. Per-record attribution plus one activity row per state change. No 34-action audit vocabulary, no audit UI. | The audit trail existed to serve seal/edition; the minimal log covers traceability. |
| D-12 | No images or video embedded in the report. The evidence tree is the archive; the docx lists filenames. | Embedding re-introduces size and layout problems the rescope removed; the engineer bundles files by hand anyway. |
| D-13 | Evidence hierarchy and naming per `architecture/contracts/evidence-layout.md`. `Site/` and `SCADA/` keep the types apart. | A human-readable tree is the archive the engineer walks. |
| D-14 | The report lists evidence filenames per item. The `S…-F…-item` prefix makes them globally unique; no evidence index is needed. | The filename is the join between the docx and the tree. |
| D-15 | Form completion is explicit and gated by `Ready to complete`. Item `Ready` is computed. An edit after `Complete` reopens the form automatically. | The gate is honest: a form cannot be completed with a failing item, and a late edit cannot hide behind Complete. |
| D-16 | Signature is a layout placeholder only. No capture, no record, no e-signature. | The WBS mentions signature areas without a requirement; R2 owns the real answer. |
| D-17 | One engineer role, local accounts, bearer token for the capture tool. No admin UI. | One role does not justify RBAC. |
| D-18 | Capture inbox: multipart, metadata, bearer token, `Idempotency-Key`, `201` with an inbox id. | Idempotent, inspectable, and decoupled from the report structure. |
| D-19 | Limits: image 20 MB JPEG/PNG/HEIC; video 500 MB / 10 min MP4/MOV; inbox same; p95 300 ms for 2,000 active items; 10 concurrent engineers; no pixel cap. | Non-functional targets the WBS lacked. |
| D-20 | The report follows the latest template version. Pinning is R2. | On-demand generation from the latest version needs no edition bookkeeping in R1. |
| D-21 | A template change soft-deactivates removed columns and schema elements, keeps their data, deactivates items under removed forms/sub-forms, and moves their evidence to `_Removed/`. | R1.34 requires logical deletion; data loss on a template edit is unacceptable. |
| D-22 | Progress counts `Ready` or `Complete` items. Report status is `Not started` / `In progress` / `Ready to complete` / `Complete`. | The agreed progress calculation. |
| D-23 | The pilot has a demo target; it is not a full delivery. Delivery dates, team size and capacity stay out of the plan documents. | Recorded for context; dates stay out of the plan documents. |
| D-24 | The plan is technical only. Dates, budget, capacity, site logistics and sign-off are removed. | Separates engineering truth from commercial planning. |
| D-25 | No effort bands, estimate summaries or capacity tables. Estimation is developer work. | Estimates were repeatedly wrong in v1.1; the WBS has none either. |
| D-26 | Minimal install/run package. Backup and restore cut. | The pilot has no retention or recovery commitment; the evidence tree is itself the artefact. |
| D-27 | Test items are report rows; the template payload holds the format only. A template apply deactivates items under removed forms/sub-forms and never creates or removes rows directly. | Template reuse requires per-report item data; the report fixture and `R1.21` already put items on the report. |
| D-28 | Template apply carries `base_version`; a stale base returns `409 config_changed`. | The client already reads the report's `template_version`; optimistic concurrency matches `expected_revision`. |
| D-29 | Structure preview is `POST /templates/preview`; `POST /reports` creates the report after Save Configuration. | A report-scoped preview cannot run before the report exists, and a draft report has no delete path. |
| D-30 | In-tool SCADA screenshot and Start/Stop screen recording are R1 (browser capture API). The external tool adds engineer-triggered capture on top (revised in 2.2). | The BA confirmed the recording controls stay in R1; the browser capture path needs a secure context (O-11). |
| D-31 | Section narrative and page orientation are builder configuration, stored in the payload. | `R71` and the docx fixture already require them; the schema has the fields. |
| D-32 | Columns carry `prefill_required`; the item-rows editor flags missing source values. | `R33` and WBS `R1.21` item 6 require the flag; `required` is a separate Ready rule. |
| D-33 | The activity log is API-only, with no audit UI; vocabulary is 11 pairs / 9 actions. | `R73` and the contract both say no audit UI; the contract's delete and discard pairs are the closed set. |

## Contract pack

- [`contracts/template.schema.json`](contracts/template.schema.json) — the engineer-built template payload.
- [`contracts/evidence-layout.md`](contracts/evidence-layout.md) — tree, naming, sanitisation, `_Removed/`.
- [`contracts/capture-inbox.md`](contracts/capture-inbox.md) — the external tool's POST contract.
- [`contracts/capture-trigger.md`](contracts/capture-trigger.md) — the Hub→tool trigger contract (the tool's `POST /capture/requests`).
- [`contracts/activity-actions.md`](contracts/activity-actions.md) — 11 entity/action pairs.
- [`contracts/error-catalogue.md`](contracts/error-catalogue.md) — 18 codes with status and `details`.
- [`contracts/capabilities.md`](contracts/capabilities.md) — engineer role, capture token, route map.
- [`contracts/dependencies.md`](contracts/dependencies.md) — the pinned runtime, client and build set.
- [`fixtures/`](fixtures/) — the template fixture, sample report, sample evidence, change case.

## What the package deliberately leaves out

- No seal, edition, amendment, `content_sha`, manifest, compile, bundle, ACC upload (R2).
- No cloud, sync, offline session, conflict-merge engine, tablet local database (R2 or later).
- No claim, lease, renew, release, holder, expiry (not in the WBS).
- No unattended EPO capture, poll, request expiry or retry automation; no streamed upload, no auto-attach; no joint conformance test window (the tool is tracked elsewhere; R84 triggers are engineer-initiated).
- No OCR, AI extraction, AI-assisted setup, model calls (R3 / R2).
- No image or video embedding in the report.
- No backup and restore.
- No admin, RBAC, project membership, WhatsApp, share links.
- No dates, budget, capacity, FTE, estimates, authority, sign-off, site day, hardware procurement.
- No "standard SAT format" master record; the engineer defines the format.
- No one-image-per-slot limit; multiple evidence files are allowed.
- No content-addressed flat store; the tree is human-readable.

## Design seams kept for R2

1. **Seal/edition:** the form state machine stops at `Complete`; R2 adds `sealed` states, `edition` and `amendment` tables, and routes — no rewrite of the execution model.
2. **Multi-project:** the `project` table exists; R2 adds rows and a project filter, not a schema.
3. **Cloud/sync:** the API stays the only write path; ids and revisions already travel on writes.
4. **Bundle:** the evidence tree is the future bundle's content; the manifest names it later.

## Verification

Verification, per diagram and per presentation sequence:

1. **Schema and strict checks** — the archify tool validates each committed source in `sources/` against its schema and runs strict checks at finalize time.
2. **Real-browser viewport checks** — the rendered HTML is screenshotted in a real browser at 1440×900 and 2048×1320, light and dark themes.
3. **Pack gate** — `scripts/validate_pack.py` checks the pack gate in `00` and exits `0`.

Re-run all three after regenerating any diagram. The presentation sequences additionally run `python3 scripts/gen_sequences.py` from `presentation/` before finalize so `sources/` matches the committed HTML.

## Working files

`sources/` holds the diagram sources, committed like `../presentation/sources/`. Receipts stay ignored: `.working/` plus `*.finalize.json`, `*.browser-check.json` and `*.delivery.json` regenerate with one run. Nothing there is a deliverable. Regenerate a diagram with the archify diagram tool, the skill vendored at `.agents/skills/archify/` (run from the repo root; requires Node):

```bash
node .agents/skills/archify/bin/archify.mjs finalize architecture \
  architecture/sources/components.architecture.json architecture/components.html --quality showcase
```

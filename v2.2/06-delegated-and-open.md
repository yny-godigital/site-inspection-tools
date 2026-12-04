# Delegated decisions and open questions

Technical only. Commercial authority, change control and handoff acceptance are out of this plan (D-24).

## Delegated

Decisions this pack deliberately does not make. Each one changes from project to project, costs little to reverse, and does not cross a contract boundary.

| ID | Decision | Decides | Why delegated | By phase | Impact if wrong |
|---|---|---|---|---|---|
| DD-1 | Module and file layout inside the top-level folders | receiving architect | internal, invisible from outside | P1 | a move later is mechanical |
| DD-2 | Test strategy, fixture shape and coverage bar | receiving developers | their quality bar and their runner | P1 | a thin suite shows up as defects in P5, not as a wrong design |
| DD-3 | HTTP framework internals within Fastify: plugins, schema validation, serialisers | either developer | the wire contract is pinned in `03` and the interface spec | P1 | none outside their code |
| DD-4 | Docx layout constants: margins, table widths, font sizes, header treatment | either developer | a layout value, cheap to change | P5 | one config edit, then re-render |
| DD-5 | Log format, metric names and internal error text | hub developer | observability conventions | P1 | log parsing breaks; no contract moves |
| DD-6 | Client component structure, CSS and screen layout | client developer | their product surface; `04` fixes controls and states, not pixels | P2–P4 | rework inside the client only |
| DD-7 | CI wiring, release packaging steps, install-folder production | platform | their pipeline | P1 | a slower build, no change to what ships |
| DD-8 | User-facing copy in the app and the docx, excluding required content (statuses, filenames, signature labels) | client developer | product-owner wording | P2 | text edits only |

**The spec agent may decide only `DD-1`–`DD-8`.** Every other contract question is a plan change: raise it and stop.

Not delegated, because reversing costs more or crosses a boundary: the API contract, the data model and retention position, the auth model, the inbox and capture-trigger contracts, the evidence tree and naming, the template versioning rule, the state machine, the caps, the stack, the licence choices. Those are pinned in `03`.

## Open questions

| ID | Question | Default applied in this plan | Owner | Blocks |
|---|---|---|---|---|
| O-01 | Exact template JSON Schema field names beyond what `architecture/contracts/template.schema.json` fixes | derived from the WBS builder clauses; stable ids | spec agent | nothing; P2 may refine names without a contract change if the schema file is the only change |
| O-02 | Values as JSON or normalised rows | JSON keyed by `column_id` (A4) | hub developer | nothing; internal only |
| O-03 | Form-level evidence folder naming | `_FormEvidence/` for both types | hub developer | nothing |
| O-04 | Report filename pattern | `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx` | hub developer | nothing |
| O-05 | Report delete/archive in R1 | no; R2 | BA / product owner | nothing |
| O-06 | Structure preview before generation | in scope (R14, WP-1.2.7) | client developer | nothing |
| O-07 | How the pilot sample is seeded | setup loads a template and one sample report with items; the engineer can edit | hub developer | nothing |
| O-08 | Which docx library | `docx` (npm) unless the build finds a blocker; see `architecture/contracts/dependencies.md` | hub developer | WP-1.5.1 start |
| O-09 | HEIC conversion library on the client | `heic2any` or equivalent; one dependency pin | client developer | WP-1.3.4 |
| O-10 | Inbox `_Discarded/` folder location | `<EvidenceRoot>/_Inbox/_Discarded/`, under the inbox staging folder | hub developer | nothing |
| O-11 | Transport for in-tool screen recording | HTTPS with a site certificate on the site intranet; HTTP on the developer machine. The browser capture API needs a secure context | platform | WP-1.3.8 start; confirm before P3 ends |

None of these blocks P1. O-08, O-09 and O-11 are one-way doors only if the chosen path cannot handle the pilot's real files or devices; test with one real HEIC photo, one real SCADA screen recording and one real screenshot before P3 ends.

## Spec handoff and gate

The gate lives in `00 § Specification handoff` and is checked by `scripts/validate_pack.py`. The spec agent consumes `00`–`06`, the interface spec, the contract pack and the fixtures, and produces one spec file per phase (`P1`–`P6`) into the implementation repo's `spec/` directory, per the shape in `00`. The spec may resolve only `DD-1`–`DD-8`; anything else is a plan change.

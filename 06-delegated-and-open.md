# Delegated decisions and open questions

Technical only. Authority, change control and handoff acceptance are out of this plan (D-24).

## Delegated

Decisions this pack deliberately does not make. Each one changes from project to project, costs little to reverse, and does not cross a contract boundary.

| ID | Decision | Decides | Why delegated | By phase | Impact if wrong |
|---|---|---|---|---|---|
| D1 | Module and file layout inside the top-level folders | receiving architect | internal, invisible from outside | P1 | a move later is mechanical |
| D2 | Test strategy, fixture shape and coverage bar | receiving developers | their quality bar and their runner | P1 | a thin suite shows up as defects in P5, not as a wrong design |
| D3 | HTTP framework internals within Fastify: plugins, schema validation, serialisers | either developer | the wire contract is pinned in `03` and the interface spec | P1 | none outside their code |
| D4 | Docx layout constants: margins, table widths, font sizes, header treatment | either developer | a layout value, cheap to change | P5 | one config edit, then re-render |
| D5 | Log format, metric names and internal error text | hub developer | observability conventions | P1 | log parsing breaks; no contract moves |
| D6 | Client component structure, CSS and screen layout | client developer | their product surface; `04` fixes controls and states, not pixels | P2–P4 | rework inside the client only |
| D7 | CI wiring, release packaging steps, install-folder production | platform | their pipeline | P1 | a slower build, no change to what ships |
| D8 | User-facing copy in the app and the docx, excluding required content (statuses, filenames, signature labels) | client developer | product-owner wording | P2 | text edits only |

**The spec agent may decide only `D1`–`D8`.** Every other contract question is a plan change: raise it and stop.

Not delegated, because reversing costs more or crosses a boundary: the API contract, the data model and retention position, the auth model, the inbox contract, the evidence tree and naming, the template versioning rule, the state machine, the caps, the stack, the licence choices. Those are pinned in `03`.

## Open questions

| ID | Question | Default applied in this plan | Blocks |
|---|---|---|---|
| O1 | Exact template JSON Schema field names beyond what `contracts/template.schema.json` fixes | derived from the WBS builder clauses; stable ids | nothing; P2 may refine names without a contract change if the schema file is the only change |
| O2 | Values as JSON or normalised rows | JSON keyed by `column_id` (assumption 5) | nothing; internal only |
| O3 | Form-level evidence folder naming | `_FormEvidence/` for both types | nothing |
| O4 | Report filename pattern | `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx` | nothing |
| O5 | Report delete/archive in R1 | no; R2 | nothing |
| O6 | Structure preview before generation | in scope (R14, WP-1.2.7) | nothing |
| O7 | How the pilot sample is seeded | setup loads a fixture; the engineer can edit | nothing |
| O8 | Which docx library | `docx` (npm) unless the build finds a blocker; see `contracts/dependencies.md` | WP-1.5.1 start |
| O9 | HEIC conversion library on the client | `heic2any` or equivalent; one dependency pin | WP-1.3.4 |
| O10 | Inbox `_Discarded/` folder location | sibling of the report's evidence root | nothing |

None of these blocks P1. O8 and O9 are one-way doors only if the chosen library cannot decode the pilot's real files; test with one real HEIC photo and one real SCADA screenshot before P3 ends.

## Spec handoff and gate

The gate lives in `00 § Specification handoff` and is checked by `scripts/validate_pack.py`. The spec agent consumes `00`–`05`, the interface spec, the contract pack and the fixtures, and produces `spec/P1.md` … `spec/P6.md` per the shape in `00`. The spec may resolve only `D1`–`D8`; anything else is a plan change.

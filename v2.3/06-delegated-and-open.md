# Delegated decisions and open questions

Technical only. Commercial authority, change control and handoff acceptance are out of this plan (scope).

## Delegated

Decisions this pack deliberately does not make. Each one changes from project to project, costs little to reverse, and does not cross a contract boundary.

| ID | Decision | Decides | Why delegated | By phase | Impact if wrong |
|---|---|---|---|---|---|
| D1 | Module and file layout inside the top-level folders | receiving architect | internal, invisible from outside | P1 | a move later is mechanical |
| D2 | Test strategy, fixture shape and coverage bar | receiving developers | their quality bar and their runner | P1 | a thin suite shows up as defects in P5, not as a wrong design |
| D3 | HTTP framework internals within ASP.NET Core: middleware, validation, serialisers | either developer | the wire contract is pinned in `03 § Auth` and `04 § Interfaces` | P1 | none outside their code |
| D4 | Docx layout constants: margins, table widths, font sizes, header treatment | either developer | a layout value, cheap to change | P5 | one config edit, then re-render |
| D5 | Log format, metric names and internal error text | hub developer | observability conventions | P1 | log parsing breaks; no contract moves |
| D6 | Client component structure, CSS and screen layout | client developer | their product surface; `04` fixes controls and states, not pixels | P2–P4 | rework inside the client only |
| D7 | CI wiring, release packaging steps, install-folder production | platform | their pipeline | P1 | a slower build, no change to what ships |
| D8 | User-facing copy in the app and the docx, excluding required content (statuses, filenames, signature labels) | client developer | product-owner wording | P2 | text edits only |

**The spec agent may decide only `D1`–`D8`.** Every other contract question is a plan change: raise it and stop.

Not delegated, because reversing costs more or crosses a boundary: the API contract, the data model and retention position, the auth model, the inbox and capture-trigger contracts, the evidence tree and naming, the template versioning rule, the state machine, the caps, the stack, the licence choices. Those are pinned in `03`.

## Open questions

| ID | Question | Default applied in this plan | Owner | Needed by | Blocks |
|---|---|---|---|---|---|
| O1 | Exact template JSON Schema field names beyond what the payload schema in `04 § Data shapes` fixes | derived from the WBS builder clauses; stable ids | spec agent | needed before P2 ends | nothing; the schema section is the contract |
| O2 | Values as JSON or normalised rows | JSON keyed by `column_id` (A4) | hub developer | needed before P3 ends | nothing; internal only |
| O3 | Form-level evidence folder naming | `_FormEvidence/` for both types | hub developer | needed before P3 ends | nothing |
| O4 | Report filename pattern | `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx` | hub developer | needed before P5 ends | nothing |
| O5 | Report delete/archive in R1 | no; R2 | BA / product owner | needed before P1 ends | WP-1.1.3 scope only; no route or table depends on the answer |
| O6 | Structure preview before generation | in scope (R14, WP-1.2.7) | client developer | needed before P2 ends | nothing |
| O7 | How the pilot sample is seeded | setup loads a template and one sample report with items; the engineer can edit | hub developer | needed before P1 ends | WP-1.1.6 |
| O8 | Which docx library on .NET | receiving team picks a .NET docx lib that renders the A4 report with no Office install; see `03 § Pinned decisions` | hub developer | needed before P5 ends | WP-1.5.1 start |
| O9 | HEIC conversion library on the client | `heic2any` or equivalent; one dependency pin | client developer | needed before P3 ends | WP-1.3.4 |
| O10 | Inbox `_Discarded/` folder location | `<EvidenceRoot>/_Inbox/_Discarded/`, under the inbox staging folder | hub developer | needed before P4 ends | nothing |
| O11 | Transport for in-tool screen recording | HTTPS with a site certificate on the site intranet; HTTP on the developer machine. The browser capture API needs a secure context | platform | needed before P3 ends | WP-1.3.8 start; confirm before P3 ends |
| O12 | Who accepts delivery and who approves a scope change after the seal | one named person for each; until then the pack is a draft for handoff purposes | requester | needed before handoff | nothing in P1–P6; it blocks the handoff acceptance |
| O13 | Which password hashing lib on .NET | receiving team picks; stored hashed, never logged | hub developer | needed before P1 ends | WP-1.1.5 start |

`O5` and `O7` are answered by the defaults in this table, which is why P1 can start; if either
default is wrong, the package named in `Blocks` is where it bites. No open item blocks a P1
exit that has no default. O8, O9, O11 and O13 are one-way doors only if the chosen path cannot handle the pilot's real files or devices; test with one real HEIC photo, one real SCADA screen recording and one real screenshot before P3 ends.

## Proof of handoff

The receiver runs these before they accept. Each one shows the system behaving, not documents existing.

| ID | Exercise | Passes when | Owner |
|---|---|---|---|
| PROOF-1 | `dotnet restore && dotnet build && dotnet test` on a clean clone | exit 0, no skipped suites | platform |
| PROOF-2 | Install the package on a clean Windows machine; sign in; open the report list | the seeded sample report appears with its items and status | platform |
| PROOF-3 | Execute one SAT report end to end: create from the seed template (`04 § Data shapes`), build the schema, save results and evidence on two items, complete a form, generate the docx, bundle the evidence tree | the docx renders the saved results and the evidence filenames, and the bundle opens every file it names | client developer |
| PROOF-4 | Restart the Hub mid-session; sign in again | every prior session is refused with 401 and the seeded data is unchanged | hub developer |
| PROOF-5 | Two engineers load one item; A saves; B saves at the old revision; B reloads, re-applies, saves | B gets 409 `revision_conflict` naming the current revision, and no data is lost | hub developer |

Test media are receiver-owned: any JPEG/PNG under the caps and any short MP4 stand in for pilot
samples. The layout checks they must pass: a site photo attached to an item lands at
`<ProjectCode>/<SATReportCode>/<SectionNo>_<Name>/<FormNo>_<Name>/<ItemNo>_<Tag>/Site/` with a
filename matching the rule in `04 § Data shapes`; a triggered SCADA screenshot attaches from the
inbox to the same item; removing a sub-form moves its items' folder to
`<Form>/_Removed/<ItemNo>_<Tag>/`, and the sample report fixture in `04 § Data shapes` shows the
`_Removed/` placement for a removed item's folder.

## Spec handoff and gate

The gate lives in `00 § Specification handoff` and is checked by `scripts/validate_pack.py`. The spec agent consumes `00`–`06`; the wire contract is `04 § Interfaces`, the payload schema and the seed fixtures are `04 § Data shapes`, and it produces one spec file per phase (`P1`–`P6`) into the implementation repo's `spec/` directory, per the shape in `00`. The spec may resolve only `D1`–`D8`; anything else is a plan change.

## Change control

This version folder is read-only once sealed. A change is a new version folder: the numbered
documents are copied forward, edited there, validated, approved, and sealed at the initiative
root beside the folder. The reason, the affected `R#` and `WP-`, and what each change does to
the design go in the changelog at the initiative root, beside the mechanical diff of the two
version folders. There is no estimate delta, because the pack never held a
number to revise.

## Handoff acceptance

The receiving team confirms, in writing:

- every `R#` is understood and traceable to at least one `WP-`;
- every `O#` blocking a phase they are starting has an answer or an accepted risk;
- the sizing is theirs, and the pack carries none — a disagreement about scope is recorded
  here, not silently absorbed.

# Decisions and open items register

## Decisions (this package)

The decision table lives in `README.md § Decisions` (D1–D26, rescoped 2026-12-02). This file is the register: what each decision replaced, and what stays open.

| Decision | Replaces (from v1.1) | Status |
|---|---|---|
| D2 docx output, ACC bundle R2 | workbook/compile/bundle/manifest architecture | decided |
| D3 Hub-only always connected | offline sessions, sync, tablet spool | decided |
| D4 seal/edition deferred | seal, amendment, edition_step, content_sha | decided; seam kept |
| D5 engineer-defined builder | "standard SAT format" master record + CLI import | decided |
| D7 manual SCADA + capture inbox | screenshot request queue, poll, expiry, stub tool | decided; tool tracked elsewhere |
| D8 shared contribution + revision check | claim, lease, renew, release, 12-hour expiry | decided |
| D10 minimal activity log | 34-action audit vocabulary | decided |
| D12 no embedding; docx lists filenames | images embedded in the workbook | decided |
| D13/D14 evidence tree and naming | content-addressed flat store | decided |
| D15 Ready-to-complete / Complete / reopen | claim → submit → form ready | decided |
| D20 follow latest template version | schema pinning at form creation | decided |
| D25 no estimates in the plan | effort bands, capacity check, calendar | decided |

## Open items

Carried from the plan's `06 § Open questions`. None blocks P1.

| ID | Item | Default | Where it bites |
|---|---|---|---|
| O1 | Exact template JSON field names beyond the schema | per `template.schema.json`; refine only inside the schema file | WP-1.2.5 |
| O2 | Values JSON vs normalised rows | JSON keyed by `column_id` | WP-1.1.3, WP-1.3.3 |
| O3 | Form-level evidence folder | `_FormEvidence/` for both types | WP-1.3.5 |
| O4 | Report filename pattern | `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx` | WP-1.5.2 |
| O5 | Report delete/archive in R1 | no; R2 | nothing |
| O6 | Structure preview before generation | in scope | WP-1.2.7 |
| O7 | Pilot sample seeding | setup loads a fixture; engineer can edit | WP-1.1.6 |
| O8 | docx library | `docx` (npm) unless blocked | WP-1.5.1 |
| O9 | HEIC conversion library | `heic2any` or equivalent; test with one real HEIC before P3 ends | WP-1.3.4 |
| O10 | Inbox `_Discarded/` location | sibling of the inbox staging root | WP-1.4.2 |

## WBS corrections open with the BA

Tracked in `02 § Trace to WBS corrections` (10 items: wrong release on report generation, EPO release, four duplicate id pairs, R2 year, blank releases, offline contradiction, R2 overlap, missing acceptance criteria, missing NFRs, signature without a requirement). The plan traces nothing to the uncorrected rows.

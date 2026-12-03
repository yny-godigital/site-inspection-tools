# Decisions and open items register

## Decisions (this package)

The decision table lives in `README.md § Decisions` (D-01–D-33, rescoped 2026-12-02 and tightened 2026-12-03). This file is the register: what each decision replaced, and what stays open.

| Decision | Replaces (from v1.1) | Status |
|---|---|---|
| D-02 docx output, ACC bundle R2 | workbook/compile/bundle/manifest architecture | decided |
| D-03 Hub-only always connected | offline sessions, sync, tablet spool | decided |
| D-04 seal/edition deferred | seal, amendment, edition_step, content_sha | decided; seam kept |
| D-05 engineer-defined builder | "standard SAT format" master record + CLI import | decided |
| D-07 manual SCADA + capture inbox + engineer-initiated trigger (revised 2.2) | screenshot request queue, poll, expiry, stub tool; the 2.0-era push-only boundary | decided; tool tracked elsewhere; unattended capture, streaming, auto-attach and expiry stay out |
| D-08 shared contribution + revision check | claim, lease, renew, release, 12-hour expiry | decided |
| D-11 minimal activity log | 34-action audit vocabulary | decided |
| D-12 no embedding; docx lists filenames | images embedded in the workbook | decided |
| D-13/D-14 evidence tree and naming | content-addressed flat store | decided |
| D-15 Ready-to-complete / Complete / reopen | claim → submit → form ready | decided |
| D-20 follow latest template version | schema pinning at form creation | decided |
| D-25 no estimates in the plan | effort bands, capacity check, calendar | decided |

Decisions added in 2.1 (no v1.1 predecessor): D-27 items are report rows; D-28 template apply carries `base_version`; D-29 preview is template-scoped and the report is created after Save Configuration; D-30 in-tool SCADA recording is R1; D-31 narrative and page orientation are builder configuration; D-32 columns carry `prefill_required`; D-33 activity log is API-only with 11 pairs / 9 actions.

## Open items

Carried from the plan's `06 § Open questions`. None blocks P1.

| ID | Item | Default | Where it bites |
|---|---|---|---|
| O-01 | Exact template JSON field names beyond the schema | per `architecture/contracts/template.schema.json`; refine only inside the schema file | WP-1.2.5 |
| O-02 | Values JSON vs normalised rows | JSON keyed by `column_id` | WP-1.1.3, WP-1.3.3 |
| O-03 | Form-level evidence folder | `_FormEvidence/` for both types | WP-1.3.5 |
| O-04 | Report filename pattern | `<ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx` | WP-1.5.2 |
| O-05 | Report delete/archive in R1 | no; R2 | nothing |
| O-06 | Structure preview before generation | in scope | WP-1.2.7 |
| O-07 | Pilot sample seeding | setup loads a fixture; engineer can edit | WP-1.1.6 |
| O-08 | docx library | `docx` (npm) unless blocked | WP-1.5.1 |
| O-09 | HEIC conversion library | `heic2any` or equivalent; test with one real HEIC before P3 ends | WP-1.3.4 |
| O-10 | Inbox `_Discarded/` location | `<EvidenceRoot>/_Inbox/_Discarded/`, under the inbox staging folder | WP-1.4.2 |
| O-11 | Transport for in-tool screen recording | HTTPS with a site certificate on the site intranet; HTTP on the developer machine. The browser capture API needs a secure context | WP-1.3.8 |

## WBS corrections open with the BA

Nine items are open with the BA: Summary row 21, EPO release, R2 year, offline clauses, R2 template overlap, missing acceptance criteria, missing NFRs, signature without a requirement and the `RXXXX` placeholder. The recording scope is now closed with the BA. The plan traces nothing to the uncorrected rows.

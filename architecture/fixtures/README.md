# Fixtures

> Reference data for the engine, the importer and the spec agent. These are **not** the client's instrument list and **not** an approved workbook. They exist so WP-1.4.1, WP-1.5.5 and WP-1.5.8 can be built and tested before the real list arrives.

Status: authored for v1.1, 26 November 2026. Change path: a new version of the file, no plan edit.

## Files

| File | Purpose | Validates against |
|---|---|---|
| `master-record.cx2.json` | the Cx2 form schema instance: one section, seven columns, three slots | `../contracts/form-schema.schema.json` |
| `master-record.cx3.json` | the Cx3 form schema instance: two sections, eight columns, three slots. The second-form test | `../contracts/form-schema.schema.json` |
| `instrument-list-30.csv` | 30 rows, 15 Cx2 and 15 Cx3, across the `inst` and `loop` sections | the import rules in R63 |
| `instrument-list-bad-duplicate-tag.csv` | three rows, `PT-1001` twice | must be refused with `import_rejected` |
| `instrument-list-bad-missing-level.csv` | three rows, one with a blank level | must be refused with `import_rejected` |

## Import columns

The fixed-column importer (R63) reads exactly these headers, in any order:

| Header | Required | Rule |
|---|---|---|
| `tag` | yes | non-empty, unique within the SAT |
| `level` | yes | `Cx2` or `Cx3` |
| `section_id` | yes | must be a section id in the form's pinned schema |
| `description` | no | free text |
| `range` | no | free text; stored for display, not parsed |
| `unit` | no | free text; the form's enum may narrow it later |

One row becomes one step. `step_no` is the row's data order within its form, starting at 1. A row that fails any rule refuses the whole file and writes nothing; the response is `import_rejected` with one entry per bad row.

## Expected results

- `instrument-list-30.csv` imports as 30 steps: 15 in `cx2-instrument-v1`, 15 in `cx3-instrument-v1`.
- `instrument-list-bad-duplicate-tag.csv` refuses row 3 with `duplicate_tag`; the step table is unchanged.
- `instrument-list-bad-missing-level.csv` refuses row 2 with `missing_level`; the step table is unchanged.

## Conflict rule

The precedence rule is decided (closes the decision in `O13`):

1. **The instrument list wins** for `tag`, `range` and `level`. It is the source of what is tested.
2. **The drawings win** for physical location and description when the two disagree.
3. **A conflict is not resolved by the importer.** The row is refused and the engineer names the winner. The import never silently picks one.

The real list remains a swap-in. Its column names may differ; the mapping to the six headers above is the engineer's setup decision, recorded once per project.

## Golden workbook

There is no client-approved specimen workbook. The golden workbook is produced by WP-1.4.1 from `master-record.cx2.json` plus `instrument-list-30.csv`, checked in with that task, and re-generated only when the schema or the fixture changes. R52's "agreed specimen" is satisfied by that generated file plus the engineer's sign-off on the real layout when it arrives; until then the fixture pair is the reference and the workbook is not claimed to be client-approved.

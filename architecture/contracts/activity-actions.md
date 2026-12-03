# Activity actions

Normative for the minimal activity log (D-10). Closed vocabulary: a pair outside it fails the test (R73).

## Rule

One `activity` row per state change, with server time, actor, entity, entity id, action and detail JSON. Per-record attribution (`created_by`, `updated_by`, `removed_by` and timestamps) is on the record itself, not only in the log. No audit UI in R1.

## Vocabulary

| Entity | Action | When |
|---|---|---|
| `report` | `create` | a SAT report is created |
| `template` | `save` | a `Save Configuration` creates a new immutable version |
| `item` | `save` | values or remarks saved |
| `evidence` | `attach` | a file is uploaded or attached from the inbox |
| `evidence` | `remove` | a file is soft-removed |
| `form` | `complete` | the form is marked Complete |
| `form` | `reopen` | the form is reopened (explicitly or by an edit) |
| `report` | `generate` | the docx is generated |
| `item` | `delete` | an item is soft-deleted |
| `schema` | `delete` | a schema element (section/form/column/sub-form) is soft-deactivated |
| `inbox` | `discard` | an inbox file is discarded |

That is 11 entity/action pairs across 9 actions. The detail JSON carries what the reviewer needs: for `item.save` the changed `column_id`s and the new revision; for `evidence.attach` the path and filename; for `schema.delete` the affected child ids; for `report.generate` the template version used.

Capture requests (R84) are not activity-logged: the `capture_request` table is their own history (state `sent`/`recording` → `arrived`, `stopped_at`).

## What this replaces

The 34-pair audit vocabulary of v1.1 (`audit-actions.md`) is retired with the seal/bundle architecture. No audit UI exists in R1; the log is queryable through `GET /reports/{reportId}/activity`.

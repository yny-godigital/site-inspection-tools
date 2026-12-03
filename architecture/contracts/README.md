# Contract pack

Normative files. A contract file changes only by plan amendment; a fixture changes by version with no plan edit.

| File | What it fixes |
|---|---|
| `template.schema.json` | the engineer-built template payload: sections, fields, forms, headers, columns, remarks, evidence rules, signature placeholder, sub-forms |
| `evidence-layout.md` | the evidence tree, filename rule, sanitisation, `_Removed/` |
| `capture-inbox.md` | the external tool's multipart POST, metadata, idempotency, errors |
| `activity-actions.md` | the minimal activity vocabulary (11 pairs) |
| `error-catalogue.md` | every error code, HTTP status and `details` shape (15 codes) |
| `capabilities.md` | the engineer role, the capture token and the route map |
| `dependencies.md` | the pinned runtime, client and build set |

Retired with the 2.0 rescope: `form-schema.schema.json`, `manifest.schema.json`, `bundle.layout.json`, `content-sha.md`, `audit-actions.md`.

## Fixtures

Reference data in `../fixtures/`:

| Fixture | Validates against |
|---|---|
| `template-fixture.json` | `template.schema.json` |
| `report-fixture.json` | the instantiated structure of the template fixture (two forms, a few items) |
| `evidence/site-sample.jpg`, `evidence/scada-sample.png`, `evidence/site-sample.mp4` | the evidence layout and limits |
| `changes/template-change-remove.json` | a modify payload that removes one column and one item |
| `README.md` | the case list and expectations |

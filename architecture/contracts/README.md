# Contract pack

Normative files. A contract file changes only by plan amendment; a fixture changes by version with no plan edit.

| File | What it fixes |
|---|---|
| `template.schema.json` | the engineer-built template payload: sections, fields, forms, headers, columns, remarks, evidence rules, signature placeholder, sub-forms |
| `evidence-layout.md` | the evidence tree, filename rule, sanitisation, `_Removed/` |
| `capture-inbox.md` | the external tool's multipart POST, metadata (including `request_id`), idempotency, errors |
| `capture-trigger.md` | the Hub→tool trigger contract: the tool's capture-requests endpoint, responses, recording cap, return path |
| `activity-actions.md` | the minimal activity vocabulary (11 pairs) |
| `error-catalogue.md` | every error code, HTTP status and `details` shape (18 codes) |
| `capabilities.md` | the engineer role, the capture token and the route map |
| `dependencies.md` | the pinned runtime, client and build set |

Retired with the 2.0 rescope: form-schema.schema.json, manifest.schema.json, bundle.layout.json, content-sha.md, audit-actions.md.

## Fixtures

Reference data in `architecture/fixtures/`:

| Fixture | Validates against |
|---|---|
| `architecture/fixtures/template-fixture.json` | `architecture/contracts/template.schema.json` |
| `architecture/fixtures/report-fixture.json` | the instantiated structure of the template fixture (two forms, a few items) |
| `architecture/fixtures/evidence/site-sample.jpg`, `architecture/fixtures/evidence/scada-sample.png`, `architecture/fixtures/evidence/site-sample.mp4` | the evidence layout and limits |
| `architecture/fixtures/changes/template-change-remove.json` | a modify payload that removes one column and one sub-form |
| `README.md` | the case list and expectations |

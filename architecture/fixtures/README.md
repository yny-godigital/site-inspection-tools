# Fixtures

Reference data. The real pilot sample replaces `template-fixture.json` and `report-fixture.json` without a code change.

| Fixture | What it is | Used by |
|---|---|---|
| `template-fixture.json` | The pilot sample template: two sections, one form with a sub-form, one form without; item-level and form-level evidence rules; one signature placeholder; section narrative; a landscape override on `frm_cx3_functional`; one `prefill_required` column | Schema validation (WP-1.2.5), builder round-trip, docx rendering (WP-1.5.1) |
| `report-fixture.json` | A sample report with four items, saved values, remarks and five evidence rows, one already soft-removed | Execution and progress tests (P3), docx content tests (P5) |
| `evidence/site-sample.jpg` | 1600×1200 JPEG under the 20 MB cap | Upload tests (WP-1.3.4), tree placement (WP-1.3.5) |
| `evidence/scada-sample.png` | 1920×1080 PNG screenshot stand-in | Inbox attach tests (WP-1.4.1, WP-1.4.2) |
| `evidence/site-sample.mp4` | 5-second MP4 video stand-in (well under the 500 MB / 10 min cap) | Video upload and recording tests (WP-1.3.4, WP-1.3.8) |
| `changes/template-change-remove.json` | A modify payload removing one column and one sub-form, with the expected impact and evidence move | Impact dry-run and apply tests (WP-1.2.8), sync/continue tests (WP-1.6.1) |

## Evidence expectations

- `evidence/site-sample.jpg` uploads as site evidence to `itm_019300000001` and must land at `PRJ01/SAT-2026-001/03_Commissioning/3.2_Cx2_Instrument_Check/012_PT-101/Site/` with a filename matching the rule in `architecture/contracts/evidence-layout.md`.
- `evidence/scada-sample.png` posts to the inbox and attaches to the same item as SCADA evidence.
- The item `itm_019300000003` row sits under the valve sub-form; removing `sbf_valve` moves its folder to `PRJ01/SAT-2026-001/03_Commissioning/3.3_Cx3_Functional_Loop_Test/_Removed/001_XV-201/`.
- The removed row in `report-fixture.json` shows the `_Removed/` placement for a removed item's folder.

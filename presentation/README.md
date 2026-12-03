# Presentation set

Fourteen sequences (S01–S14) derived from `../04-design.md`. Where they disagree with that document, the document wins. Sources are committed in `sources/`; the sequence generator is committed in `scripts/`; receipts land ignored.

The committed `.html` files are the deliverables. To regenerate them, use the archify diagram tool, vendored at `.agents/skills/archify/` (run from the repo root; requires Node).

Regenerate all sequences (from the plan root):

```bash
cd presentation && python3 scripts/gen_sequences.py && \
  for f in sources/s*.sequence.json; do
    node ../.agents/skills/archify/bin/archify.mjs finalize sequence "$f" "$(basename "$f" .sequence.json).html" --quality showcase
  done
```

Regenerate one sequence:

```bash
cd presentation && node ../.agents/skills/archify/bin/archify.mjs finalize sequence \
  sources/s07-execute-save.sequence.json s07-execute-save.html --quality showcase
```

## Map

| # | File | Covers |
|---|---|---|
| S01 | s01-sign-in | auth, one role, session restart |
| S02 | s02-report-list | report list, filters, resume |
| S03 | s03-create-report | create from template or empty |
| S04 | s04-build-schema | the builder: sections, narrative, fields, forms, headers, columns, remarks, evidence, signature, page orientation |
| S05 | s05-save-template | generate, save immutable versions, modify with impact |
| S06 | s06-item-rows | test-item rows configuration |
| S07 | s07-execute-save | execute: navigate, save results, merge |
| S08 | s08-site-evidence | site evidence upload, tree placement, remove |
| S09 | s09-inbox | capture: in-app recording, tool trigger, inbox attach |
| S10 | s10-form-complete | Ready to complete, Complete, reopen |
| S11 | s11-docx | docx generation and download |
| S12 | s12-template-change | template change while working |
| S13 | s13-revision-conflict | two engineers, one item |
| S14 | s14-setup | install, accounts, tokens (inbox and capture tool) |

Behaviour that is a flow, not a sequence (unsaved-changes guard, connection loss, soft delete with data, evidence remove/replace, impact preview) lives as step lists in `../04-design.md § Flows`.

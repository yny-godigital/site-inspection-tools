# Git repo hygiene

## Layout

| Path | Holds |
|---|---|
| `REL-1/` | The release 1 master plan: version folders `v2.2`–`v2.4`, their seals, `CURRENT`, `CHANGELOG.md`, `CHANGELOG.diff`. This folder is the pack's initiative root, so seals and changelogs sit here, never inside a version folder. |
| `REL-1/scripts/` | `validate_pack.py`, the gate for the pack. |
| `roadmap/` | The product roadmap for the whole application across releases. Status: draft, not approved. |

Use the `master-plan` skill for anything under `REL-1/`: a new version folder, a seal, a
changelog, `CURRENT`. Use the `project-roadmap` skill for anything under `roadmap/`: release
scope, order, capabilities and the requirements above release 1. Neither skill writes into the
other's folder, and the roadmap never restates a pack contract.

1. **No absolute paths in committed files.** Reference by repo-relative path. Name external tools without their install location ("the archify diagram tool, an installed skill, not part of this repo"). An absolute path breaks on the next workspace move or machine.
2. **Every dependency a committed document needs must be committed.** Generator scripts, sources, schemas. Never instruct a reader to run or read a file the `.gitignore` excludes. If a needed artifact is deliberately kept external, inline the facts the repo requires instead of pointing at the file.
3. **Facts, not genealogy.** No provenance lines ("Source: handoff §…", "rescope handoff: <path>"). History belongs in git log. An external source gets at most one factual sentence ("the WBS workbook is tracked at SharePoint", "kept separately with the BA") with no path. If a mention is not needed as fact, remove it; do not just rephrase it.
4. **Only user-made decisions become decisions.** An option that was not discussed, explored or decided stays in the open-items register, never as design text written as if decided.
5. **Check what git actually tracks.** Before committing, compare `git ls-files` against the `.gitignore` claims: no receipts (`.working/`, `.receipts/`, `*.delivery.json`, `*.finalize.json`, `*.browser-check.json`), no `.pi/`, and nothing tracked that the ignore rules say is ignored. Never force-add a file that the ignore rules exclude.
6. **Run the repo's gate before reporting done.** After editing any pack document, run `python3 REL-1/scripts/validate_pack.py REL-1/v2.4` (use the version you edited) and make it exit `0`, including refreshing the `pack.json` hashes (`--emit`). The gate is the consistency contract: pack structure, pictures, route parity between `04 § Interfaces` and `04 § Route coverage`, error-code closure, payload-schema and seed-fixture validation, count reconciliation, reference resolution, ID mention resolution, retired terms and git hygiene. The seven pack documents live in the current version folder under `REL-1/`; the gate resolves them there and the changelog check resolves against `REL-1/CHANGELOG.md`. Verify a seal from inside `REL-1/`, where its paths are relative: `cd REL-1 && sha256sum -c v2.4.sha256`.
7. **Memory and earlier reads are pointers, not sources.** Re-read the current files before consequential edits. Re-verify everything after a cwd or workspace change; do not carry stale context across it.
8. **Report findings as numbered items, each with one concrete fix.** The user replies with numbered decisions; keep every finding actionable in one line.
9. **Audit as the receiver.** When checking a repo for gaps, simulate handing the repo to someone with only the git clone: every doc reference must resolve, every command must run, every claim must be verifiable from the tree.
10. **The pack is the single source; every fact lives inside the version folder.** A component set or a state set is written once as a table in the pack (`03 § Components`) and drawn once as a `mermaid` block beside it in the same document. The exact wire text is normative in `04 § Interfaces`, the error catalogue in `04 § Errors`, and the payload schema, seed fixtures and on-disk layouts in `04 § Data shapes` — fenced blocks inside the pack, so the seal covers them and the changelog diff shows them. No separate contract files, no annex folders, no diagram files, no generated HTML: the pack validator (`REL-1/scripts/validate_pack.py`) checks each picture against its table and against the prose in both directions and reports `DIAGRAM_MISSING` or `DIAGRAM_DRIFT` on a mismatch, so a half-done update fails the gate rather than shipping two shapes. Binary test media are receiver-owned and stay out of the repo.
11. **Two artefacts, two skills.** `REL-1/` is a sealed handoff pack: change it only through the `master-plan` skill's version-folder path (copy the numbered documents forward, edit, gate, seal beside the folder, changelog, `CURRENT`). Never edit a sealed folder, never `cp -r` a version, never move a seal inside it. `roadmap/` is the product view above release 1: change it with the `project-roadmap` skill, keep its status `draft` until the requester approves it in words, and record a change as a decision or a revision entry rather than rewriting history.

# Contract pack

> Reference annex to the plan pack. The plan (`../00-index.md`) is the single source of truth. On routes and payloads the interface spec applies; on the shapes below these files apply.

Status: authored for v1.1, 26 November 2026. These files close the gap between "the plan describes a contract" and "an agent can generate a spec without inventing one".

| File | Kind | What it fixes | Change path |
|---|---|---|---|
| `form-schema.schema.json` | contract | the master-record shape: sections, columns, types, slots, layout keys | plan amendment if a key changes; a new schema version if a value changes |
| `manifest.schema.json` | contract | the manifest inside every bundle | plan amendment |
| `bundle.layout.json` | data-shaped config | the tree, file naming and archive form | versioned file, no plan edit |
| `content-sha.md` | contract | the canonical form, the hash and three acceptance vectors | plan amendment |
| `error-catalogue.md` | contract | every error code, status and `details` shape | plan amendment |
| `audit-actions.md` | contract | the audit entity/action vocabulary | plan amendment |
| `capabilities.md` | contract | the principals, capability names and route map | plan amendment |
| `dependencies.md` | contract | the pinned runtime and build set, including native modules | plan amendment |
| `../fixtures/` | data-shaped | two reference master records, a 30-row instrument list and two bad fixtures | versioned file, no plan edit |

## Rules

1. **A contract file is normative.** The prose in `04-design.md` and `architecture-v1-interface-spec.md` points at it; where they disagree, the contract file wins and the prose is corrected.
2. **A data-shaped file is replaceable.** The production master record (WP-1.5.4) and the client's real instrument list swap in without a code change. The fixtures exist so the engine and the importer have something to test against before those arrive.
3. **Every change is hashed.** `pack.json` records the seven numbered documents; `contracts/` and `fixtures/` are listed in `00-index.md § source_artifacts` and their hashes are recorded in the v1.1 handoff note.
4. **No invented client content.** The fixtures are labelled reference data, not the client's format. The production format remains engineer-owned.

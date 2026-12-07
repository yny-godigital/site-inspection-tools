# Changelog — SAT PoC v1 R1 pilot

**From:** v2.3 (sealed 2026-12-04) · **To:** v2.4
**Reason:** writing the release roadmap against this pack surfaced seven places where the pack
said something the delivery cannot honour, or said an R1 limit as if it were permanent. No
requirement, work package, route or error code is added or removed; the counts stay 50
requirements, 36 work packages, 35 routes, 18 error codes.
**Approved by:** Chew, the accepting authority named in `01 § Authority` (`O12`)

| ID | Change | Rationale | Impact |
|---|---|---|---|
| — | Release references spelled out as "a later release" in `00`, `01`, `03` | The release label `R2` is also the requirement `R2`; one token meant two things | prose only; no id moves |
| `P-1` | ACC bundle, seal and pinning no longer labelled `R2` | ACC lands after the multi-project release, not next | `01 § Out of scope`, `01 § Deferred`, `03 § Alternatives considered` |
| `P-2` | AI deferrals reworded: AI reads source SAT documents, never evidence, and never designs the template | the old wording pointed at evidence reading and template setup | `01 § Out of scope`, `01 § Deferred`; `00 § What this delivery is not` |
| `P-5` | The single `future` deferral row split into its own rows | video, EPO, QA/QC, dashboard, planning and FAT have different homes | `01 § Deferred` |
| `P-8` | `R84`, the trigger payload and `WP-1.4.4` carry the item's `scada_target`; `test_item` stores it | the tool cannot open the requested screen without a target, and the WBS expects a per-item mapping | `03 § External contracts`, `03 § Data`, `04 § Interfaces`, `04 § Rules and limits` rule 20, `02` R84, `05` WP-1.4.4 |
| `P-10` | `POST /evidence` takes an `Idempotency-Key`; `evidence` stores it; `WP-1.3.4` accepts it | a retried upload with a new timestamp stored a second copy | `03 § Data`, `04 § Interfaces`, `04 § Rules and limits` rule 11, `05` WP-1.3.4 |
| `P-11` | Report state text scoped to R1 | "never cycles" read as permanent; archive and pinning later add states | `04 § State machines` |
| `P-12` | Activity vocabulary scoped to R1 | "closed" read as permanent; later releases add actions | `04 § Activity vocabulary` |
| `O12` | Answered: Chew accepts delivery and approves a scope change | the handoff had no acceptor | `00` front matter, `01 § Authority`, `06 § Open` |

**Phases affected:** none. P1 exits on `dotnet restore && dotnet build && dotnet test` as
before; P3 and P4 gain the target and the idempotency key inside their existing packages.
**Files touched:** 00, 01, 02, 03, 04, 05, 06.

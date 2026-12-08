---
system: SIT
title: Site Inspection Tool — decisions
status: draft
revision: 1
date: 2026-12-06
---

# Decisions

Three lists. **Settled**: the requester said it. **Deferred**: nobody has said it yet, so
it has an owner and the release that must settle it before that release starts.
**Corrections**: places where the sealed release 1 master plan now says something
untrue, with the one fix each needs.

A settled decision here is a scope decision. It becomes design text only in the release
that carries it, and never in the sealed master plan.

## Settled

| ID | Decision | Date | Source | Where it lands |
|---|---|---|---|---|
| D-01 | The end state is a platform, not a pilot: one tool for SAT, later FAT and QA/QC, on any project and any client | 2026-12-06 | requester | `PROJECT.md § Vision` |
| D-02 | Release 2 is multi-project, administration and template centre. Its success test is a second site and second project running a SAT with no developer present | 2026-12-06 | requester | `ROADMAP § REL-2` |
| D-03 | Offline capture and sync is its own release, placed immediately after release 2 | 2026-12-06 | requester | `ROADMAP § REL-3` |
| D-04 | ACC is a release after release 2. It is neither dropped nor part of release 2 | 2026-12-06 | requester | `ROADMAP § REL-5` |
| D-05 | AI reads the source SAT documents only: Excel, Word, PDF, scanned pages, diagrams. It never reads evidence photos or screenshots, and it never designs or suggests the template | 2026-12-06 | requester | `ROADMAP § REL-4` |
| D-06 | AI output is proposed information placed in the report for engineer confirmation. Nothing reaches the record unconfirmed. A document the tool cannot read yields nothing and says so | 2026-12-06 | requester | `REQUIREMENTS § C-10` |
| D-07 | The failure test for the whole application: the engineer works twice so paper stays the record, or the tool only works in the demo room | 2026-12-06 | requester | `PROJECT.md § Refusals` |
| D-08 | Binding constraint: a small team, one real site per release, and every release exits on a real site record with fewer engineer hours than the paper route | 2026-12-06 | requester | `PROJECT.md § Binding constraints` |
| D-20 | Chew accepts delivery of each release and approves a scope change after the pilot seal | 2026-12-06 | requester | `PROJECT.md § Who uses it` |
| D-21 | Offline-first includes migrating the tablet client from a browser app to a native mobile application. The hub contracts, the evidence tree and the report are unchanged; the native app uses native capture instead of the browser capture API, so the secure-context constraint on in-tool recording no longer applies | 2026-12-06 | requester | `ROADMAP § REL-3` |
| D-22 | The browser client is retired at release 3. The native tablet app is the only field client; a browser path can return later only as a separate desktop capability | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-23 | The template builder stays. The register's assumption that the report format and columns are fixed is dead: the engineer defines the format in the app | 2026-12-06 | Chew | `REQUIREMENTS § C-03` |
| D-24 | File-based operation stays: a report exports a CSV in the format agreed with the capture tool team, for use when the tool runs from files | 2026-12-06 | Chew | `ROADMAP § REL-6` |
| D-25 | Evidence names are device-scoped, so two devices uploading to the same item cannot overwrite each other — superseded by `D-48` | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-26 | The field device is a Windows tablet; the native client targets it | 2026-12-06 | Chew | `PROJECT.md § Binding constraints` |
| D-27 | There is no report assignment: any engineer with access to the project may execute any of its reports | 2026-12-06 | Chew | `REQUIREMENTS § C-04` |
| D-28 | There is no report copy: a new SAT starts from the template, never from an earlier report | 2026-12-06 | Chew | `REQUIREMENTS § C-02` |
| D-29 | Release 1 runs one report template. More templates, one per project and layout, arrive with the template centre in release 2 | 2026-12-06 | Chew | `ROADMAP § REL-2` |
| D-30 | EPO capture is engineer-triggered, like the pilot capture. It is not unattended capture fired by the control system | 2026-12-06 | Chew | `ROADMAP § REL-2` |
| D-31 | The submission bundle carries screenshots, site photos and video. The report document embeds site photos and screenshots only; video stays in the bundle | 2026-12-06 | Chew | `ROADMAP § REL-5` |
| D-32 | English only, in the app and in the report | 2026-12-06 | Chew | `PROJECT.md § Binding constraints` |
| D-33 | There is no readiness contract with the capture tool. The Hub asks for a capture, and if the call fails or is refused the engineer sees the cause and keeps the manual paths. The register's request for a ready state, a sequential mode check and a verification run (`R1.56`) is not carried | 2026-12-06 | Chew | `ROADMAP § REL-6` |
| D-34 | The capture trigger carries the item's SCADA target. Each item stores its mapping, read from the source document and validated at import; a missing or invalid mapping is listed, never guessed. Carried by the sealed `v2.4` pack (`P-8`) | 2026-12-06 | Chew | `ROADMAP § REL-6` |
| D-35 | The hub records its own receipt time beside the device capture time. Ordering and report dates use the hub time; the device time is kept as captured metadata. Carried by the sealed `v2.4` pack (`evidence.received_at`) | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-36 | Every release that changes stored data carries an upgrade requirement: an existing site install is upgraded in place, its data migrated, and the previous version recoverable until the new one is accepted on site | 2026-12-06 | Chew | `ROADMAP § REL-2` |
| D-37 | Backup and restore is owned in release 2: a documented copy of the database and the evidence tree, with a restore that is tested, not just documented. Release 7 replaces it with hosted retention | 2026-12-06 | Chew | `ROADMAP § REL-2` |
| D-38 | A disabled engineer's queued work is not accepted by the hub. The queue stays on the device, and an administrator may reassign the work to another engineer | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-39 | A report code is unique within its project, not across projects | 2026-12-06 | Chew | `REQUIREMENTS § RQ-04` |
| D-40 | Training material and first-line support are out of this plan. One short user note ships with each release | 2026-12-06 | Chew | `PROJECT.md § Out of scope` |
| D-41 | The company privacy policy governs people appearing in site photos. The app records who captured each file and when, and performs no face detection or biometric processing | 2026-12-06 | Chew | `REQUIREMENTS § N-11` |
| D-42 | Templates belong to a project. Template versioning is unchanged: every save is an immutable version (`RQ-08`), and a report can be pinned to the version it used (`RQ-23`) | 2026-12-06 | Chew | `REQUIREMENTS § RQ-11` |
| D-43 | Hardware procurement and management is internal to the company and is not a roadmap decision | 2026-12-06 | Chew | `PROJECT.md § Out of scope` |
| D-44 | Each tablet is recorded in the hub (owner, label, first and last contact, revoked) and the app identifies itself, so offline duration is measurable and a lost tablet is revoked in one action. Offline access is valid for 7 days from the last sign-in with the hub; after that the device must sign in before more work, and queued work is kept | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-45 | On reconnect the device checks the report's template version before uploading and offers the same Sync / Continue choice as the online rule. An incompatible queued change is refused naming the affected fields, kept on the device, and never dropped; the refusal is the fallback when the check is missed | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-46 | Archive and pin are both frozen for sync. A queued write to an archived or pinned report is refused with a cause and kept on the device; an administrator unarchives the report to accept it | 2026-12-06 | Chew | `ROADMAP § REL-5` |
| D-47 | The app declares its version on every call. The hub holds a minimum supported version and refuses an older one with one error naming the minimum; the previous version stays supported, and beyond that the app must update before work continues | 2026-12-06 | Chew | `ROADMAP § REL-3` |
| D-48 | `D-25` is withdrawn in full. The evidence filename already carries a content hash, so different files cannot overwrite each other and a retry of the same bytes gets the same name. The real gap is that an evidence upload has no idempotency key, so a retry can store a second copy. The upload gains a client-supplied key; the naming rule keeps its hash and gains no device element | 2026-12-06 | Chew | `REQUIREMENTS § RQ-50` |
| D-49 | A template can be copied into another project as a new template with its own version history | 2026-12-06 | Chew | `REQUIREMENTS § RQ-11` |
| D-50 | A project closes to read-only: its records and evidence stay retrievable, no new work is accepted, and an export of the record plus evidence is available on request | 2026-12-06 | Chew | `ROADMAP § REL-2` |
| D-51 | The hub warns before its disk is full and refuses new evidence rather than filling it; the capacity target belongs to operations and stays open | 2026-12-06 | Chew | `REQUIREMENTS § N-12` |
| D-52 | Generation time for the report and the bundle is measured on the pilot report, and the target for larger reports is set from that measurement rather than invented | 2026-12-06 | Chew | `REQUIREMENTS § N-13` |
| D-53 | The report gains an `Archived` state and a frozen flag for a pinned report; a project gains `Closed`. Unarchive returns an archived report to the active list, so the report status is no longer a one-way list. Nothing is deleted by archive | 2026-12-06 | Chew | `ROADMAP § REL-2` |
| D-54 | The activity vocabulary grows with each release that adds a state change: archive, unarchive, pin, project close, share and sync each gain their actions when their release lands. It stays a closed list per release | 2026-12-06 | Chew | `DECISIONS § P-12` |
| D-55 | The evidence row gains a hub receipt time set by the hub, kept beside the device capture time | 2026-12-06 | Chew | `REQUIREMENTS § RQ-60` |
| D-56 | The SCADA target is stored on the test item, filled at import, not in the template payload | 2026-12-06 | Chew | `DECISIONS § P-8` |
| D-57 | An unresolved sync conflict lives on the device only. The hub exposes the current value and revision, and the engineer's choice is applied as a normal save at that revision | 2026-12-06 | Chew | `REQUIREMENTS § RQ-57` |
| D-58 | Template payload evolution is forward-only: a stored version stays readable forever, new saves write the current schema version, and a reader handles every stored version | 2026-12-06 | Chew | `DECISIONS § P-11` |
| D-59 | A project is created and seeded with a chosen template through the admin path; the pilot fixture stays as one example rather than the only template | 2026-12-06 | Chew | `REQUIREMENTS § RQ-26` |

## Deferred

| ID | Decision needed | Owner | Must settle before | Constraint carried |
|---|---|---|---|---|
| D-10 | Which sharing channel is permitted: consumer messaging gateways, mail, or an internal link only | BA / product owner | REL-7 starts | The share capability has no target and ships as a link only, or not at all |
| D-11 | The parity rule between the site record and the cloud copy: which one is master, and what happens when they differ | requester | REL-7 starts | The cloud release cannot define a correct record |
| D-12 | The offline sync budget: how long a device may stay offline, and how much data it may queue | platform | REL-3 starts | No acceptance threshold for the most expensive release |
| D-13 | The availability target once records are hosted in the cloud | platform | REL-7 starts | No way to accept or reject the hosting work |
| D-14 | Which documents may leave the site for AI processing, and which must stay local | requester / security | REL-4 starts | The extraction path cannot be built lawfully or approved |
| D-15 | The ACC project field mapping and who holds the service account used for submission | BA / product owner | REL-5 starts | The bundle cannot be shaped to what ACC expects |
| D-16 | The permission model beyond engineer and administrator: per project, per section, or per report | BA / product owner | REL-2 starts | Administration ships with two roles by default |
| D-17 | Archive and retention rules: who may archive, how long an archived report is kept, how it is found again | BA / product owner | REL-2 starts | Archive ships as "hidden from the active list, kept forever" |
| D-18 | The bundle shape agreed with whoever runs ACC: one folder or one zip, manifest format, naming | BA / product owner | REL-5 starts | The bundle is rebuilt after the first rejection |
| D-19 | Who owns the screen mapping for each SCADA system, including EPO | capture tool owner | REL-2 starts | Every new control system waits on the tool team |

`D-09` was withdrawn during drafting and left no trace; numbering continues at `D-10`.

## Corrections the sealed master plan needs (extension)

The master plan at `../REL-1/v2.4` is sealed and read-only. These are not edits made here;
they are changes for the next version folder, each with the one fix it needs.

Closed by `v2.4`: `P-1`, `P-2`, `P-5`, `P-8`, `P-10`, `P-11`, `P-12`. `P-11` and `P-12` were closed by scoping their statements to R1, not by adding later states and actions to an R1 pack; the later states stay as decisions `D-53` and `D-54`. `P-7` was withdrawn.
Still open, because they belong to the BA register and not to this repo: `P-3`, `P-4`, `P-6`,
`P-9`.

| ID | Where | What it says now | What changed | One fix |
|---|---|---|---|---|
| P-1 | `01 § Out of scope` and `01 § Deferred` | ACC bundle, manifest, compile and upload are `R2` | ACC is a release after release 2 (`D-04`) | Replace the `R2` label with "a release after R2" in both tables and in `03 § Alternatives considered` |
| P-2 | `01 § Deferred` and `01 § Out of scope` | "AI extraction of readings" and "AI/OCR extraction" point at reading evidence, in `R3` | AI reads source SAT documents only, never evidence (`D-05`) | Reword to "extraction from source SAT documents" and drop the evidence reading |
| P-3 | BA release register, Pilot group | Offline work and sync are a Pilot feature | Release 1 cut them; they are re-homed, not dropped (`D-03`) | Mark the Pilot rows as re-homed to the sync release, so nobody reads them as pilot scope |
| P-4 | BA release register, release 2 Template Centre | "AI-assisted setup for different Excel or Word layouts" | The template is never AI-suggested (`D-05`) | Replace with "read source SAT documents" and state that the template stays engineer-built |
| P-5 | `01 § Deferred` row "QA/QC, dashboard, planning/scheduling, FAT, video" | All parked under "future" together | They now sit in different releases: video in REL-6, the rest unscheduled | Split the row so each item names its own home |
| P-6 | BA release register, `R1.56` and `R1.48` | The tool shows Ready, verifies a run, and SIT checks the target before a capture | No readiness contract (`D-33`); SIT finds a problem by triggering and reporting the cause | Mark the readiness and verification expectations as not carried, so nobody builds a check with nothing to answer it |
| P-7 | `04 § Data shapes`, evidence filename rule | The hub assigns every evidence filename | Withdrawn by `D-48`: the content-hash suffix already prevents overwrite, and two devices cannot collide | No change to the naming rule. The upload gains an idempotency key instead (`P-10`) |
| P-8 | `03 § External contracts` and `04 § Interfaces`, capture trigger payload | `{request_id, capture_kind, requested_at, note?}` — no screen or target | The item's SCADA target is required for the tool to open the right screen (`D-34`, `D-56`) | Add the target field to the trigger, store it on the test item, and add the missing-or-invalid mapping error list |
| P-9 | BA release register, release 3 AI row | "Extract / Suggest readings or results from photo or screenshot" | AI reads source SAT documents only, never evidence (`D-05`) | Mark the row replaced, so nobody builds evidence reading |
| P-10 | `04 § Interfaces`, `POST /evidence` | No idempotency key on an evidence upload | A retry with a new timestamp stores a second copy (`D-48`) | Add a client-supplied key, with the same-key behaviour as the inbox capture route |
| P-11 | `04 § State machines`, report status | "A one-way list, so no picture" — status never cycles | Archive and unarchive cycle, and pin and project close add frozen states (`D-53`) | Replace the one-way list with a report machine that carries `Archived`, a frozen flag and `Closed`, and add the payload evolution rule (`D-58`) |
| P-12 | `04 § Activity vocabulary` | A closed vocabulary of 11 pairs and 9 actions, with no archive, pin, close, share or sync | Each of those is a state change in a later release (`D-54`) | State that the vocabulary is closed per release, and name the actions each release adds |

## How to change this file (extension)

- A settled decision changes only by a new decision row with a date, never by editing the old row.
- A deferred decision that gets answered moves to Settled with its answer, owner and date.
- A correction is closed when a new master plan version folder carries the fix.

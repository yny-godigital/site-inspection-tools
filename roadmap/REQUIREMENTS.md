---
system: SIT
title: Site Inspection Tool — requirements
status: draft
revision: 1
date: 2026-12-06
---

# Requirements

What the application must do, what it must hit, and which capability each requirement
belongs to. A requirement lives in exactly one release, or in the unscheduled list with
a reason. Nothing here is a design.

## Sources

| Tag | Means |
|---|---|
| `pack R##` | a requirement in the sealed release 1 master plan, [`../REL-1/v2.4/02-requirements.md`](../REL-1/v2.4/02-requirements.md) |
| `register Pilot / 2 / 3 / Future` | the BA release register, a sheet in the SIT WBS workbook |
| `D-##` | a decision recorded in `DECISIONS.md` |

The BA release register is held in the SIT WBS workbook, tracked outside this repo. The
facts this document needs from it are inlined below; nothing here depends on that file
being readable. A source written `register … F-###` is a register feature id, not a
foundation id; foundations are `F-01` to `F-09`.

## Capability map

A capability is something a user can do, not a layer or a phase.

| ID | Capability | Makes possible | Requirements | Release |
|---|---|---|---|---|
| C-01 | Access and site setup | The right person gets in; a site machine knows where the hub and the SCADA side are | RQ-01, RQ-02 | 1, 2 |
| C-02 | Manage SAT reports | Reports exist, are found, are corrected, and are removed or archived on purpose | RQ-03, RQ-04, RQ-05, RQ-06 | 1, 2 |
| C-03 | Define the report format | An engineer builds the format once and reuses it, per project | RQ-07, RQ-08, RQ-09, RQ-10, RQ-11 | 1, 2 |
| C-04 | Execute a SAT | Results and remarks are recorded on the tablet without loss | RQ-12, RQ-13, RQ-14 | 1 |
| C-05 | Capture evidence | Site and SCADA evidence is attached to the item it proves | RQ-15, RQ-16, RQ-17, RQ-18, RQ-66 | 1 |
| C-06 | Track status and progress | The engineer and the lead see what is done and what is not | RQ-19 | 1 |
| C-07 | Produce the report output | The client receives a report that matches the record | RQ-20, RQ-21, RQ-22, RQ-23, RQ-24, RQ-64, RQ-65 | 1, 5 |
| C-08 | Administer projects and people | The BA runs the tool without a developer | RQ-25, RQ-26, RQ-27, RQ-67 | 2 |
| C-09 | Work without a reliable network | A tablet keeps working when the hub is unreachable, and nothing is lost | RQ-28, RQ-29, RQ-30, RQ-31, RQ-32, RQ-48, RQ-50, RQ-52, RQ-53, RQ-54, RQ-55, RQ-56, RQ-57, RQ-59, RQ-60, RQ-61, RQ-62, RQ-63 | 3 |
| C-10 | Extract data from source documents | The item list arrives from the source document instead of being typed | RQ-33, RQ-34, RQ-35, RQ-36 | 4 |
| C-11 | Publish and share | Records are reachable beyond the site machine and progress can be shared | RQ-40, RQ-41, RQ-42, RQ-51 | 7 |
| C-12 | Capture from more control systems | The same flow works on EPO in REL-2, other SCADA software and tool-side video | RQ-37, RQ-38, RQ-39, RQ-49 | 2, 6 |
| C-13 | Inspect beyond SAT | QA/QC and FAT use the same tool and the same records | RQ-43, RQ-44 | not scheduled |
| C-14 | See and plan work | Progress insight and site test planning | RQ-45, RQ-46 | not scheduled |
| C-15 | Work from a browser | The same data and permissions on any computer | RQ-47 | not scheduled |

## Foundations

What must exist before the capabilities that stand on it. A foundation is never hidden
inside a capability. How it is built is a decision, not written here.

| ID | Foundation | Unblocks | Home |
|---|---|---|---|
| F-01 | Identity and local accounts | C-01, C-02, C-08 | REL-1 |
| F-02 | Multi-project data model and membership | C-02, C-03, C-08 | REL-2 |
| F-03 | Immutable template versions | C-03, C-07, C-10 | REL-1 |
| F-04 | Evidence tree and naming rule | C-05, C-07, C-09, C-11 | REL-1 |
| F-05 | Local store on the tablet and a sync model with a conflict rule | C-09 | REL-3 |
| F-06 | Document ingestion and extraction pipeline | C-10 | REL-4 |
| F-07 | Cloud deployment and cloud identity | C-11 | REL-7 |
| F-08 | Report lifecycle and retention (delete, archive, retrieve) | C-02, C-07 | REL-2 |
| F-09 | Native tablet client, replacing the browser client for field work | C-04, C-05, C-09 | REL-3 |

## Requirements

Priority: `M` must for the release that carries it, `S` should.

### C-01 Access and site setup

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-01 | An engineer signs in with a username and password, sees their name, and logs out; a restart forces a new sign-in. | M | A wrong password keeps the login page with a message; a right one opens the report list; `GET /me` returns the name; after a restart the next request is refused. | pack R1, R2, R4 | 1 |
| RQ-02 | A site machine can be pointed at the hub and at the SCADA side from a setup screen, each connection tested on its own, and the address saved only after the checks pass. | M | With a blank or malformed value the screen refuses to save; with the hub reachable and the SCADA side not, the two results are shown separately; a saved address survives a restart. | register Pilot, F-003 | 2 |

### C-02 Manage SAT reports

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-03 | The report list shows project code, report code, description, status and progress, filters on all four, shows the active filters, and clears them. When more than one project exists, the list covers every project the engineer can access. | M | A status filter hides the others; Clear Filters restores the list; reports from two accessible projects appear in one list while a project the engineer cannot access does not appear. | pack R10, R11; D-50 | 1 |
| RQ-04 | A report is created from a saved template or from an empty structure; the code is mandatory and unique within its project; entered values survive a move into the builder and back. | M | A missing code is refused naming the field; a duplicate code in the same project is refused with its own error while the same code in another project is allowed; Cancel creates nothing. | pack R12, R13; D-39 | 1 |
| RQ-05 | Report details can be corrected after creation (project code, description) without recreating the report or losing results. | M | Changing the description and saving leaves every recorded result and evidence file unchanged and readable. | register 2, F-009 | 2 |
| RQ-06 | An unused draft can be deleted; a report holding results or evidence can be archived, stays retrievable, and leaves the active list; an administrator can unarchive it back. | M | A deleted draft is absent from lists and cannot be opened; an archived report is out of the active list, findable in the archive, and still opens with its results and evidence; after unarchive it is active again with nothing lost. | register 2; pack O5; D-53 | 2 |

### C-03 Define the report format

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-07 | An engineer builds the format in the app: sections with narrative, section fields, forms, form headers, columns, remarks, site and SCADA evidence rules, signature placeholder and page orientation. | M | Each element round-trips through save and reload; a form set to landscape renders landscape; a signature placeholder renders lines and stores no signature data. | pack R15, R20–R28 | 1 |
| RQ-08 | Saving the configuration creates a new immutable version; an earlier version is never changed by a later save. | M | Two saves produce two versions; the first payload is byte-identical afterwards. | pack R30 | 1 |
| RQ-09 | A template change previews its impact on saved items and evidence, soft-deactivates what is removed, keeps the data, and asks before a destructive change. | M | Removing a column names the affected items; applying keeps their values, moves deactivated evidence out of the active tree, and leaves active items unchanged. | pack R31, R32 | 1 |
| RQ-10 | Test item rows are added, edited, sequenced and removed per form against the configured columns; an item missing a required source value is flagged. | M | Rows keep stable ids across a reload; an item missing a required source value is visibly flagged. | pack R33 | 1 |
| RQ-11 | Several projects coexist, each with its own templates and layouts; a template is usable by more than one report without editing the template, and a template can be copied into another project as a new template with its own version history. Versioning is unchanged: every save is an immutable version. | M | Project B's report uses project B's layout while project A's report keeps its own; a new report in A or B offers that project's templates only; a copied template changes in B without changing A's copy; two saves of one template leave the earlier version byte-identical. | register 2, Template Centre; D-42, D-49 | 2 |

### C-04 Execute a SAT

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-12 | The engineer moves section to form to sub-form list to item list, sees status and progress at each level, and returns up a level with the position kept. | M | A form with two sub-forms opens the sub-form list, one without opens the item list, and going back keeps the position. | pack R41 | 1 |
| RQ-13 | Items are searched by tag, name or description and filtered by section, form, sub-form and status, with the active criteria and list position kept on return. | M | Searching a tag returns the item with its location and status; returning from the item keeps the search; Clear All empties it. | pack R42 | 1 |
| RQ-14 | The item screen renders one input per column by data type, shows saved values and evidence, saves results and remarks, and refuses a stale save with the current revision. | M | A result save leaves evidence untouched and the reverse; a stale save is refused with the current revision and no data is lost. | pack R44, R48, R49 | 1 |

### C-05 Capture evidence

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-15 | Site photo and video are captured or uploaded at the configured level, previewed before confirm, and removable one file at a time without touching the others. | M | Two photos on one item both persist; Cancel discards only the new capture; removing one leaves the other. | pack R45, R82 | 1 |
| RQ-16 | SCADA evidence can be captured in the app (screenshot, start and stop recording) or received from the capture tool, previewed, confirmed and removed one file at a time. | M | Start then Stop produces a recording attached to the item; a screenshot uploads the same way; each carries capture metadata. | pack R46 | 1 |
| RQ-17 | Every accepted file lands in the human-readable tree under its report, section, form and item, with the agreed filename, and a removal moves it out of the active tree without deleting it. | M | An upload lands at the agreed path with the agreed filename; a second upload reuses the folder; a removal leaves the bytes retrievable. | pack R47 | 1 |
| RQ-18 | The engineer triggers the capture tool for a screenshot or a start and stop recording; the item's SCADA target travels with the trigger so the tool opens the requested screen; the result returns through the inbox and attaches like any inbox file; an unreachable tool says so and leaves manual capture available. | M | A trigger against the mock tool returns a request id, carries the item's target, and the posted file links to it; an item with no target is refused naming it; an unreachable tool shows the cause and both manual paths still work. | pack R70, R84 | 1 |
| RQ-66 | Before capturing or queueing evidence, the app checks free space on the device and needs enough for the file; if there is not enough it says how much is needed and keeps the queue intact. | M | With almost no free space, a capture is refused naming the required amount, and the queue is unchanged. | D-51; finding 3 | 3 |

### C-06 Track status and progress

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-19 | Item readiness is computed from its required values and evidence rules; a form is marked complete by the engineer only when its items are ready, and an edit afterwards reopens it; report status follows. | M | An item with one required value missing is not ready; Complete is refused with the blocking items named; editing an item reopens the form. | pack R50, R51 | 1 |

### C-07 Produce the report output

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-20 | The report is generated on demand as an A4 document with sections, forms, results, remarks, statuses, evidence filenames and signature lines, and nothing is stored as a permanent artefact. | M | The file opens without a repair prompt in two office suites; every active form appears; a landscape form renders landscape; no file artefact is left behind. | pack R71, R72 | 1 |
| RQ-21 | The generated report can carry the site photos and SCADA screenshots in the layout, not only their filenames. | M | A report generated for one real SAT shows the site photo and the SCADA screenshot beside their item, and the file still opens without a repair prompt. | register 2, Complete Draft | 5 |
| RQ-22 | One report produces one submission bundle: the document, the evidence tree under the agreed naming, and a manifest that lists them. The bundle carries screenshots, site photos and video; the document itself embeds site photos and screenshots only. | M | A person opens the bundle and finds every file the manifest names, including the video; the document shows photos and screenshots and no video; a bundle for a partly complete report says which forms are not complete. | register 2; pack `§ Deferred`; D-31 | 5 |
| RQ-23 | A report is pinned to the template edition it used, so a later template change does not alter an archived report or its bundle. | M | A template change after archive leaves the archived report and its bundle identical when opened again. | pack R30, `§ Deferred` | 5 |
| RQ-24 | The engineer submits the bundle to ACC from the app; a refusal is reported with the cause and the bundle stays available for a manual upload. | M | One submission is accepted by ACC; a rejected one names the cause and leaves the bundle intact. | register; pack `§ Deferred` | 5 |
| RQ-64 | Archived and pinned reports are frozen for sync: a queued write is refused with a cause, kept on the device, and accepted once an administrator unarchives the report. | M | A queued write to an archived report is refused and kept; after the report is unarchived, the same write succeeds and the record is unchanged until then. | D-46 | 5 |
| RQ-65 | Before the report or the bundle is generated, every referenced evidence file is checked: it exists, and its bytes match the recorded hash. Missing or changed files are named, and the bundle is not produced. | M | With one evidence file deleted from the tree, generation names it and produces no bundle; restoring the file lets generation succeed. | finding 2 | 5 |

### C-08 Administer projects and people

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-25 | An authorised administrator grants and withdraws access per project; a person outside a project cannot open its reports or evidence. | M | A user removed from a project cannot list or open its reports; a user added can. | register 2, Administration | 2 |
| RQ-26 | An administrator creates, seeds and closes a project and assigns its templates, with no developer involved. | M | A new project is created, seeded with a chosen template and used for a report, and no code or file is edited to do it. | register 2, Administration and Template Centre; D-59 | 2 |
| RQ-27 | An administrator adds, disables and re-enables a person and resets a password, with no developer involved. | M | A new person signs in with the issued password; a disabled person is refused; a reset password works. | register 2, Administration | 2 |
| RQ-67 | A project closes to read-only: its reports, results and evidence stay retrievable, no new work is accepted, and an export of the record plus its evidence is available on request. | M | A closed project refuses a new report and a save; its existing reports still open with their evidence; an export produces the record and the evidence tree. | D-50 | 2 |

### C-09 Work without a reliable network

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-28 | A tablet holds its own copy of the assigned reports, saves results and evidence on the device first, and queues the changes for sync. | M | With the hub unreachable, a full item is completed on the tablet and the changes are queued. | register Pilot, F-015 | 3 |
| RQ-29 | The device shows whether work is offline, saved on the tablet, or synced to the hub, and warns before logout when work is waiting. | M | Each state is visible on screen; logging out with a queue shows the warning. | register Pilot, Access and F-015 | 3 |
| RQ-30 | Queued results and evidence sync in order when the network returns, keep the report, section, form and item they belong to, and leave the evidence tree unchanged. One sync runs at a time on a device, and a result is sent before its evidence. | M | After a reconnect, every queued item is present on the hub, every evidence file is at the same path the online flow would have used, and no two sync runs overlap. | register Pilot, F-015 | 3 |
| RQ-31 | Two devices editing the same item produce a resolved record, with the conflict shown to the engineer and nothing silently lost. | M | A conflicting edit is surfaced, both values are visible, and the accepted record matches what the engineer confirms. | register Pilot, F-015; pack R49 | 3 |
| RQ-32 | A device restores only the last verified engineer's work; one person's unsynced work never opens under another person's name. | M | After a restart, the device offers the last verified engineer's work only; a second person cannot open it. | register Pilot, Access | 3 |
| RQ-48 | Field work runs in a native mobile application on the tablet, not a browser page: executing a SAT, capturing site and SCADA evidence, working offline and syncing. | M | A full SAT is executed, captured and synced from the native app; no browser page is opened on the tablet for field work. | D-21 | 3 |
| RQ-50 | Evidence filenames keep the content-hash rule, so different files cannot overwrite each other and a retry of the same bytes gets the same name. An evidence upload carries a client-supplied idempotency key, so a retried upload is not stored twice. | M | Two devices upload different files to one item; both are kept under different names. A retried upload with the same key leaves one copy; the same key with different bytes is refused. | D-48 | 3 |
| RQ-52 | Work Offline and Auto Sync are separate settings the engineer can change; when Auto Sync is off the engineer runs Sync Now, and Work Offline pauses automatic sync. | M | Switching Work Offline off with Auto Sync on starts a sync; with Auto Sync off nothing sends until Sync Now; Work Offline pauses it. | register Pilot, F-015 R1.59, R1.62 | 3 |
| RQ-53 | The engineer chooses which projects or reports to take offline, sees download progress and a Ready for Offline Use mark, and gets the sections, forms, items, procedures and existing evidence; a failed download says why. | M | Two reports downloaded show Ready for Offline Use and open with their structure and existing evidence while the hub is unreachable; a failed download explains the failure. | register Pilot, F-015 R1.60 | 3 |
| RQ-54 | Reports, results and evidence stored on the tablet are encrypted, and one engineer's downloaded work and pending changes never open under another engineer. | M | The stored tablet data is not readable as plain files; a second engineer cannot open the first engineer's downloaded reports or queue. | register Pilot, F-015 R1.57 | 3 |
| RQ-55 | Sync status shows online or offline, the last successful sync, and the number of items waiting; incomplete uploads and unresolved conflicts stay visible. | M | Each value is readable in the menu without relying on colour; a pending item raises the waiting count; an unresolved conflict stays visible. | register Pilot, F-015 R1.58 | 3 |
| RQ-56 | A failed sync keeps the unconfirmed work, including across a restart, names the step that failed, retries temporary errors when Auto Sync is on, and offers a manual retry. | M | A connection drop mid-sync leaves the remaining work queued after a restart, names the failed step, and a retry completes it without duplicates. | register Pilot, F-015 R1.68 | 3 |
| RQ-57 | A sync conflict shows both versions with the engineer and time, stays visible until resolved, and the engineer chooses Keep Mine or Keep Server for the affected item only. | M | A conflict on one item shows both versions with names and times; choosing one applies to that item only and leaves other items unchanged. | register Pilot, F-015 R1.64 | 3 |
| RQ-59 | A disabled engineer's queued work is not accepted by the hub: it stays on the device, and an administrator can reassign it to another engineer. | M | Work queued by a person disabled before sync is refused on sync, remains on the device, and an administrator can move it to another engineer; nothing is deleted. | D-38 | 3 |
| RQ-60 | Each tablet is known to the hub: owner, label, first and last contact, and a revoked flag; the app identifies itself on its calls, so the hub can state how long a device has been away. | M | A registered tablet appears with its last contact time; a revoked tablet is refused on its next call; the hub reports the time since the last contact. | D-44 | 3 |
| RQ-61 | Offline access is valid for 7 days from the last sign-in with the hub; after that the device requires a sign-in before more work, and queued work is kept. | M | A device offline for 8 days cannot record more work until it signs in; work queued before expiry is still there afterwards. | D-44 | 3 |
| RQ-62 | Before uploading queued work, the device checks the report's template version and offers Sync Changes or Continue when it changed; an incompatible queued change is refused naming the affected fields and kept on the device. | M | A template change made while a device was offline produces the Sync / Continue choice at reconnect; a value for a removed column is refused naming the column and stays queued. | D-45 | 3 |
| RQ-63 | The app declares its version and the hub refuses a version older than the supported minimum with one error naming the minimum. | M | An older app is refused with the error naming the minimum; the previous version still works; after an update the same call succeeds. | D-47 | 3 |

### C-10 Extract data from source documents

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-33 | The tool reads a source SAT document in Excel, Word, PDF, scanned or diagram form and proposes the information it contains (test items, tags, descriptions, expected values, instructions) into the report for review. | M | A real source document produces a proposed set that covers the items an engineer would otherwise type, and a document in each named form is handled. | D-05, D-06 | 4 |
| RQ-34 | Nothing extracted reaches the record until the engineer confirms it, and what the engineer corrects is what is stored. | M | An unconfirmed extraction leaves the report unchanged; a correction is stored as corrected. | D-06 | 4 |
| RQ-35 | A document the tool cannot read produces no extraction and says why; it never guesses. | M | An unreadable or ambiguous document yields no items and a stated reason. | D-06 | 4 |
| RQ-36 | Extraction runs on source documents only, never on evidence photos or screenshots. | M | A capture or evidence file is not offered to the extraction path and cannot be selected for it. | D-05 | 4 |

### C-11 Publish and share

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-40 | A short progress summary or an authorised report link can be shared with a named person, and only that person can open it. | M | A shared link opens for the named person and is refused for another. | register 2, Share Progress | 7 |
| RQ-41 | Records and evidence can be hosted in the cloud, reachable with access control, with the site copy still working. | M | A report opened from the cloud matches the site copy; the site keeps working when the cloud is unreachable. | register 3, Publishing and Hosting; O-4 | 7 |
| RQ-42 | Site photos and screenshots can be uploaded to SharePoint. | S | A captured photo appears in the agreed SharePoint location. | register 3, Publishing and Hosting | 7 |
| RQ-51 | An engineer can share one selected test item's results and evidence through an approved channel, after seeing what will be shared; Cancel shares nothing; an unavailable channel says so. | M | Sharing one item prepares only that item's content; Cancel sends nothing; a blocked channel shows a clear message. | register Pilot, R1.44 | 7 |

### C-12 Capture from more control systems

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-37 | The same capture flow works on EcoStruxure Power Operation: a trigger brings the right screen and the capture attaches to its item. | M | On a real EPO station, a triggered screenshot matches the requested screen and attaches. | register 2 | 2 |
| RQ-38 | The capture tool supports further SCADA software without changing the hub contract. | S | A second SCADA product is captured through the same trigger and inbox contract. | register 3 | 6 |
| RQ-39 | The capture tool can record video, not only screenshots. | S | A tool-recorded video arrives in the inbox and attaches as SCADA evidence. | register Future | 6 |
| RQ-49 | A report exports a CSV of its SCADA-eligible items in the format agreed with the capture tool team, for file-based operation. | M | A report with two eligible items exports two rows with the agreed headers and order, the tool imports the file, and a report with no eligible items explains why there is no CSV. | register Pilot, R1.35; D-24 | 6 |

### Not scheduled

Capabilities the BA register marks as Future or that have no agreed release. They are not
dropped; they are uncommitted.

| ID | Requirement | Pri | Acceptance | Source | Release |
|---|---|---|---|---|---|
| RQ-43 | QA/QC inspections run in the same tool and the same records. | S | A QA/QC inspection record is created, executed and reported beside a SAT report. | register Future | not scheduled |
| RQ-44 | FAT forms run in the same tool and the same records. | S | A FAT record is created, executed and reported beside a SAT report. | register Future | not scheduled |
| RQ-45 | A dashboard shows progress and insight across projects. | S | Progress across projects is visible without opening each report. | register Future | not scheduled |
| RQ-46 | Site tests can be planned and scheduled. | S | A test is planned against a site date and appears in the plan. | register Future | not scheduled |
| RQ-47 | The same data and permissions are available from a browser on any computer. | S | A person works from a desktop browser with the same data and permissions as the tablet. | register Future | not scheduled |

## Non-functional targets

A number the user did not state is not invented here. Where a target is missing, it is an
open question in `PROJECT.md`.

| ID | Target | Value | Source |
|---|---|---|---|
| N-01 | Media limits | Image 20 MB (JPEG, PNG, HEIC); video 500 MB and 10 minutes (MP4, MOV); screenshot PNG up to 20 MB | pack R82 |
| N-02 | Latency and concurrency | p95 under 300 ms for the report list and the item screen at 2,000 active items; 10 concurrent engineers | pack R83 |
| N-03 | Retention | Nothing is physically deleted; removed records and evidence stay retrievable | pack R34 |
| N-04 | Session | A restart ends every session | pack R4 |
| N-05 | Offline sync | No data loss on reconnect; the time and data budget is `O-5` | open |
| N-06 | Availability | No target while the hub is a single site machine; the cloud target is `O-6` | open |
| N-07 | Security | Site-local, one role, no external exposure through release 6; the cloud changes the perimeter and is `O-7` | pack R3 |
| N-08 | Field device | Windows tablet (`D-26`); touch input and an on-screen keyboard; no supported model is named yet, so this is a target only once a model is agreed | D-26 |
| N-09 | Language | English only, in the app and in the report (`D-32`) | D-32 |
| N-10 | Device data at rest | Reports, results and evidence stored on the tablet are encrypted | register Pilot, F-015 R1.57 |
| N-11 | Personal data in evidence | The company privacy policy governs people in site photos; each file records who captured it and when; no face detection or biometric processing | D-41 |
| N-12 | Hub storage | A low-disk warning, and refusal of new evidence before the disk fills; the capacity target is owned by operations and stays open | D-51 |
| N-13 | Generation time | The report and bundle generation time is measured on the pilot report; the target for larger reports is set from that measurement, not invented here | D-52 |

## Trace check

- Requirements: 66. Scheduled: 61 in seven releases. Unscheduled with a reason: 5.
- `RQ-58` was withdrawn during drafting and left no trace; numbering continues at `RQ-59`.
- Every capability has at least one requirement. Every requirement sits in one release or
  in the unscheduled list.
- Release 1's 50 requirements stay in the master plan. This registry covers what release 1
  does not state.

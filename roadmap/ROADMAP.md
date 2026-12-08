---
system: SIT
title: Site Inspection Tool — release roadmap
slug: sit
status: draft
revision: 3
date: 2026-12-06
---

# Roadmap

Release order only. No dates, no effort, no cost, no headcount. The team that builds a
release sizes it.

| Release | Objective | Capabilities | Depends on |
|---|---|---|---|
| REL-1 | Prove the record on one real site | C-01, C-02, C-03, C-04, C-05, C-06, C-07 | none |
| REL-2 | Other sites and projects can start without a developer | C-01, C-02, C-03, C-08, C-12 (EPO only) | REL-1 |
| REL-3 | Work where the network is unreliable | C-09 | REL-1 |
| REL-4 | Fill the report from the source documents | C-10 | REL-1, REL-2 |
| REL-5 | Hand the report to the client system | C-07 | REL-1, REL-2 |
| REL-6 | Capture from more control systems | C-12 | REL-1 |
| REL-7 | Publish and share | C-11 | REL-3, REL-5 |

---

## REL-1 — Prove the record

**Objective** One real SAT is captured on a tablet at one site, and the report the client
accepts is produced from that record.

**Delivers** C-01, C-02, C-03, C-04, C-05, C-06, C-07; F-01, F-03, F-04.
**Depends on** None. This release is the base every other release stands on.

**Exit criteria**
- The master plan's five handoff proofs pass on a clean machine.
- One real SAT is executed on site, every form marked complete, the evidence tree complete.
- The generated report is accepted by the signer who accepts the paper record today.
- Engineer hours for that SAT are lower than the paper route, measured on the same site.
- Report generation time is measured on that report, and the target for larger reports is set
  from the measurement (`D-52`).

**Not in this release** No multi-project, no administration, no offline work, no AI, no ACC, no
sharing, no capture from systems other than the one in the pilot.

---

## REL-2 — Other sites and projects can start

**Objective** A second site and a second project run a SAT with no developer present, and
the BA adds projects, people and permissions without code.

**Delivers** C-01, C-02, C-03, C-08, C-12 (RQ-37 only); F-02, F-08.
**Depends on** REL-1.

**Exit criteria**
- An administrator creates a project, seeds it with a template, adds a person and grants
  access, with no developer involved and no file edited by hand.
- Project B gets its own layout; a report in B uses it while project A keeps its own.
- A draft report is deleted and leaves the active list; a report with results is archived,
  leaves the active list, and still opens with its results and evidence; an archived report
  can be unarchived back to the active list.
- A second site runs a full SAT unaided: no developer on site, no manual database work.
- An existing release 1 site is upgraded in place with its data intact, and the previous
  version stays recoverable until the new one is accepted there (`D-36`).
- The database and the evidence tree are backed up and restored on a clean machine, with
  the restored record matching the original (`D-37`).
- Engineer hours on that SAT are lower than the paper route.
- A project closes to read-only, its reports still open, no new work is accepted, and an
  export produces the record and its evidence (`RQ-67`).
- The hub warns before its disk is full and refuses new evidence rather than filling it
  (`N-12`).
- On a real EPO station, a trigger brings the requested screen and the capture attaches to
  its item.

**Not in this release** No cloud, no offline work, no AI, no ACC, no sharing, no SCADA system
other than EPO, no tool-side video and no CSV file operation. A template is still built in the
app; it is not generated from a document.

---

## REL-3 — Work where the network is unreliable

**Objective** A tablet keeps working when the hub is unreachable, and the record lands
complete when the network returns.

This release carries the riskiest assumption in the plan: that record and evidence can live
on the device and merge without loss. It goes early because every later feature that
touches results or evidence would otherwise be built twice.

It also carries a client migration. The pilot client is a browser page served by the hub;
offline-first requires a native mobile application on the tablet (`D-21`, `RQ-48`, `F-09`).
That is not a side effect of this release; it is most of it.

**Delivers** C-09; F-05, F-09.
**Depends on** REL-1.

**Exit criteria**
- A tablet works through a lost connection for a working session and saves on the device
  first, and the engineer chooses which reports to take offline, with a Ready for Offline
  Use mark.
- The device shows Offline, Saved on the tablet, and Synced to the hub as separate states,
  the last successful sync and the number of items waiting, and warns before logout when
  work is waiting.
- Tablet data is encrypted, and a second engineer cannot open the first engineer's
  downloaded reports or queue.
- After a reconnect, every queued result and every queued evidence file is on the hub, at
  the same path the online flow would have used, with no duplicate from a retry.
- A sync that fails mid-run keeps its remaining work after a restart, names the failed step
  and completes on retry.
- Two devices uploading to the same item keep both files, with no overwrite (`RQ-50`).
- A conflict shows both versions with engineer and time, and the engineer picks Keep Mine
  or Keep Server for that item only, with nothing silently lost.
- A device restores only the last verified engineer's work.
- A device offline for more than 7 days cannot record more work until it signs in with the
  hub, and the work it queued before that is still there afterwards.
- A revoked tablet is refused on its next call, and the hub shows how long it has been away.
- A template change made while the device was offline produces the Sync / Continue choice at
  reconnect, before anything is uploaded.
- An app older than the supported minimum is refused with the minimum named, and the
  previous version still works.
- A capture with almost no free space on the device is refused with the required amount
  named, and the queue is unchanged.
- One real SAT is executed this way and accepted.
- Every field step is done in the native app: no browser page is opened on the tablet to
  execute an item, capture evidence or sync.

**Not in this release** One site and one hub. No cloud consolidation, no multi-site merge, no ACC,
no AI. The browser client is retired at this release (`D-22`); REL-7's browser access, if it
ever runs, is a new desktop path and not a revival of the retired tablet client.

---

## REL-4 — Fill the report from the source documents

**Objective** An engineer starting a new project gets the test items, tags, descriptions,
expected values and instructions from the source SAT document, instead of typing them.

The input is the source document, in whatever form it arrives: Excel, Word, PDF, scanned
page or diagram. AI reads that document and proposes information for the engineer to accept
or correct (`D-05`, `D-06`). The template is not proposed, and evidence is never read.

**Delivers** C-10; F-06.
**Depends on** REL-1 for the structure and the item rows, REL-2 for per-project layouts.

**Exit criteria**
- One real source document family produces a proposed set that covers the items an
  engineer would otherwise type, and the family is not limited to Excel or Word.
- The engineer confirms or corrects; what is stored is what the engineer accepted.
- Correction time on that document is lower than typing the same items from scratch,
  measured on the same document.
- A document the tool cannot read produces nothing and states why.
- No evidence file can be sent to the extraction path.

**Not in this release** No template generation, no results written without confirmation, no
extraction from evidence. Which documents may leave the site is `O-7`.

---

## REL-5 — Hand the report to the client system

**Objective** One SAT produces one bundle that a person submits to ACC and ACC accepts,
and the archived record stays true after later template changes.

**Delivers** C-07.
**Depends on** REL-1 for the report and the evidence tree, REL-2 for archive and
retrieval.

**Exit criteria**
- A generated report shows the site photo and the SCADA screenshot beside its item.
- One report produces one bundle holding the document, the evidence tree and a manifest;
  every file the manifest names opens, including the video.
- The document shows photos and screenshots beside their items and carries no video.
- A person submits the bundle to ACC and ACC accepts it, and one submission from the app
  is accepted too.
- A template change after archive leaves the archived report and its bundle identical.
- An archived report is retrievable and matches the bundle that was submitted.
- A queued write to an archived or pinned report is refused, kept on the device, and
  accepted after an administrator unarchives the report.
- An upgrade from release 2 to this release keeps every archived report and its bundle
  identical (`D-36`).
- With one evidence file missing from the tree, generation names it and produces no bundle;
  restoring the file lets generation succeed (`RQ-65`).

**Not in this release** Publishing to the cloud and sharing links stay in REL-7. Bundle contents are
fixed by what ACC accepts, which is `O-8`.

---

## REL-6 — Capture from more control systems

**Objective** The same capture flow works on a further SCADA system beyond the pilot one, and
the capture tool can record video. EPO capture is in REL-2 (`RQ-37`).

**Delivers** C-12.
**Depends on** REL-1 for the trigger and inbox contracts.

**Exit criteria**
- A second SCADA product is captured through the same contracts, with no change to the hub
  contract.
- A tool-recorded video arrives through the inbox and attaches as SCADA evidence.
- A report exports a CSV in the agreed format and the tool imports it, for file-based operation.
- One real SAT is executed using the new source and accepted.

**Not in this release** No EPO capture (`RQ-37`, in REL-2). No new hub contract. The capture tool
stays owned outside this plan (A-3). There is no readiness contract (`D-33`): the engineer learns
of a problem by triggering and seeing the cause, and the manual paths stay available.

---

## REL-7 — Publish and share

**Objective** Records are reachable beyond the site machine, and progress can be shared
with a named person.

**Delivers** C-11; F-07.
**Depends on** REL-3 for the sync model, REL-5 for the archived record.

**Exit criteria**
- A report opened from the cloud matches the site copy, including evidence.
- A shared link or summary opens for the named person and is refused for anyone else.
- One test item is shared through the approved channel with that item's results and evidence
  only, and Cancel sends nothing.
- A captured photo appears in the agreed SharePoint location.
- The site keeps working when the cloud is unreachable, under the parity rule agreed in
  `O-4`.
- Hosted retention replaces the site backup: a restored cloud record matches the site
  record and its evidence (`D-37`).
- Engineer hours on a SAT run with the hosted record are not higher than on the site-only
  route.

**Not in this release** No multi-tenant hosting. No change to what the engineer does on site.

---

## Sequence Rationale

Order by value, dependency and risk. The release that proves the riskiest assumption goes
early, even when a later release looks more valuable.

REL-1 first because every other release stands on it, and because the record itself is the
one thing nobody has proved: one real SAT, accepted by the signer who accepts the paper.

REL-2 second because administration is what removes the developer from a second site, and
REL-4 and REL-5 both need per-project layouts and an archive before they mean anything.

REL-3 before REL-4 because it carries the riskiest assumption in the plan — that record and
evidence can live on the device and merge without loss — and it replaces the tablet client,
so every later feature that touches results or evidence would be built twice the other way
round.

REL-5 after REL-2 because a bundle needs an archived record to be built from.

REL-6 on its own track because it needs only REL-1's trigger and inbox contracts.

REL-7 last because it needs the sync model from REL-3 and the archived record from REL-5.

## Parallel tracks

REL-6 is a capture-tool track that can run beside REL-3 or REL-4.

REL-3 and REL-4 both touch the tablet client, and REL-3 replaces that client, so they must
not run at the same time. REL-5 and REL-7 must not run together, because both change how an
archived report is stored.

## Changelog

### Revision 3 — draft
Named the AI extraction path in REL-4. Affects REL-4.

### Revision 2 — draft
Moved EPO capture (`RQ-37`) from REL-6 to REL-2. C-12 now spans REL-2 and REL-6. Affects
REL-2, REL-6.

### Revision 1 — draft
First draft, complete. Seven releases, 66 requirements, 15 capabilities, 9 foundations, and
12 corrections found by auditing it against the master plan and the BA register. Sources:
the sealed master plan `v2.4`, the BA release register, and decisions `D-01` to `D-59`.
Not approved.

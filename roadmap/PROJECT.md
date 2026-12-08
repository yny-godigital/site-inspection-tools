---
system: SIT
title: Site Inspection Tool — project definition
status: draft
revision: 1
date: 2026-12-06
---

# Site Inspection Tool

One record of a site test, captured once, on the tablet, on site, and used to produce
the accepted report. SAT today, FAT and QA/QC later, on any project.

## Vision

The engineer stops working twice. A test is recorded in one place at the moment it is
performed; results, remarks, site photos and SCADA screens stay with the test item they
belong to; the report for the client is produced from that record, not retyped.

The same tool serves every site test the company runs, not one pilot: different projects,
different clients, different report layouts, different control systems.

## Who uses it

| User | What they do |
|---|---|
| Site engineer | Executes test items on a tablet, records results and remarks, takes site photos and videos |
| Control-room engineer | Runs the plant, captures SCADA screens, triggers a capture |
| Capture tool operator | Keeps the Windows capture tool running on the SCADA side |
| Administrator | Adds projects, people and permissions without a developer |
| Test lead / reviewer | Reads progress, shares a summary, archives a finished report |
| QA/QC inspector | Runs quality inspections in the same tool |
| Requester / BA | Owns the scope; says what a release must contain |
| Delivery acceptor | Chew — accepts each release on a real site record |

## What people do today

- A site acceptance test is recorded on paper forms, one per section or form.
- The engineer takes photos with a phone; they live on the device, outside any record.
- SCADA screens are photographed or screenshotted by hand at the control room.
- The report is assembled by hand from the paper forms and the loose files.
- The client receives the assembled report; the paper stays the record of the test.

Paper stays the fallback until a release is accepted on a real site.

## The application

- A hub on a site machine holds the records and the evidence.
- A tablet client is where the engineer works: a browser app on the pilot, a native mobile
  application once offline work exists (`D-21`, `D-22`).
- A Windows capture tool on the SCADA side takes screens and recordings, triggered from the app.
- Evidence sits in a folder tree a person can read and hand over.
- The report is generated from the record.

## In scope

- Recording a SAT: structure, results, remarks, evidence, status, progress, report.
- Reusing a report format across reports and projects.
- Capturing SCADA evidence by hand, from the browser, or by triggering the capture tool.
- Administration of projects, people and permissions.
- Working on a site where the network drops.
- Reading the source SAT documents to fill the report faster.
- Producing the output the client accepts, including the ACC bundle.
- Sharing progress and hosting records beyond the site machine.

## Out of scope

| Not doing | Reason |
|---|---|
| AI that writes results or values into the record without engineer confirmation | The record is an acceptance record; an unconfirmed value is a false one (`D-05`, `D-06`) |
| AI that designs or suggests the report template | Decided out of the AI capability (`D-05`) |
| AI that reads evidence photos or screenshots | Evidence is the proof, not the input (`D-05`) |
| Signature capture or e-signature | A signature line in the layout is all that is wanted |
| Instrument-list importer, standard-format file import | Items come from the builder, the seed, or the source document |
| Control of the plant, the HMI or the SCADA system | The tool records what happened; it does not command anything |
| Multi-tenant hosting for other companies | One company, its own projects |
| A paper-free replacement on day one at every site | Paper stays the fallback until a site accepts a release |
| Training material, first-line support and helpdesk | Internal to the company, handled outside this plan; one short user note ships per release (`D-40`) |
| Hardware buying, provisioning and management | Internal to the company, not a roadmap decision (`D-43`) |
| RQ-43, RQ-44 — QA/QC and FAT records (`C-13`) | The BA register marks it Future; a second record type with its own evidence and acceptance rules |
| RQ-45, RQ-46 — progress dashboard and test planning (`C-14`) | Needs several projects running, and changes what a report is: a plan before a record |
| RQ-47 — browser access (`C-15`) | A desktop browser path is separate work; the tablet client is retired at REL-3 (`D-22`), so this is not a revival of it |

## Success

- A release succeeds when one real site record is produced with fewer engineer hours than
  the paper route. A feature demo is not a result.
- Release 2 succeeds when a second site and a second project run a SAT with no developer
  present, and the BA can add a project, a person and a permission without code.
- The pilot succeeds when the signer who accepts the paper record today accepts the
  generated report.

## Refusals

What would make this a failure even if every feature worked:

- **The engineer works twice.** The tool becomes an extra step on top of the paper form,
  so the paper stays the real record.
- **It only works in the demo room.** Site IT, network segmentation or a blocked port
  keeps it off the real control room and the real tablet.
- **The record is not the record.** A value, a photo or a status cannot be retrieved later,
  or the generated report and the stored record disagree.
- **The AI is trusted more than the engineer.** An extracted value enters the record
  without a person accepting it.

## Binding constraints

| Constraint | Value |
|---|---|
| Team | Small: about two developers, with platform and engineering time part-time |
| Work in flight | One real site per release; a release does not start before the previous one is accepted on site |
| Network | Site intranet only; no internet at run time |
| Retention | Nothing is physically deleted; removed records and evidence stay retrievable |
| Acceptance | One signer per record, the same person who accepts the paper record today |
| Platform | The pilot platform and runtime are pinned in the release 1 master plan and are not re-decided here |
| Field device | A Windows tablet; the native client targets it (`D-26`) |
| Language | English only, in the app and in the report (`D-32`) |

## Assumptions

| ID | Assumption | Owner | Confirm by | If wrong |
|---|---|---|---|---|
| A-1 | The site intranet reaches the tablets and the control room on every site used for a release | site IT | before REL-2 starts | The tool cannot be used on that site; there is no offline fallback before REL-3 |
| A-2 | Each release can be accepted on one real SAT at one site | Chew | REL-1 | Releases need a bench test instead, and the work-removed measure is lost |
| A-3 | The capture tool is owned and maintained outside this plan | capture tool owner | REL-2 | The trigger path becomes this plan's work |
| A-4 | Source SAT documents arrive as Excel, Word, PDF, scans and diagrams, and vary by client | BA | REL-4 | The AI capability narrows to the formats that actually arrive |
| A-5 | A second project brings its own layout and template | BA | REL-2 | The template centre is only a copy feature |
| A-6 | ACC is the client system of record for the delivered report | BA / product owner | REL-5 | The output capability changes target; the bundle work is wasted |

## Open questions

| ID | Question | Owner | Needed by |
|---|---|---|---|
| O-1 | Who accepts delivery and who approves a scope change after the pilot seal — closed 2026-12-06: Chew | closed (`D-20`) | — |
| O-2 | Which sites and clients run releases 2 onward | requester | before release 2 starts |
| O-3 | Which sharing channel is permitted (consumer messaging gateways may be banned) | BA / product owner | before release 7 |
| O-4 | Whether the cloud copy is the master, the site copy is the master, or both must match | requester | before release 7 |
| O-5 | The offline sync time and data budget | platform | before release 3 starts |
| O-6 | The availability target once records are hosted in the cloud | platform | before release 7 |
| O-7 | Which documents may leave the site for AI processing, and which must stay local | requester / security | before release 4 starts |
| O-8 | The ACC project field mapping and who holds the service account | BA / product owner | before release 5 starts |
| O-9 | Whether the browser client is retired or kept beside the native tablet app — closed 2026-12-06: retired at release 3 | closed (`D-22`) | — |

`O-1` is closed: Chew accepts delivery and approves a scope change after the seal (`D-20`).
`O-9` is closed: the browser client is retired at release 3 (`D-22`).
## Where release 1 is defined

Release 1 is the sealed master plan, seven documents plus its validator, in
[`../REL-1/v2.4`](../REL-1/v2.4). Its 50 requirements and 36 work packages are the
requirement set for release 1 and are not restated here.

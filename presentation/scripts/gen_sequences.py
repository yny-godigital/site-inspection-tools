#!/usr/bin/env python3
"""Generate the S01-S14 sequence sources for the R1 rescope."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sources")

P = {
    "engineer": {"id": "engineer", "type": "external", "label": "Engineer", "sublabel": "on the site intranet", "icon": "person"},
    "client": {"id": "client", "type": "frontend", "label": "Browser app", "sublabel": "served by the Hub"},
    "api": {"id": "api", "type": "backend", "label": "Hub API", "sublabel": "one capability check"},
    "store": {"id": "store", "type": "database", "label": "Record store", "sublabel": "SQLite, WAL",
              "explanation": "Reports, templates and immutable versions, items, evidence metadata, inbox, activity, auth. All SQL sits behind one repository module."},
    "tree": {"id": "tree", "type": "database", "label": "Evidence tree", "sublabel": "filesystem",
             "explanation": "Human-readable folders per contracts/evidence-layout.md. The one writer is the evidence service; _Removed/ keeps removed bytes."},
    "tool": {"id": "tool", "type": "external", "label": "Capture tool", "sublabel": "tracked elsewhere", "icon": "external"},
    "inbox": {"id": "inbox", "type": "backend", "label": "Capture inbox", "sublabel": "token + idempotency"},
    "operator": {"id": "operator", "type": "external", "label": "Solution team", "sublabel": "setup operator", "icon": "person"},
}

def seq(idx, slug, title, subtitle, participants, msgs, segspecs, cards, payload_note=None):
    y0 = 170
    step = 28
    messages = []
    for i, m in enumerate(msgs):
        frm, to, label, variant = m[0], m[1], m[2], m[3]
        payload = m[4] if len(m) > 4 else None
        note = m[5] if len(m) > 5 else None
        d = {"id": f"m{i+1}", "from": frm, "to": to, "y": y0 + i * step, "label": label, "variant": variant}
        if payload:
            d["payload"] = {"contentType": "application/json", "sample": payload}
        if note:
            d["note"] = note
        messages.append(d)
    # activations: participant active from first message involving it minus 8 to last plus 8
    acts = []
    for p in participants:
        pid = P[p]["id"] if isinstance(p, str) else p["id"]
        ys = [m["y"] for m in messages if m["from"] == pid or m["to"] == pid]
        if not ys:
            continue
        ptype = P[p]["type"] if isinstance(p, str) else p["type"]
        acts.append({"participant": pid, "from": min(ys) - 8, "to": max(ys) + 8, "type": ptype})
    doc = {
        "schema_version": 1,
        "diagram_type": "sequence",
        "meta": {
            "title": f"S{idx}: {title}",
            "subtitle": subtitle,
            "locale": "en",
            "output": f"plan-2026-11-25-sat-poc-v1/presentation/s{idx:02d}-{slug}.html",
            "parentHref": "index.html",
            "quality_profile": "showcase",
        },
        "participants": [P[p] if isinstance(p, str) else p for p in participants],
        "segments": [{"label": lab, "from": messages[a]["y"] - 14, "to": messages[b]["y"] + 14} for lab, a, b in segspecs],
        "messages": messages,
        "activations": acts,
        "cards": cards,
    }
    path = os.path.join(OUT, f"s{idx:02d}-{slug}.sequence.json")
    with open(path, "w") as f:
        json.dump(doc, f, indent=2)
    print("wrote", path)

E = "engineer"; C = "client"; A = "api"; S = "store"; T = "tree"; TL = "tool"; I = "inbox"; OP = "operator"

# S1 sign in / out
seq(1, "sign-in", "sign in and sign out", "local accounts, one role, a restart ends every session",
    [E, C, A, S],
    [(E, C, "open the Hub address", "default"),
     (C, A, "POST /auth/login", "emphasis", {"username": "kai.xin", "password": "..."}),
     (A, S, "read user, verify argon2 hash", "default"),
     (S, A, "user row", "return"),
     (A, S, "insert session", "default"),
     (A, C, "200 + HttpOnly cookie", "return"),
     (A, C, "401 invalid_credentials", "return", None, "One error shape; no hint whether the account exists"),
     (E, C, "work, then Logout", "default"),
     (C, A, "POST /auth/logout", "default"),
     (A, S, "delete session row", "default"),
     (A, C, "204, cookie cleared", "return")],
    [("Sign in", 0, 5), ("Sign out", 6, 10)],
    [{"dot": "emerald", "title": "One check per route", "items": ["One engineer role, no admin UI", "The session is server side, so a restart ends every sign-in", "The capture tool never uses a session; it holds a bearer token"]},
     {"dot": "rose", "title": "What a failure looks like", "items": ["401 invalid_credentials in the one error shape", "No lockout machinery in R1"]}])

# S2 report list
seq(2, "report-list", "open the report list and resume", "R1.3, R1.4, R1.22: list, filters, status and progress",
    [E, C, A, S],
    [(E, C, "open SAT Report List", "default"),
     (C, A, "GET /reports", "emphasis"),
     (A, S, "reports with derived status and progress", "default"),
     (S, A, "rows + counts", "return"),
     (A, C, "200 list", "return", None, "Project Code, SAT Report Code, Description, Status, Progress"),
     (E, C, "filter by Status = In progress", "default"),
     (C, A, "GET /reports?status=In+progress", "default"),
     (A, C, "200 filtered", "return"),
     (E, C, "Clear Filters", "default"),
     (C, A, "GET /reports", "default"),
     (A, C, "200 full list", "return"),
     (E, C, "open a report", "emphasis"),
     (C, A, "GET /reports/{id}", "emphasis"),
     (A, C, "details + sections + progress", "return")],
    [("List", 0, 4), ("Filter", 5, 9), ("Resume", 10, 13)],
    [{"dot": "cyan", "title": "Status is derived", "items": ["Not started, In progress, Ready to complete, Complete", "Progress counts Ready or Complete items", "No stored status column to drift out of date"]},
     {"dot": "amber", "title": "Filters", "items": ["Project Code, SAT Report Code, Description, Status", "Active filters are shown; Clear Filters restores the list"]}])

# S3 create report
seq(3, "create-report", "create a SAT report", "R1.5-R1.9: info, template select, cancel; creation follows Save Configuration",
    [E, C, A, S],
    [(E, C, "Create SAT", "default"),
     (C, A, "GET /templates", "default"),
     (A, C, "saved templates", "return"),
     (E, C, "enter Project Code, SAT Report Code, Description; pick a template or empty", "default"),
     (E, C, "proceed to Schema Configuration", "default"),
     (E, C, "Cancel before Save Configuration", "default"),
     (C, A, "no call", "dashed", None, "Cancel closes the screen and creates nothing")],
    [("Templates", 0, 1), ("Create", 2, 4), ("Cancel", 5, 6)],
    [{"dot": "cyan", "title": "Creation inputs", "items": ["Project Code, SAT Report Code, Description, template choice", "Empty structure is a valid choice; the builder opens blank", "Entered values are retained when the engineer moves to configuration and back", "The report row is created after Save Configuration"]},
     {"dot": "rose", "title": "Validation", "items": ["Mandatory fields are checked client- and server-side", "A duplicate code is refused with 409 when the report is created; the field stays editable"]}])

# S4 build schema
seq(4, "build-schema", "build the schema", "R1.8, R1.10-R1.17: sections, narrative, fields, forms, headers, columns, remarks, evidence, signature, page orientation",
    [E, C, A, S],
    [(E, C, "open Schema Configuration", "default"),
     (C, A, "GET /templates/{id}", "default"),
     (A, C, "payload v1", "return"),
     (E, C, "add, modify, remove, sequence sections and forms", "default"),
     (E, C, "configure narrative, headers, columns, evidence, orientation", "default"),
     (E, C, "preview the structure", "emphasis"),
     (C, A, "POST /templates/preview", "emphasis", {"payload": "..."}),
     (A, C, "computed structure", "return"),
     (E, C, "keep editing or proceed", "default")],
    [("Load", 0, 2), ("Build", 3, 4), ("Preview", 5, 8)],
    [{"dot": "cyan", "title": "What the payload holds", "items": ["Sections with number, name, sequence, fields, narrative", "Page setup: portrait default, landscape override per section or form", "Forms with headers, columns, remarks, evidence rules, signature placeholder, sub-forms", "Data types: text, number, date, boolean, select", "Pending changes stay client-side until Save Configuration", "Removals with children list the affected configurations first"]},
     {"dot": "amber", "title": "Rules the builder enforces", "items": ["Removals with children show the affected configurations first", "column_id is opaque and stable; it is never renumbered", "Evidence rules bind to the whole form or to individual items, per type"]}])

# S5 generate/save/modify
seq(5, "save-template", "generate, save the template, modify with impact", "R1.18-R1.20, R1.34: immutable versions, impact preview, soft-deactivate",
    [E, C, A, S, T],
    [(E, C, "Save Configuration", "emphasis"),
     (C, A, "POST /templates", "emphasis", {"name": "...", "payload": "..."}),
     (A, S, "validate payload against template.schema.json", "default"),
     (A, S, "insert immutable template_version", "default"),
     (A, C, "201 template_id, version 1", "return"),
     (C, A, "POST /reports", "emphasis", {"project_id": "prj_...", "code": "SAT-2026-002", "description": "...", "template_id": "tpl_..."}),
     (A, S, "insert report; link the version", "default"),
     (A, C, "201 report_id", "return"),
     (E, C, "open the report details", "default"),
     (C, A, "GET /reports/{id}", "default"),
     (A, C, "details + generated structure", "return"),
     (E, C, "later: Modify Template", "default"),
     (E, C, "edit payload; request the impact", "default"),
     (C, A, "POST /reports/{id}/template/impact", "emphasis"),
     (A, C, "removed columns, deactivated items, affected items, evidence to move", "return"),
     (E, C, "confirm destructive changes", "default"),
     (C, A, "POST /reports/{id}/template/apply", "emphasis", {"base_version": 1, "payload": "..."}),
     (A, S, "new version; soft-deactivate columns; deactivate items under removed sub-forms", "default"),
     (A, T, "move deactivated item folders to _Removed/", "default", None, "Values and rows are kept; nothing is deleted"),
     (A, C, "200 template_version 2", "return")],
    [("Save", 0, 4), ("Create report", 5, 10), ("Modify with impact", 11, 19)],
    [{"dot": "cyan", "title": "Versions", "items": ["Every Save Configuration creates a new immutable template_version", "The report follows the latest version; pinning is R2", "Apply sends base_version; a stale base returns 409 config_changed"]},
     {"dot": "rose", "title": "Destructive changes", "items": ["The impact dry-run names removed columns, deactivated items, affected items and evidence folders", "Confirmation is required before apply", "Deactivated item evidence moves under <Form>/_Removed/<ItemNo>_<Tag>/", "Items are report rows; template apply never removes rows directly"]}])

# S6 item rows
seq(6, "item-rows", "configure test-item rows", "R1.21: add, modify, remove, sequence; stable ids; pre-fill flags",
    [E, C, A, S],
    [(E, C, "Modify Items Rows on a form", "default"),
     (C, A, "GET /forms/{formId}", "default"),
     (A, C, "columns + items", "return"),
     (E, C, "add items", "default"),
     (C, A, "POST /forms/{formId}/items", "emphasis", {"items": [{"tag": "TT-103", "name": "..."}]}),
     (A, S, "insert items with stable ids", "default"),
     (A, C, "201 item_ids", "return"),
     (E, C, "remove an item with saved values", "default"),
     (C, A, "confirmation lists saved results and evidence", "return"),
     (C, A, "DELETE /items/{itemId}", "emphasis"),
     (A, S, "mark inactive with actor and time", "default"),
     (A, C, "200", "return")],
    [("Open", 0, 2), ("Add", 3, 6), ("Remove", 7, 11)],
    [{"dot": "cyan", "title": "Stable identity", "items": ["Each item keeps a stable unique id across edits and reloads", "Sequence is configurable; missing pre-filled values are flagged", "New rows get their evidence areas from the form's rules"]},
     {"dot": "amber", "title": "Soft delete", "items": ["Deleted items vanish from lists, searches and progress", "Their values and evidence rows stay in the database", "Removing an item moves its evidence folder to _Removed/"]}])

# S7 execute + save
seq(7, "execute-save", "execute: navigate and save results", "R1.22-R1.26, R1.30: navigation, validation, independent save and merge",
    [E, C, A, S],
    [(E, C, "open report, section, form, item", "default"),
     (C, A, "GET /items/{itemId}", "emphasis"),
     (A, C, "item: source info, columns, values, evidence, revision", "return"),
     (E, C, "enter readings and remarks", "default"),
     (C, A, "PUT /items/{itemId}/values", "emphasis", {"expected_revision": 3, "values": {"col_reading": 4.2, "col_result": "Pass"}, "remarks": "..."}),
     (A, S, "validate types and permitted values", "default"),
     (A, C, "422 validation_error + column_ids", "return", None, "nothing stored"),
     (A, S, "save values + revision++ + activity row", "default"),
     (A, C, "200 revision 4, status In progress", "return", None, "Evidence untouched by a values-only save"),
     (E, C, "Next item", "default", None, "List position and search state are retained")],
    [("Navigate", 0, 2), ("Save", 3, 9)],
    [{"dot": "cyan", "title": "Independent save and merge", "items": ["Results, remarks and evidence save separately and merge", "A failed save retains the previously saved state and retries", "Every save records the engineer and the update time"]},
     {"dot": "rose", "title": "No lease", "items": ["Two engineers may hold the same item", "A stale expected_revision returns 409 revision_conflict with the current revision", "The client reloads, shows both versions, and the engineer re-applies"]}])

# S8 site evidence
seq(8, "site-evidence", "site evidence: upload, place, remove", "R1.27, R1.29: multiple files, preview, tree naming, soft remove",
    [E, C, A, T],
    [(E, C, "Camera or Upload in the Site area", "default"),
     (E, C, "preview, then OK", "default", None, "Cancel discards the pending capture only"),
     (C, A, "POST /evidence (multipart)", "emphasis", {"kind": "site", "scope": "item", "item_id": "itm_..."}),
     (A, T, "create folders, write bytes, keep sha256", "default"),
     (A, C, "201 evidence_id, path, filename", "return", None, "S03-F3.2-012_PT-101_SITE_20261202-143000_a1b2c3d4.jpg"),
     (E, C, "upload a second photo", "default"),
     (C, A, "POST /evidence", "default"),
     (A, T, "reuse the folder", "default"),
     (A, C, "201 second file", "return"),
     (E, C, "remove one file", "default"),
     (C, A, "DELETE /evidence/{id}", "emphasis"),
     (A, T, "move bytes to the nearest _Removed/", "default"),
     (A, C, "200, row marked removed", "return")],
    [("Capture", 0, 4), ("Multiple", 5, 8), ("Remove", 9, 12)],
    [{"dot": "cyan", "title": "The tree is the archive", "items": ["<Project>/<Report>/<Section>_<Name>/<Form>_<Name>/<Item>_<Tag>/Site/", "The S...-F...-item prefix makes filenames globally unique", "The 8-char hash stops overwrites; metadata lives in the row"]},
     {"dot": "rose", "title": "Removal", "items": ["Bytes move to _Removed/, never deleted", "The other files and their metadata are untouched", "Evidence can be saved without any test results"]}])

# S9 inbox
seq(9, "inbox", "SCADA capture: record in the app, trigger the tool, or attach from the inbox", "R1.28, R70, R84: Start/Stop recording, trigger, multipart, idempotency, attach",
    [E, C, A, T, TL, I, S],
    [(E, C, "Capture Screenshot in the SCADA area", "default"),
     (C, A, "POST /evidence (multipart)", "default", {"kind": "scada", "scope": "item", "item_id": "itm_..."}),
     (A, T, "write screenshot, keep sha256", "default"),
     (A, C, "201 evidence_id", "return"),
     (E, C, "Start Recording in the SCADA area", "default"),
     (E, C, "Stop Recording; preview; OK", "default"),
     (C, A, "POST /evidence (multipart)", "emphasis", {"kind": "scada", "scope": "item", "item_id": "itm_..."}),
     (A, T, "write recording, keep sha256", "default"),
     (A, C, "201 evidence_id", "return"),
     (E, C, "Trigger Screenshot via the capture tool", "default"),
     (C, A, "POST /capture-requests", "emphasis", {"capture_kind": "screenshot", "scope": "item", "item_id": "itm_..."}),
     (A, S, "request row, state sent/recording", "default"),
     (A, TL, "POST /capture/requests", "emphasis", {"request_id": "crq_...", "capture_kind": "screenshot", "requested_at": "..."}),
     (TL, A, "202 accepted", "return"),
     (E, C, "recording: Start, then Stop, same request_id", "default"),
     (TL, I, "POST /inbox/capture (multipart)", "emphasis", {"capture_type": "screenshot", "captured_at": "...", "request_id": "crq_...", "Idempotency-Key": "..."}),
     (I, S, "inbox row + staging file; request_id set", "default"),
     (I, TL, "201 inbox_id", "return", None, "Same key twice returns the same id; different bytes returns 409"),
     (E, C, "open the inbox panel", "default"),
     (C, A, "GET /inbox", "default"),
     (A, S, "unconsumed items", "default"),
     (A, C, "list with capture type, time, window title, request id", "return"),
     (E, C, "attach to an item", "emphasis"),
     (C, A, "POST /inbox/{id}/attach", "emphasis", {"kind": "scada", "scope": "item", "item_id": "itm_..."}),
     (A, T, "move the file into the evidence tree", "default"),
     (A, S, "evidence row; inbox item consumed", "default"),
     (A, C, "201 evidence_id", "return")],
    [("Screenshot", 0, 3), ("Record", 4, 8), ("Trigger", 9, 14), ("Tool posts", 15, 17), ("Inbox list", 18, 21), ("Attach", 22, 26)],
    [{"dot": "rose", "title": "In-tool capture", "items": ["Capture Screenshot takes a still of the selected screen or window", "Start/Stop records the selected screen or window", "Preview and OK/Cancel before upload", "Browser capture needs a secure context; upload and the inbox remain"]},
     {"dot": "cyan", "title": "Triggered capture", "items": ["The Hub triggers the tool; the tool posts the result to the inbox", "request_id links the file to its request; attach stays manual", "No auto-trigger, polling, retry or expiry; the 10-minute cap bounds a recording", "Failure surfaces as 502 capture_tool_unavailable"]},
     {"dot": "amber", "title": "Contract", "items": ["Bearer token stored hashed; never logged", "Idempotency-Key makes retries safe", "Discard keeps the bytes in _Discarded/"]}])

# S10 form completion
seq(10, "form-complete", "form completion: Ready to complete, Complete, reopen", "the state model: computed Ready, explicit Complete, edit reopens",
    [E, C, A, S],
    [(E, C, "open a form", "default"),
     (C, A, "GET /forms/{formId}", "default"),
     (A, C, "items with statuses; form Ready to complete", "return", None, "Every active item Ready makes the offer appear"),
     (E, C, "Mark Complete", "emphasis"),
     (C, A, "POST /forms/{formId}/complete", "emphasis"),
     (A, S, "re-check the gate", "default"),
     (A, C, "409 not_ready + blocking_items", "return", None, "The gate is server-side; the client cannot bypass it"),
     (A, S, "set Complete + activity row", "default"),
     (A, C, "200 Complete", "return"),
     (E, C, "edit an item afterwards", "default"),
     (C, A, "PUT /items/{itemId}/values", "default"),
     (A, S, "save + reopen the form in the same transaction", "default"),
     (A, C, "200 form_reopened: true", "return")],
    [("Open", 0, 2), ("Complete", 3, 8), ("Reopen", 9, 12)],
    [{"dot": "cyan", "title": "Who decides what", "items": ["Item Ready is computed; form Complete is an engineer act", "The gate re-checks at the moment of completion", "Progress counts Ready or Complete items"]},
     {"dot": "rose", "title": "Reopen", "items": ["Any values save or evidence change reopens the form", "Items leave Complete and recompute to Ready or In progress", "The report status follows the forms"]},
     {"dot": "amber", "title": "R2 seam", "items": ["The machine stops at Complete; seal and edition add states without a rewrite"]}])

# S11 docx
seq(11, "docx", "generate the A4 docx and download", "on demand, streamed, never stored",
    [E, C, A, S],
    [(E, C, "Generate Report on the details screen", "emphasis"),
     (C, A, "GET /reports/{id}/docx", "emphasis"),
     (A, S, "latest template_version + saved data + active items", "default"),
     (A, C, "200 docx stream", "return", None, "Content-Disposition: <ProjectCode>_<SATReportCode>_<yyyyMMdd-HHmm>.docx"),
     (E, C, "open and review", "default", None, "Sections with narrative; forms with headers, columns, rows, remarks; evidence filenames per item; signature lines")],
    [("Generate", 0, 4)],
    [{"dot": "cyan", "title": "Content", "items": ["Every active form appears; soft-deleted content is excluded", "Evidence column lists active filenames per item", "Portrait by default; landscape per section or form when configured"]},
     {"dot": "amber", "title": "Not stored", "items": ["Generated on demand and streamed", "No docx artefact in the evidence store", "The engineer bundles the evidence files by hand"]},
     {"dot": "rose", "title": "Why no images", "items": ["Embedding re-introduces size and layout problems", "The tree is the archive; filenames are the join"]},
     {"dot": "emerald", "title": "Fidelity", "items": ["Table headers repeat per page; rows stay whole", "Byte-identical golden tests are unreliable with Office zip timestamps; normalise before comparison"]}])

# S12 template change while working
seq(12, "template-change", "template change while working", "R1.33: detect, sync or continue, compatibility at save",
    [E, C, A, S],
    [(C, A, "GET /reports/{id}/version (poller)", "default"),
     (A, C, "template_version 2, config_changed_at", "return"),
     (A, C, "notify: the change affects the current form", "emphasis"),
     (E, C, "choose Continue Current Test", "default"),
     (A, C, "banner stays visible", "return"),
     (E, C, "Save against the removed column", "default"),
     (C, A, "PUT /items/{itemId}/values", "default"),
     (A, S, "compatibility check against the latest structure", "default"),
     (A, C, "409 incompatible_save + columns", "return", None, "Nothing is overwritten or discarded"),
     (E, C, "choose Sync Changes Now", "default"),
     (C, A, "confirm: unsaved information will be discarded", "default"),
     (C, A, "reload the affected screen", "default"),
     (A, C, "latest structure", "return")],
    [("Detect", 0, 2), ("Continue", 3, 8), ("Sync", 9, 12)],
    [{"dot": "cyan", "title": "The choice", "items": ["Sync Changes Now discards unsaved information, only after confirmation", "Continue Current Test keeps working with a visible banner", "Unsaved information is never auto-overwritten"]},
     {"dot": "rose", "title": "At save time", "items": ["Compatible information saves before the refresh", "Incompatible information is refused, naming the affected columns, items or evidence", "A superseded form returns 409 config_changed and offers the choice"]},
     {"dot": "amber", "title": "Detection", "items": ["The client polls the cheap version route", "Notification is scoped to what changed"]}])

# S13 revision conflict
seq(13, "revision-conflict", "two engineers, one item: revision conflict and merge", "R1.30.9-12: no claim, no lease, no lost update",
    [E, C, A, S],
    [(E, C, "A and B load the same item", "default"),
     (C, A, "GET /items/{itemId} (x2)", "default"),
     (A, C, "revision 3 to both", "return"),
     (E, C, "A saves", "default"),
     (C, A, "PUT /items/{itemId}/values", "emphasis", {"expected_revision": 3}),
     (A, S, "revision 3 -> 4", "default"),
     (A, C, "200 revision 4 to A", "return"),
     (E, C, "B saves at the old revision", "default"),
     (C, A, "PUT /items/{itemId}/values", "emphasis", {"expected_revision": 3}),
     (A, C, "409 revision_conflict + current 4", "return", None, "B's data is preserved on screen, nothing overwritten"),
     (E, C, "B reloads, merges, saves again", "default"),
     (C, A, "PUT /items/{itemId}/values", "emphasis", {"expected_revision": 4}),
     (A, C, "200 revision 5", "return")],
    [("Shared item", 0, 2), ("A saves", 3, 6), ("Conflict", 7, 9), ("Merge", 10, 12)],
    [{"dot": "cyan", "title": "Why no lease", "items": ["The WBS has no claim feature; engineers share contribution", "A lease would block the second engineer for no benefit", "The revision check is the whole concurrency story"]},
     {"dot": "rose", "title": "The refusal carries the fix", "items": ["409 names the current revision", "The client reloads and shows both versions", "The engineer re-applies and saves; neither party's data is lost"]},
     {"dot": "amber", "title": "Independent saves", "items": ["Results-only and evidence-only saves preserve each other", "Capture times and metadata survive updates"]}])

# S14 setup
seq(14, "setup", "install, accounts and tokens (inbox and capture tool)", "WP-1.1.6: migrate, seed, issue, fixture",
    [OP, A, S],
    [(OP, A, "run the setup command", "emphasis"),
     (A, S, "run migrations on an empty database", "default"),
     (A, S, "seed one project, engineer accounts", "default"),
     (A, S, "issue the inbox bearer token (stored hashed)", "default"),
     (A, S, "store the tool base URL and the tool-issued trigger token (never logged)", "default"),
     (A, S, "load the pilot sample template and one sample report with items", "default"),
     (A, OP, "setup report: accounts + tokens", "return"),
     (OP, A, "run setup again", "default"),
     (A, OP, "idempotent: one project, same accounts, same fixture", "return")],
    [("Setup", 0, 6), ("Idempotency", 7, 8)],
    [{"dot": "cyan", "title": "What setup seeds", "items": ["One project row (the schema is ready for more)", "Local engineer accounts; the inbox token for the tool", "The capture-tool base URL and the tool-issued trigger token, stored and never logged", "The pilot sample template and one sample report with items"]},
     {"dot": "amber", "title": "Install", "items": ["Minimal install/run package; no backup or restore command", "Runs on a clean Windows machine with no internet", "The docx follows the latest template version, so seeding is enough"]}])

print("done")

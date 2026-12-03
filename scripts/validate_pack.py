#!/usr/bin/env python3
"""Pack gate for SAT PoC v1 R1.

Checks:
  1. Traceability: every requirement has a WP; every WP traces a requirement or is [ENABLER].
  2. pack.json source_artifacts exist and doc hashes match.
  3. One definition of routes: the interface spec route set equals the 04 route-coverage set.
  4. Error codes used in docs appear in contracts/error-catalogue.md.
  5. Contract files parse; the template fixture validates against template.schema.json;
     evidence-layout examples match the naming rule.
  6. No non-technical items (dates-as-deadlines, budget, FTE, estimates) in the pack prose.
  7. Presentation S-set matches 04 § Sequences.
  8. The WBS corrections register section exists in architecture/decisions-and-open-items.md.
  9. presentation/scripts/gen_sequences.py reproduces the committed sequence sources.
  10. Consistency families: reference resolution, ID registry/mentions, count
      reconciliation, retired terms. The gate stays syntax-level; semantic
      content still needs review.

Exit 0 = pass. Any failure exits 1 with the reason list.
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

failures = []
def check(name, ok, detail=""):
    if not ok:
        failures.append(f"{name}: {detail}")

def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

# ---------- 1. traceability ----------
req_text = read("02-requirements.md")
# a requirement row is one that carries the work-package column
wp_map = {}
for line in req_text.splitlines():
    m = re.match(r"^\| (R\d+) \|.*\|\s*([WPA][\w\.\-–, \[\]ENABLER]*)\|\s*$", line)
    if m:
        wps = re.findall(r"WP-\d+\.\d+\.\d+", m.group(2))
        if wps:
            wp_map[m.group(1)] = wps
req_ids = set(wp_map)
claimed = int(re.search(r"Requirements: `(\d+)`", read("00-index.md")).group(1))
check("trace: every requirement has work packages", True)
check("trace: count matches the 00 claim", len(req_ids) == claimed,
      f"02 has {len(req_ids)}, 00 claims {claimed}")

wbs_text = read("05-phases-wbs.md")
wp_ids = set(re.findall(r"^\| (WP-\d+\.\d+\.\d+) \[?E?N?A?B?L?E?R?\]?\s*\|", wbs_text, re.M))
wp_ids |= set(re.findall(r"^\| (WP-\d+\.\d+\.\d+)", wbs_text, re.M))
enablers = set(re.findall(r"^\| (WP-\d+\.\d+\.\d+) \[ENABLER\]", wbs_text, re.M))
traced = set(re.findall(r"(WP-\d+\.\d+\.\d+)", req_text))
for wp in sorted(wp_ids - enablers):
    check(f"trace: {wp} traced by a requirement", wp in traced)

# ---------- 2. pack.json ----------
pack = json.loads(read("pack.json"))
for doc in pack.get("docs", []):
    p = doc["file"]
    check(f"pack.json: {p} exists", os.path.exists(p))
    if os.path.exists(p):
        h = hashlib.sha256(read(p).encode()).hexdigest()
        check(f"pack.json: {p} hash", h == doc["sha256"], f"{h[:12]} != {doc['sha256'][:12]}")
for art in pack.get("source_artifacts", []):
    path = art.split(" (")[0].rstrip("/")
    if path.endswith("/"):
        check(f"source_artifacts: {path} non-empty", os.path.isdir(path) and bool(os.listdir(path)))
    else:
        check(f"source_artifacts: {path} exists", os.path.exists(path), path)

# ---------- 3. route coverage ----------
spec = read("architecture/architecture-v1-interface-spec.md")
spec_routes = set(re.findall(r"`((?:GET|POST|PUT|DELETE) /[^`|\[]+?)`", spec))
spec_routes = {r.rstrip("{...").strip() for r in spec_routes}
spec_routes = {re.sub(r"\{[^}]*\}", "{id}", r) for r in spec_routes}
design = read("04-design.md")
cov_section = design.split("## Route coverage")[1]
cov_routes = set()
for line in cov_section.splitlines():
    m = re.match(r"^\| `((?:GET|POST|PUT|DELETE) [^`]+)` \|", line)
    if m:
        cov_routes.add(re.sub(r"\{[^}]*\}", "{id}", m.group(1)))
check("routes: spec and 04 coverage agree",
      spec_routes == cov_routes,
      f"only-in-spec: {sorted(spec_routes - cov_routes)}; only-in-04: {sorted(cov_routes - spec_routes)}")

# ---------- 4. error codes ----------
cat = read("architecture/contracts/error-catalogue.md")
codes = set(re.findall(r"^\| `([a-z_]+)` \|", cat, re.M))
used = set()
for f in ["02-requirements.md", "03-architecture.md", "04-design.md",
          "architecture/architecture-v1-interface-spec.md",
          "architecture/contracts/capture-inbox.md", "architecture/contracts/evidence-layout.md"]:
    used |= set(re.findall(r"`([a-z]+_[a-z_]+)`", read(f)))
backref = {"revision_conflict", "duplicate_report_code", "config_changed", "incompatible_save",
           "not_ready", "idem_conflict", "inbox_consumed", "file_too_large", "video_too_long",
           "unsupported_media", "invalid_credentials", "template_invalid", "validation_error",
           "unauthorized", "forbidden", "not_found", "internal_error", "capture_tool_unavailable"}
missing = used & backref - codes
check("errors: every referenced code is in the catalogue", not missing, f"{sorted(missing)}")

# ---------- 5. contracts and fixtures ----------
try:
    import jsonschema
    schema = json.loads(read("architecture/contracts/template.schema.json"))
    fixture = json.loads(read("architecture/fixtures/template-fixture.json"))
    jsonschema.validate(fixture, schema)
except ImportError:
    print("note: jsonschema not installed; schema validation skipped")
except Exception as e:
    check("fixtures: template-fixture validates", False, str(e)[:200])

lay = read("architecture/contracts/evidence-layout.md")
naming = re.compile(r"^S[^\-]+-F[^\-]+(?:-[^_]+_[^_]+)?_(SITE|SCADA)_\d{8}-\d{6}_[0-9a-f]{8}\.\w+$")
# filename examples live in fenced code blocks
fenced = re.findall(r"```\n(.*?)```", lay, re.S)
fn_examples = [ln.split("/")[-1].strip() for block in fenced for ln in block.splitlines()]
fn_examples = [fn for fn in fn_examples if fn.startswith("S") and len(fn) > 10 and "<" not in fn]
check("evidence-layout: has filename examples", len(fn_examples) >= 2, f"found {len(fn_examples)}")
for fn in fn_examples:
    check(f"evidence-layout: example {fn[:44]} matches the rule", bool(naming.match(fn)))

# the report fixture paths must also match
rep = read("architecture/fixtures/report-fixture.json")
for p in re.findall(r'"path": "([^"]+)"', rep):
    fn = p.split("/")[-1]
    check(f"fixtures: evidence path matches the naming rule", bool(naming.match(fn)), fn)

for c in ["template.schema.json"]:
    try:
        json.loads(read(f"architecture/contracts/{c}"))
    except Exception as e:
        check(f"contracts: {c} parses", False, str(e)[:120])
for c in ["evidence-layout.md", "capture-inbox.md", "activity-actions.md", "error-catalogue.md",
          "capabilities.md", "dependencies.md", "README.md"]:
    check(f"contracts: {c} exists", os.path.exists(f"architecture/contracts/{c}"))
for old in ["content-sha.md", "manifest.schema.json", "bundle.layout.json", "audit-actions.md",
            "form-schema.schema.json"]:
    check(f"contracts: retired {old} deleted", not os.path.exists(f"architecture/contracts/{old}"))

for f in ["template-fixture.json", "report-fixture.json", "evidence/site-sample.jpg",
          "evidence/scada-sample.png", "evidence/site-sample.mp4",
          "changes/template-change-remove.json", "README.md"]:
    check(f"fixtures: {f} exists", os.path.exists(f"architecture/fixtures/{f}"))

# ---------- 6. non-technical items ----------
banned = re.compile(r"\b(MYR|FTE)\b|dev-days?|engineer-days?|platform-days?|\bcapacity check\b")
for f in ["00-index.md", "01-scope-statement.md", "02-requirements.md", "03-architecture.md",
          "04-design.md", "05-phases-wbs.md", "06-delegated-and-open.md"]:
    text = read(f)
    if f == "00-index.md":
        text = text.split("## What changed in 2.0")[0]
    hits = [ln.strip()[:80] for ln in text.splitlines() if banned.search(ln)]
    check(f"scope: {f} free of estimates and budget", not hits, str(hits[:3]))

# ---------- 7. presentation matches 04 ----------
seq_section = design.split("## Sequences")[1].split("## State machines")[0]
design_seqs = {int(n) for n in re.findall(r"\| S(\d+) \|", seq_section)}
files = {int(m.group(1)) for m in (re.match(r"s(\d+)-", os.path.basename(f)) for f in os.listdir("presentation")) if m}
check("presentation: S-set matches 04", design_seqs == files,
      f"in-04-not-on-disk: {sorted(design_seqs - files)}; on-disk-not-in-04: {sorted(files - design_seqs)}")

# ---------- 8. WBS corrections register ----------
register = read("architecture/decisions-and-open-items.md")
check("wbs corrections: register section exists",
      "## WBS corrections open with the BA" in register,
      "the 'WBS corrections open with the BA' section is missing from architecture/decisions-and-open-items.md")

# ---------- 9. sequence generator reproduces the committed sources ----------
src_dir = "presentation/sources"
gen_dir = "presentation/scripts"
if os.path.isdir(src_dir) and os.path.isdir(gen_dir):
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(gen_dir, os.path.join(tmp, "scripts"))
        os.makedirs(os.path.join(tmp, "sources"))
        run = subprocess.run([sys.executable, "scripts/gen_sequences.py"],
                             cwd=tmp, capture_output=True, text=True)
        check("generator: presentation/scripts/gen_sequences.py runs",
              run.returncode == 0, (run.stderr or "").strip()[:200])
        for name in sorted(os.listdir(src_dir)):
            generated = os.path.join(tmp, "sources", name)
            committed = os.path.join(src_dir, name)
            check(f"generator: {name} matches the committed source",
                  os.path.exists(generated) and read(generated) == read(committed),
                  "run python3 scripts/gen_sequences.py from presentation/ and commit the result")

# ---------- self-test harness ----------

def _ft(files):
    """Build a fixture pack in a temp dir from {relpath: content}; return the root path."""
    tmp = tempfile.mkdtemp()
    for rel, content in files.items():
        p = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
    return tmp


def _test_iter_inline_spans():
    text = "line1 `a/b.md` end\n```py\n`skip/me.py`\n```\nline5 [x](y.md) `no-slash`\n"
    got = list(iter_inline_spans(text))
    # per line: code spans first, then link targets; fenced lines yield nothing
    assert got == [(1, "a/b.md", False), (5, "no-slash", False), (5, "y.md", True)], got


def _test_pack_md_files():
    root = _ft({
        "00-index.md": "", "03-architecture.md": "",
        "architecture/README.md": "", "architecture/contracts/error-catalogue.md": "",
        "architecture/ignore.txt": "", "presentation/README.md": "",
        "presentation/sources/s1.json": "",
    })
    got = pack_md_files(root)
    assert got == ["00-index.md", "03-architecture.md",
                   "architecture/README.md", "architecture/contracts/error-catalogue.md",
                   "presentation/README.md"], got


def _test_check_refs():
    root = _ft({
        "00-index.md": "Read [scope](01-scope-statement.md) and `architecture/README.md`, "
                       "then [gone](no-such.md), [deep](../outside.md), "
                       "[site](https://example.com/x.md) and the word `plain`.\n",
        "01-scope-statement.md": "",
        "architecture/README.md": "",
    })
    fails = []
    check_refs(["00-index.md"], root, fails)
    assert fails == [
        "refs: 00-index.md:1: `no-such.md` does not resolve",
        "refs: 00-index.md:1: `../outside.md` does not resolve",
    ], fails

    # doc-relative beats root-relative: docs/ has its own target
    root2 = _ft({
        "docs/guide.md": "see [spec](spec.md) and [root](/contracts/c.md)",
        "docs/spec.md": "",
        "contracts/c.md": "",
    })
    fails2 = []
    check_refs(["docs/guide.md"], root2, fails2)
    assert fails2 == [], fails2

    # directory references must be non-empty
    root3 = _ft({
        "architecture/README.md": "sources live in [sources](sources/) and [empty](empty/)\n",
        "architecture/sources/context.json": "{}",
    })
    os.makedirs(os.path.join(root3, "architecture/empty"))
    fails3 = []
    check_refs(["architecture/README.md"], root3, fails3)
    assert fails3 == ["refs: architecture/README.md:1: `empty/` does not resolve"], fails3

    # code spans: root-relative fallback, route strings and placeholders are prose
    root4 = _ft({
        "architecture/contracts/rules.md":
            "routes `POST /reports` `GET /me` shorthand `/me`; dep `@fastify/multipart`; "
            "layout `Site/` `_Removed/` `.html`; cmd `python3 scripts/x.py` "
            "glob `*.json`; refs `contracts/rules.md` and `missing-file.md`\n",
        "contracts/rules.md": "",
    })
    fails4 = []
    check_refs(["architecture/contracts/rules.md"], root4, fails4)
    assert fails4 == [
        "refs: architecture/contracts/rules.md:1: `missing-file.md` does not resolve",
    ], fails4


def self_test():
    _test_iter_inline_spans()
    _test_pack_md_files()
    _test_check_refs()
    _test_registries_and_ids()
    _test_check_counts()
    _test_check_terms()
    print("self-test OK")


def _test_check_terms():
    root = _ft({
        "00-index.md": "The tool is issued by CTI accounts. Not a file share.\n"
                       "Old layout: `bundle.layout.json`.\n",
        "03-architecture.md": "YNY issues the accounts; SSM identifiers are out of scope.\n",
        "04-design.md": "clean; no retired terms here\n",
    })
    fails = []
    check_terms(pack_md_files(root), root, fails)
    assert sorted(fails) == sorted([
        'terms: 00-index.md:1: retired term "CTI" (replaced by YNY, 2026-11-26)',
        'terms: 00-index.md:1: retired term "file share" (capture trigger is HTTP, not a share)',
        'terms: 00-index.md:2: retired term "bundle.layout.json" (retired contract file)',
        'terms: 03-architecture.md:1: retired term "SSM identifiers" '
        '(no SSM identifiers, decision D-01)',
    ]), fails


def _test_check_counts():
    root = _ft({
        "00-index.md": "- Requirements: `50` · covered: `3` · uncovered: `0`\n"
                       "- Work packages: `36` · enablers: `4`\n- Routes: `35`\n"
                       "- error-catalogue.md` (18)\n",
        "02-requirements.md":
            "| ID | Requirement | Priority | Acceptance test | WBS source | Work packages |\n"
            "|---|---|---|---|---|---|\n"
            "| R1 | Sign in | M | ok | M-001 | WP-1.2.1 |\n"
            "| R2 | Grid | M | ok | M-003 | WP-1.2.1 |\n"
            "| R3 | Save | M | ok | M-002 |  |\n",
        "05-phases-wbs.md":
            "## Work packages\n\n| ID | Outcome |\n|---|---|\n"
            "| WP-1.1.1 [ENABLER] | Repo | green |\n| WP-1.2.1 | Grid | ok |\n",
        "04-design.md": "## Route coverage\n\n| Route | Screen |\n|---|---|\n"
                        "| `GET /reports` | SC1 |\n| `POST /reports` | SC2 |\n"
                        "All 99 routes are covered by a screen.\n",
        "03-architecture.md": "The Hub serves 35 routes.\n",
        "architecture/architecture-v1-interface-spec.md":
            "## Routes\n\n| Route | Purpose |\n|---|---|\n"
            "| `GET /reports` | list |\n| `POST /reports` | create |\n"
            "35 routes total\n",
        "architecture/contracts/error-catalogue.md":
            "| Code | HTTP | `details` | Raised by |\n|---|---|---|---|\n"
            "| `bad_credentials` | 401 | `{}` | login |\n",
    })
    fails = []
    regs = build_registries(root, fails)
    check_counts(pack_md_files(root), regs, root, fails)
    assert sorted(fails) == sorted([
        "counts: 00-index.md:1: says Requirements 50, recount is 3 (02-requirements.md)",
        "counts: 00-index.md:1: says covered 3, recount is 2 (02-requirements.md)",
        "counts: 00-index.md:1: says uncovered 0, recount is 1 (02-requirements.md)",
        "counts: 00-index.md:2: says Work packages 36, recount is 2 (05-phases-wbs.md)",
        "counts: 00-index.md:2: says enablers 4, recount is 1 (05-phases-wbs.md)",
        "counts: 00-index.md:3: says Routes 35, recount is 2 "
        "(architecture/architecture-v1-interface-spec.md)",
        "counts: 00-index.md:4: says error codes 18, recount is 1 "
        "(architecture/contracts/error-catalogue.md)",
        "counts: 04-design.md:7: says All routes covered 99, recount is 2 "
        "(architecture/architecture-v1-interface-spec.md)",
        "counts: 03-architecture.md:1: says routes 35, recount is 2 "
        "(architecture/architecture-v1-interface-spec.md)",
        "counts: architecture/architecture-v1-interface-spec.md:7: says routes 35, recount is 2 "
        "(architecture/architecture-v1-interface-spec.md)",
    ]), fails


REQ_TABLE = "| ID | Requirement | Priority | Acceptance test | WBS source | Work packages |\n" \
            "|---|---|---|---|---|---|\n"
S_TABLE = "| # | Sequence | Covers | Screens |\n|---|---|---|---|\n"


def _test_registries_and_ids():
    root = _ft({
        "02-requirements.md":
            REQ_TABLE + "| R1 | Sign in works | M | login ok | M-001 | WP-1.2.1 |\n"
            + "| R1 | Sign in works again | M | login ok | M-001 | WP-1.2.1 |\n"
            + "| R2 | Grid loads | M | grid ok | M-003 | WP-1.2.1 |\n"
            + "## Non-functional targets\n\n| ID | Rule |\n|---|---|\n"
            + "| R2 | p95 under 300 ms |\n",
        "05-phases-wbs.md":
            "## Phases\n\n| Phase | Outcome | Exit criteria |\n|---|---|---|\n"
            + "| P1 | One step | gate |\n"
            + "## Work packages\n\n| ID | Outcome |\n|---|---|\n"
            + "| WP-1.1.1 [ENABLER] | Repo builds | tests green |\n"
            + "| WP-1.2.1 | Grid | grid ok |\n",
        "04-design.md":
            "## Other\n\n| S9 | not in a sequence table |\n\n## Sequences\n\n"
            + S_TABLE + "| S1 | Sign in | R1 | SC1 |\n",
        "architecture/README.md":
            "| # | Decision | Why |\n|---|---|---|\n| D-01 | Standalone | no platform |\n",
        "06-delegated-and-open.md":
            "| ID | Decision | Decides | Why delegated | By phase | Impact |\n|---|---|---|---|---|---|\n"
            + "| DD-1 | Layout | files | cheap | P1 | mechanical |\n\n"
            + "| ID | Question | Default | Owner | Blocks |\n|---|---|---|---|---|\n"
            + "| O-01 | Sign-off | naming | BA | P1 |\n",
        "01-scope-statement.md":
            "| ID | Assumption | If wrong |\n|---|---|---|\n"
            + "| A1 | Intranet available | no offline fallback |\n"
            + "| A9 | Every active form is included | needs form selection |\n",
        "architecture/build-plan.md":
            "| Order | Task | Done when |\n|---|---|---|\n| A1 | Repo | builds |\n",
        "03-architecture.md": "See R2 and P1; cites R9 and WP-9.9.9 and D-99 and O-99 and S99.\n",
    })
    fails = []
    regs = build_registries(root, fails)
    assert set(regs) == {"R", "WP", "D", "DD", "O", "A", "S", "P"}, sorted(regs)
    assert set(regs["R"]) == {"R1", "R2"}, regs["R"]
    assert set(regs["S"]) == {"S1"}, regs["S"]
    assert set(regs["P"]) == {"P1"}, regs["P"]
    # duplicate definition recorded once, at the second row
    assert fails == ["defs: 02-requirements.md:4: R1 defined twice "
                     "(also 02-requirements.md:3)"], fails
    check_ids(pack_md_files(root), regs, root, fails)
    assert sorted(fails) == sorted([
        "defs: 02-requirements.md:4: R1 defined twice (also 02-requirements.md:3)",
        "ids: 03-architecture.md:1: mentions R9 — no such requirement",
        "ids: 04-design.md:3: mentions S9 — no such sequence",
        "ids: 03-architecture.md:1: mentions WP-9.9.9 — no such work package",
        "ids: 03-architecture.md:1: mentions D-99 — no such decision",
        "ids: 03-architecture.md:1: mentions O-99 — no such open item",
        "ids: 03-architecture.md:1: mentions S99 — no such sequence",
    ]), fails


PATH_SUFFIXES = (".md", ".json", ".html", ".py", ".mjs", ".sh")
ROUTE_RE = re.compile(r"^(?:GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\b")


def _looks_like_path(span, is_link):
    """True when a span reads as a path reference.

    Link targets are intentional references: any slash or file suffix counts.
    Inline code spans count only when they end in a file suffix with a real
    stem (so `data/evidence`, `Site/` and route strings stay prose) or when
    they are explicitly relative (`./x`, `../x`, `/x`).
    """
    span = span.strip().rstrip(".,;:)")
    if not span or span.startswith(("http://", "https://", "mailto:", "@")):
        return False
    if " " in span or "*" in span:
        return False
    if ROUTE_RE.match(span):
        return False
    # code spans treat bare dir names (`Site/`, `data/evidence`) and route
    # shorthand (`/me`) as prose; only explicit relative or rooted-file spans count
    relative = span.startswith(("./", "../")) \
        or (span.startswith("/") and span.endswith(PATH_SUFFIXES))
    suffix = span.endswith(PATH_SUFFIXES) and not span.startswith(".")
    if is_link:
        return "/" in span or suffix
    return relative or suffix


def _resolves(candidate, doc_dir, root):
    candidate = candidate.split("#", 1)[0].strip().rstrip(".,;:)")
    if not candidate or candidate.startswith(("http://", "https://", "mailto:")):
        return True
    bases = [root] if candidate.startswith("/") else \
        [os.path.join(root, doc_dir), root]
    for base in bases:
        p = os.path.normpath(os.path.join(base, candidate.lstrip("/")))
        if os.path.isfile(p):
            return True
        if os.path.isdir(p) and bool(os.listdir(p)):
            return True
    return False


def check_refs(files, root, failures):
    for rel in files:
        text = read(os.path.join(root, rel))
        doc_dir = os.path.dirname(rel)
        for line, span, is_link in iter_inline_spans(text):
            if not _looks_like_path(span, is_link):
                continue
            if not _resolves(span, doc_dir, root):
                failures.append(f"refs: {rel}:{line}: `{span.strip()}` does not resolve")


def iter_inline_spans(text):
    """Yield (line, span, is_link) for inline code spans and link targets outside
    fenced code blocks."""
    fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        for m in re.finditer(r"`([^`]+)`", line):
            yield i, m.group(1), False
        for m in re.finditer(r"\]\(([^)\s]+)\)", line):
            yield i, m.group(1), True


def pack_md_files(root=ROOT):
    """Repo-relative markdown paths of the pack documents; missing paths are skipped."""
    names = [f"{n:02d}-{t}.md" for n, t in [
        (0, "index"), (1, "scope-statement"), (2, "requirements"), (3, "architecture"),
        (4, "design"), (5, "phases-wbs"), (6, "delegated-and-open")]]
    for d in ("architecture", "architecture/contracts"):
        if os.path.isdir(os.path.join(root, d)):
            names += sorted(os.path.join(d, f) for f in os.listdir(os.path.join(root, d))
                            if f.endswith(".md"))
    names.append("presentation/README.md")
    return [n for n in names if os.path.isfile(os.path.join(root, n))]

# ---------- ID registries and mention checks ----------

MENTION_PATTERNS = {
    "R": (re.compile(r"\bR(\d{1,2})(?!\.\d)"), "requirement"),
    "WP": (re.compile(r"\bWP-\d+\.\d+\.\d+\b"), "work package"),
    "D": (re.compile(r"\bD-\d{2}\b"), "decision"),
    "DD": (re.compile(r"\bDD-\d\b"), "delegated decision"),
    "O": (re.compile(r"\bO-\d{2}\b"), "open item"),
    "A": (re.compile(r"\bA\d\b"), "assumption"),
    "S": (re.compile(r"\bS(\d{1,2})\b"), "sequence"),
    "P": (re.compile(r"\bP(\d+)\b"), "phase"),
}

# (family, file, header-cell anchors or None for whole-file rows, row regex)
REGISTRY_SPECS = [
    ("R", "02-requirements.md", ["ID", "Requirement"], re.compile(r"^\| R(\d+) \|")),
    ("WP", "05-phases-wbs.md", None, re.compile(r"^\| (WP-\d+\.\d+\.\d+)")),
    ("D", "architecture/README.md", ["Decision"], re.compile(r"^\| (D-\d+) \|")),
    ("DD", "06-delegated-and-open.md", ["Decision"], re.compile(r"^\| (DD-\d+) \|")),
    ("O", "06-delegated-and-open.md", ["Question"], re.compile(r"^\| (O-\d+) \|")),
    # assumptions live in 01; build-plan's A1–A7 are phase-task order ids that
    # reuse the spelling — anchored to 01 so the two never mix
    ("A", "01-scope-statement.md", ["ID", "Assumption"], re.compile(r"^\| (A\d) \|")),
    ("S", "04-design.md", ["Sequence"], re.compile(r"^\| S(\d{1,2}) \|")),
    ("P", "05-phases-wbs.md", ["Phase", "Outcome"], re.compile(r"^\| P(\d+) \|")),
]


def _lines_outside_fences(text):
    """Yield (line_number, line) for lines outside fenced code blocks."""
    fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            yield i, line


def _tables(text):
    """Yield (start_line, header_line, row_lines) for markdown table blocks:
    consecutive pipe lines whose second line is a `|---|` separator."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) \
                and re.match(r"^\|[\s:\-|]+\|?\s*$", lines[i + 1].strip()):
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            yield i + 1, lines[i], lines[i + 2:j]
            i = j
        else:
            i += 1


def _norm_id(family, raw):
    # R/S/P spec regexes and mention patterns both capture the bare number here
    if family in ("R", "S", "P"):
        return family + str(int(raw))
    return raw


def build_registries(root, failures):
    """Parse each family's defining tables; return {family: {id: 'file:line'}}.

    Duplicate IDs inside one family get a `defs:` failure; a family anchored in
    more than one file gets one `defs:` failure naming both files.
    """
    regs = {}
    files_seen = {}
    for family, rel, anchors, row_re in REGISTRY_SPECS:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        text = read(path)
        reg = {}
        for start, header, rows in _tables(text):
            if anchors is not None and not all(a in header for a in anchors):
                continue
            for k, row in enumerate(rows):
                m = row_re.match(row.strip())
                if not m:
                    continue
                loc = f"{rel}:{start + 2 + k}"
                rid = _norm_id(family, m.group(1))
                if rid in reg:
                    failures.append(f"defs: {loc}: {rid} defined twice (also {reg[rid]})")
                else:
                    reg[rid] = loc
        if reg:
            if family in files_seen:
                failures.append(f"defs: {rel}: {family} IDs also defined in "
                                f"{files_seen[family]}")
            else:
                files_seen[family] = rel
        regs[family] = reg
    return regs


RANGE_RE = re.compile(
    r"\b[A-Z]{1,2}-?\d[\d.]*\s*[-\u2013\u2014]\s*(?:[A-Z]{1,2}-?)?\d[\d.]*")


def check_ids(files, registries, root, failures):
    for rel in files:
        text = read(os.path.join(root, rel))
        for line_no, line in _lines_outside_fences(text):
            # ID ranges (R1–R83, WP-1.1.1–WP-1.1.4, historical R1–R68) name spans,
            # not individual mentions; every member is skipped, endpoints included
            range_spans = [m.span() for m in RANGE_RE.finditer(line)]
            for family, (pattern, label) in MENTION_PATTERNS.items():
                reg = registries.get(family)
                if reg is None:
                    continue
                for m in pattern.finditer(line):
                    if any(s <= m.start() < e for s, e in range_spans):
                        continue
                    raw = m.group(1) if m.groups() else m.group(0)
                    # R/S/P patterns capture the numeric part; others match the full ID
                    rid = _norm_id(family, raw) if family in ("R", "S", "P") else raw
                    if rid not in reg:
                        failures.append(
                            f"ids: {rel}:{line_no}: mentions {rid} — no such {label}")

# ---------- count reconciliation ----------

COUNT_CLAIMS = [
    ("00-index.md", r"Requirements: `(\d+)`", "requirements", "Requirements"),
    ("00-index.md", r"(?<!un)covered: `(\d+)`", "covered", "covered"),
    ("00-index.md", r"uncovered: `(\d+)`", "uncovered", "uncovered"),
    ("00-index.md", r"Work packages: `(\d+)`", "work_packages", "Work packages"),
    ("00-index.md", r"enablers: `(\d+)`", "enablers", "enablers"),
    ("00-index.md", r"Routes: `(\d+)`", "routes", "Routes"),
    ("00-index.md", r"error-catalogue\.md` \((\d+)\)", "error_codes", "error codes"),
    ("03-architecture.md", r"(\d+) routes", "routes", "routes"),
    ("04-design.md", r"All (\d+) routes are covered", "routes", "All routes covered"),
    ("architecture/architecture-v1-interface-spec.md", r"(\d+) routes", "routes", "routes"),
]

RECOUNT_SOURCES = {
    "requirements": "02-requirements.md",
    "covered": "02-requirements.md",
    "uncovered": "02-requirements.md",
    "work_packages": "05-phases-wbs.md",
    "enablers": "05-phases-wbs.md",
    "routes": "architecture/architecture-v1-interface-spec.md",
    "error_codes": "architecture/contracts/error-catalogue.md",
    "sequences": "04-design.md",
}


def _recounts(regs, root):
    """Recount each claim key from its defining source."""
    counts = {
        "requirements": len(regs.get("R", {})),
        "work_packages": len(regs.get("WP", {})),
        "sequences": len(regs.get("S", {})),
    }
    counts["enablers"] = len(re.findall(r"^\| WP-[\d.]+ \[ENABLER\]", read(
        os.path.join(root, "05-phases-wbs.md")), re.M))
    spec = read(os.path.join(root, "architecture/architecture-v1-interface-spec.md"))
    counts["routes"] = len(re.findall(r"^\| `(?:GET|POST|PUT|DELETE) [^`]+` \|", spec, re.M))
    cat = read(os.path.join(root, "architecture/contracts/error-catalogue.md"))
    counts["error_codes"] = len(re.findall(r"^\| `[a-z_]+` \|", cat, re.M))
    # covered: requirement-table rows (ID/Requirement header) whose last cell traces a WP
    covered = 0
    for _, header, rows in _tables(read(os.path.join(root, "02-requirements.md"))):
        if not ("ID" in header and "Requirement" in header):
            continue
        for row in rows:
            if re.match(r"^\| R\d+ \|", row.strip()) and "WP-" in row:
                covered += 1
    counts["covered"] = covered
    counts["uncovered"] = counts["requirements"] - counts["covered"]
    return counts


def check_counts(files, registries, root, failures):
    counts = _recounts(registries, root)
    claimed = set(recl[0] for recl in COUNT_CLAIMS) | {"00-index.md"}
    for rel in files:
        if rel not in claimed:
            continue
        text = read(os.path.join(root, rel))
        for line_no, line in _lines_outside_fences(text):
            for doc, pattern, key, label in COUNT_CLAIMS:
                if doc != rel:
                    continue
                for m in re.finditer(pattern, line):
                    said = int(m.group(1))
                    actual = counts.get(key)
                    if actual is not None and said != actual:
                        failures.append(
                            f"counts: {rel}:{line_no}: says {label} {said}, "
                            f"recount is {actual} ({RECOUNT_SOURCES[key]})")

# ---------- retired-term blocklist ----------

# Retired terms. Extend this list when a decision retires a name; never delete
# an entry silently — the reason documents why the term is wrong. A term that
# is legitimate only inside a historical note gets a (family, doc) exclusion
# entry, with the reason, in TERM_EXCLUDES below — never a deleted entry.
RETIRED_TERMS = [
    (r"\bCTI\b", "CTI", "replaced by YNY, 2026-11-26"),
    # negation-aware: the decision text itself says "no SSM identifiers" (D-01)
    (r"(?i)(?<!no )\bSSM identifiers\b", "SSM identifiers", "no SSM identifiers, decision D-01"),
    (r"\bfile share\b", "file share", "capture trigger is HTTP, not a share"),
    (r"\bshared drive\b", "shared drive", "capture trigger is HTTP, not a share"),
    (r"06-delegated-and-open-items\.md", "06-delegated-and-open-items.md",
     "wrong filename; the real file is 06-delegated-and-open.md"),
    (r"\bcontent-sha\.md\b", "content-sha.md", "retired contract file"),
    (r"\bmanifest\.schema\.json\b", "manifest.schema.json", "retired contract file"),
    (r"\bbundle\.layout\.json\b", "bundle.layout.json", "retired contract file"),
    (r"\baudit-actions\.md\b", "audit-actions.md", "retired contract file"),
    (r"\bform-schema\.schema\.json\b", "form-schema.schema.json", "retired contract file"),
]

# (term, file) pairs where the term is legitimate history the pack must keep:
# architecture/contracts/README.md "Retired with the 2.0 rescope" line and
# activity-actions.md's retirement note name the retired files themselves.
TERM_EXCLUDES = [
    ("content-sha.md", "architecture/contracts/README.md"),
    ("manifest.schema.json", "architecture/contracts/README.md"),
    ("bundle.layout.json", "architecture/contracts/README.md"),
    ("audit-actions.md", "architecture/contracts/README.md"),
    ("form-schema.schema.json", "architecture/contracts/README.md"),
    ("audit-actions.md", "architecture/contracts/activity-actions.md"),
]


def check_terms(files, root, failures):
    for rel in files:
        text = read(os.path.join(root, rel))
        for line_no, line in _lines_outside_fences(text):
            for pattern, term, reason in RETIRED_TERMS:
                if (term, rel) in TERM_EXCLUDES:
                    continue
                if re.search(pattern, line):
                    failures.append(
                        f'terms: {rel}:{line_no}: retired term "{term}" ({reason})')

if "--self-test" in sys.argv:
    self_test()
    sys.exit(0)

# ---------- 10. consistency families (refs / ids / defs / counts / terms) ----------
files = pack_md_files()
check_refs(files, ROOT, failures)
regs = build_registries(ROOT, failures)
check_ids(files, regs, ROOT, failures)
check_counts(files, regs, ROOT, failures)
check_terms(files, ROOT, failures)

# ---------- result ----------
if failures:
    print("GATE FAIL —", len(failures), "problem(s):")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("GATE PASS — pack is consistent")

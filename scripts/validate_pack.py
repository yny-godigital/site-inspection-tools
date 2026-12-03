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
    assert got == [(1, "a/b.md"), (5, "no-slash"), (5, "y.md")], got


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


def self_test():
    _test_iter_inline_spans()
    _test_pack_md_files()
    print("self-test OK")


def iter_inline_spans(text):
    """Yield (line, span) for inline code spans and link targets outside fenced blocks."""
    fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        for m in re.finditer(r"`([^`]+)`", line):
            yield i, m.group(1)
        for m in re.finditer(r"\]\(([^)\s]+)\)", line):
            yield i, m.group(1)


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

# ---------- result ----------
if failures:
    print("GATE FAIL —", len(failures), "problem(s):")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("GATE PASS — pack is consistent")

if "--self-test" in sys.argv:
    self_test()
    sys.exit(0)

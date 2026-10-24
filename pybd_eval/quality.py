"""How the correct migrations compare with the developers' as code: the size and spread of the
change, the complexity and maintainability of the code it leaves, and which files it touches
(a Discussion subsection of the paper).

Each correct run (identical or semantically equivalent by its task's oracle, the label the
paper counts: results/rq3/oracle/<task>.json, scripts/rq3/run_oracle.py) is set against the
developer's migration of its task. Both are changes
to the same tree, the client the agent was handed (data/rq3/input/<task>/client/):

  before      that client
  developer   before + the developer's migration: the hunks of the developer's commit that
              migrate (DEV_HUNKS), not the whole commit, which also carries unrelated work
              (READMEs, version bumps, new tests: ground_truth.json "excluded_hunks")
  agent       before + the run's changes (outputs/changed_files/ and the deletions in
              outputs/patch.diff), less what installing or running the client wrote rather
              than the agent (BUILT, BYPRODUCTS)

and both are measured the same way, on the zero-context diff from `before` (`git diff -U0
--no-renames`) and on the files it changes. A notebook is measured as its code cells, in order
(view()). A file is one of: source (.py and notebooks, tests included), dependency (DEPS: the
declarations, setup.py among them), lock (LOCK: generated, so left out of the line counts on
both sides), other (docs, configuration, CI).

The measures, per patch (MEASURES lists them with their sources):
  change      Kamei et al.'s just-in-time change metrics (TSE 2013), size and diffusion, on the
              source files: lines added and deleted (churn: both), files, directories, the entropy of the
              changed lines over the files; plus hunks, the functions they fall in, and GumTree's
              edit actions (Falleri et al., ASE 2014) between the files' code, docstrings and
              comments dropped (canonical(); GUMTREE_IMAGE, its Python parser is tree-sitter)
  complexity  the change in the changed source files (after - before, summed): McCabe's
              cyclomatic complexity (radon), cognitive complexity (complexipy), source lines,
              Halstead volume (radon); and the defensive constructs an agent may add (DEFENSIVE)
  smells      the Pylint messages the patch adds and removes (env-dependent checks off, PYLINT),
              and the mean change of the maintainability index (radon) over the files changed
              on both sides. QSmell (Chen et al., ICSE 2023) was tried and dropped
              (2026-10-18): only two of its eight smells are static, and LPQ counts transpile
              calls, so it rises whenever execute() is replaced by transpile() + run()
  deprecated  the deprecation warnings (Deprecation, PendingDeprecation, Future) that Python
              attributes to the client's code while the task's validation commands run on the
              patched tree in a fresh sandbox of the new environment (run_with_warnings()) that the
              patch adds: per hunk, those at its lines beyond the ones the client raised there before
              the patch (added_warnings(); _all: anywhere in the client's code): calls the migration
              makes to APIs the new version already deprecates
  files       the files changed, added and deleted against the developer's migration
              (precision, recall, Jaccard), test files the developer did not touch, lock files

DEV_HUNKS lists every hunk of the developer's commit (`git diff -U0 --no-renames` from before to
the subject's after/) with the rule's call (`auto`), the decision (`decision`: migration or
unrelated) and why (`reason`). The rule: a build artifact is unrelated; a hunk that touches a
site's lines (compare.match: NEAR lines of slack) migrates; a hunk of a dependency file that
names a package of the task's dependency_changes migrates; any other hunk is left to a person,
who writes the decision and the reason (the ground truth's excluded_hunks and site notes are
the evidence). A decision written by hand (its reason starts "by hand") survives a rerun of
`hunks`, and overrides the rule where a person decided otherwise (task 03's tests, 2026-10-18).
"""
import ast
import collections
import csv
import fnmatch
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import BENCH, JUDGE_WORK, RESULTS, ROOT
from .archive import ARCHIVE
from .bundles import ANSWER, INPUT, MARKERS
from .compare import BUILT, DEPS, LOCK, NEAR, TEST_PATH, site_lines

QUALITY = RESULTS / "quality"
DEV_HUNKS = QUALITY / "dev_hunks.csv"
GUMTREE = JUDGE_WORK / "gumtree"     # <before hash>_<after hash>/{before,after}.py, actions.json
GUMTREE_IMAGE = "gumtreediff/gumtree@sha256:adc1253afb62372266ab15b5397b0be8e7b90f84d39712be617653a823ae1f3d"
CORRECT = ("identical", "semantically_equivalent")
ORACLE = RESULTS / "oracle"     # <task>.json: every successful run's label (scripts/rq3/run_oracle.py)
MODELS = ("claude-sonnet-5-5", "claude-haiku-5-5")

# What running the client wrote into its tree, not the agent (checked 2026-10-18 by reading the
# client): maskit/log_results.py writes logs/<time.time()>.json on every run (task 04), and the
# notebook's qchem.read_structure writes structure.xyz beside it (task 14). Build artifacts (BUILT:
# egg-info, __pycache__, build/, dist/) are left out of every task's changes the same way.
BYPRODUCTS = {
    "04": re.compile(r"^maskit/logs/\d+(\.\d+)?\.json$"),
    "14": re.compile(r"(^|/)structure\.xyz$"),
}

# Pylint checks that depend on the environment rather than the code: the libraries are not
# installed where Pylint runs, and each file is linted alone.
PYLINT_OFF = ("import-error", "no-name-in-module", "no-member", "c-extension-no-member",
              "relative-beyond-top-level", "import-outside-toplevel", "cyclic-import",
              "duplicate-code", "wrong-import-order", "ungrouped-imports")
PYLINT = ["--disable=" + ",".join(PYLINT_OFF), "--output-format=json", "--score=n",
          "--persistent=n", "--reports=n"]

DEV_HEAD = ["task", "hunk", "file", "kind", "added", "deleted", "auto", "decision", "reason"]


# ---------------------------------------------------------------- trees and diffs

def kind_of(path: str) -> str:
    """built / lock / dependency / source / other (DEPS before source: setup.py declares)."""
    if BUILT.search(path):
        return "built"
    if LOCK.search(path):
        return "lock"
    if DEPS.search(path):
        return "dependency"
    if path.endswith((".py", ".ipynb")):
        return "source"
    return "other"


def git_diff(a: Path, b: Path, cwd: Path) -> str:
    """`git diff --no-index -U0 --no-renames` of two directories under cwd, named as given."""
    return subprocess.run(["git", "diff", "--no-index", "--no-color", "-U0", "--no-renames",
                           "--no-ext-diff", str(a), str(b)], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          env={"GIT_CEILING_DIRECTORIES": str(cwd), "PATH": "/usr/bin:/bin:/usr/local/bin",
                               "HOME": str(cwd)}).stdout


HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def parse_u0(text: str, strip: int) -> list:
    """A `git diff -U0` -> one dict per file: path (old or new, `strip` leading components off),
    status (A/D/M/B for binary), header (its lines up to the first hunk), hunks (old, old_len,
    new, new_len, the removed lines with their old numbers, the added ones with their new)."""
    files, cur, h = [], None, None

    def path_of(p):
        p = p.strip()
        if p.startswith('"'):
            p = p[1:-1].encode("latin-1").decode("unicode_escape").encode("latin-1").decode("utf-8", "replace")
        return None if p == "/dev/null" else "/".join(p.split("/")[strip:])

    for line in text.splitlines(keepends=True):
        if line.startswith("diff --git "):
            cur = {"old": None, "new": None, "status": "M", "header": line, "hunks": []}
            files.append(cur)
            h = None
            continue
        if cur is None:
            continue
        if h is None and not line.startswith("@@"):
            cur["header"] += line
            if line.startswith("--- "):
                cur["old"] = path_of(line[4:])
            elif line.startswith("+++ "):
                cur["new"] = path_of(line[4:])
            elif line.startswith("new file mode"):
                cur["status"] = "A"
            elif line.startswith("deleted file mode"):
                cur["status"] = "D"
            elif line.startswith("Binary files "):
                cur["status"] = "B"
                m = re.match(r"Binary files (.+) and (.+) differ", line.rstrip("\n"))
                cur["old"], cur["new"] = path_of(m[1]), path_of(m[2])
            continue
        m = HUNK.match(line)
        if m:
            o, ol = int(m[1]), int(m[2]) if m[2] is not None else 1
            n, nl = int(m[3]), int(m[4]) if m[4] is not None else 1
            h = {"old": o, "old_len": ol, "new": n, "new_len": nl, "text": line,
                 "removed": [], "added": []}
            cur["hunks"].append(h)
            ro, rn = o, n
            continue
        if h is None:
            continue
        h["text"] += line
        if line.startswith("-"):
            h["removed"].append((ro, line[1:].rstrip("\n")))
            ro += 1
        elif line.startswith("+"):
            h["added"].append((rn, line[1:].rstrip("\n")))
            rn += 1
    for f in files:
        f["path"] = f["new"] or f["old"]
        if f["status"] == "M" and f["old"] is None:
            f["status"] = "A"
        if f["status"] == "M" and f["new"] is None:
            f["status"] = "D"
    return files


def hunk_id(f: dict, h: dict) -> str:
    return f"{f['path']}@-{h['old']},{h['old_len']}+{h['new']},{h['new_len']}"


def copy_tree(src: Path, dest: Path) -> None:
    shutil.copytree(src, dest, symlinks=True, ignore=shutil.ignore_patterns(".git", *MARKERS))


def nb_source(text: str) -> str:
    """A notebook -> its code cells in order, a blank line between them; magics and shell lines
    commented out so that the result parses."""
    try:
        cells = json.loads(text).get("cells", [])
    except (ValueError, AttributeError):
        return ""
    out = []
    for c in cells:
        if c.get("cell_type") != "code":
            continue
        src = c.get("source", "")
        src = "".join(src) if isinstance(src, list) else str(src)
        out.append("\n".join("# " + l if l.lstrip().startswith(("%", "!")) else l
                             for l in src.splitlines()))
    return "\n\n".join(out) + "\n"


def view(tree: Path, dest: Path) -> None:
    """tree as it is measured: notebooks replaced by their code (<name>.ipynb.py), build artifacts out."""
    for p in sorted(tree.rglob("*")):
        rel = p.relative_to(tree).as_posix()
        if p.is_dir() or p.is_symlink() or BUILT.search(rel) or ".git/" in rel + "/" or p.name in MARKERS:
            continue
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if rel.endswith(".ipynb"):
            out.with_name(out.name + ".py").write_text(
                nb_source(p.read_text(encoding="utf-8", errors="replace")), encoding="utf-8")
        else:
            shutil.copy2(p, out)


# ---------------------------------------------------------------- the developer's migration

def dep_names(gt: dict) -> set:
    """The packages that the task's dependency_changes name (normalised as pip does)."""
    names = set()
    for d in gt.get("dependency_changes", []):
        for s in (d.get("before") or "", d.get("after") or ""):
            for m in re.finditer(r"([A-Za-z][A-Za-z0-9_.\-]*)\s*(\[[^\]]*\])?\s*(==|~=|>=|<=|!=|<|>|=)", s):
                names.add(norm(m[1]))
    return names


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def excluded(gt: dict) -> tuple:
    """The ground truth's excluded_hunks -> ({path or glob: summary} excluded whole,
    {path: summary} excluded in part: named with a qualifier in brackets, e.g. "main.py (docstring)")."""
    whole, part = {}, {}
    for e in gt.get("excluded_hunks", []):
        for tok in re.split(r"\s*(?:,|->|→)\s*", e["file"]):
            tok = tok.strip()
            if not tok:
                continue
            m = re.match(r"^([^(]+?)\s*\(([^)]*)", tok)
            if m and m[2].strip() == "new":          # "(new)": a new file, excluded whole
                whole[m[1].strip()] = e["summary"]
            elif m:
                part[m[1].strip()] = e["summary"]
            else:
                whole[tok] = e["summary"]
    return whole, part


def named(path: str, names: dict):
    """The summary of the entry of names that names path (whole path, a trailing part, or a glob)."""
    for n, summary in names.items():
        if path == n or path.endswith("/" + n) or ("*" in n and fnmatch.fnmatch(path, n)):
            return summary
    return None


def auto_call(task: str, gt: dict, f: dict, h: dict) -> tuple:
    """-> (call, reason) for one hunk of the developer's commit: migration / unrelated / review."""
    path, k = f["path"], kind_of(f["path"])
    if k == "built":
        return "unrelated", "build artifact"
    old_lines = {n for n, _ in h["removed"]} or {h["old"], h["old"] + 1}   # a pure insertion: both neighbours
    hits = [s["id"] for s in gt["sites"] if s["file"] == f["old"] and old_lines & site_lines(s["before_lines"])]
    if hits:
        return "migration", "site " + " ".join(hits)
    for c in gt.get("co_migration", []):      # another library migrated with it, in the same new environment
        lines = c.get("before_lines", {}).get(f["old"])
        if lines and old_lines & site_lines(lines):
            return "migration", "co_migration " + c["library"]
    if all(not t.strip() for _, t in h["removed"] + h["added"]):
        return "unrelated", "blank lines only"
    whole, part = excluded(gt)
    if k in ("dependency", "lock") and path in {d["file"] for d in gt.get("dependency_changes", [])}:
        names = dep_names(gt)
        text = " ".join(t for _, t in h["removed"] + h["added"])
        hit = {n for n in names if re.search(r"(?<![A-Za-z0-9_.\-])" + re.escape(n).replace(r"\-", "[-_.]")
                                             + r"(?![A-Za-z0-9_\-])", text, re.I)}
        if hit:
            return "migration", "dependency " + " ".join(sorted(hit))
        if named(path, whole) is None and named(path, part) is None:
            return "migration", "dependency_changes file"
    summary = named(path, whole)
    if summary is not None:
        return "unrelated", "excluded_hunks: " + summary[:80]
    return "review", ""


def dev_diff(task: str, work: Path) -> list:
    """The developer's commit as `git diff -U0` from the client the agent was handed."""
    copy_tree(INPUT / task / "client", work / "before")
    copy_tree(BENCH / "subjects" / task / "after", work / "after")
    return parse_u0(git_diff(Path("before"), Path("after"), work), strip=2)


def read_dev_hunks() -> dict:
    """DEV_HUNKS -> {(task, hunk): row}."""
    if not DEV_HUNKS.is_file():
        return {}
    with DEV_HUNKS.open(encoding="utf-8", newline="") as fh:
        return {(r["task"], r["hunk"]): r for r in csv.DictReader(fh)}


def write_dev_hunks(tasks) -> dict:
    """(Re)write DEV_HUNKS for the tasks, keeping the decisions written by hand. -> counts."""
    kept = read_dev_hunks()
    rows, counts = [], {"migration": 0, "unrelated": 0, "review": 0}
    for task in tasks:
        gt = json.loads((ANSWER / task / "ground_truth.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            files = dev_diff(task, Path(tmp))
        for f in files:
            units = f["hunks"] or [None]                 # a binary file or a mode change: one row
            for h in units:
                hid = hunk_id(f, h) if h else f"{f['path']}@binary"
                if h is None:
                    call, why = ("unrelated", "binary file") if f["status"] == "B" else ("review", "")
                else:
                    call, why = auto_call(task, gt, f, h)
                old = kept.get((task, hid), {})
                by_hand = bool(old.get("decision")) and old.get("reason", "").startswith("by hand")
                decision = old["decision"] if by_hand else ("" if call == "review" else call)
                reason = old.get("reason", "") if by_hand else why
                rows.append({"task": task, "hunk": hid, "file": f["path"], "kind": kind_of(f["path"]),
                             "added": len(h["added"]) if h else "", "deleted": len(h["removed"]) if h else "",
                             "auto": call, "decision": decision, "reason": reason})
                counts[decision or "review"] += 1
    others = [r for (t, _), r in kept.items() if t not in set(tasks)]
    QUALITY.mkdir(parents=True, exist_ok=True)
    with DEV_HUNKS.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, DEV_HEAD)
        w.writeheader()
        w.writerows(sorted(others + rows, key=lambda r: r["task"]))
    return counts


def subset_patch(files: list, keep: set) -> str:
    """The developer's diff cut down to the hunks in keep (hunk ids), headers and all."""
    out = []
    for f in files:
        hunks = [h for h in f["hunks"] if hunk_id(f, h) in keep]
        if not hunks:
            continue
        if f["status"] in ("A", "D") and len(hunks) != len(f["hunks"]):
            raise ValueError(f"{f['path']}: part of an added or deleted file")
        out.append(f["header"] + "".join(h["text"] for h in hunks))
    return "".join(out)


def developer_tree(task: str, dest: Path) -> list:
    """Write before + the developer's migration to dest. -> the hunk ids applied.
    Every hunk of the task in DEV_HUNKS must be decided."""
    rows = [r for (t, _), r in read_dev_hunks().items() if t == task]
    undecided = [r["hunk"] for r in rows if not r["decision"]]
    if not rows or undecided:
        raise SystemExit(f"task {task}: {len(undecided) if rows else 'no'} hunks of {DEV_HUNKS.name} "
                         f"undecided{': ' + ', '.join(undecided[:5]) if undecided else ''}")
    keep = {r["hunk"] for r in rows if r["decision"] == "migration"}
    with tempfile.TemporaryDirectory() as tmp:
        files = dev_diff(task, Path(tmp))
    found = {hunk_id(f, h) for f in files for h in f["hunks"]}
    if keep - found:
        raise SystemExit(f"task {task}: hunks in {DEV_HUNKS.name} not in the commit: {sorted(keep - found)[:3]}")
    copy_tree(INPUT / task / "client", dest)
    patch = subset_patch(files, keep)
    if patch:
        p = dest.parent / f"{dest.name}.patch"
        p.write_text(patch, encoding="utf-8")
        # outside any repository: inside one (judge_work/ is in this one), git apply silently skips
        # the paths it takes to be outside the repository's current directory
        env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(dest.parent.resolve()))
        r = subprocess.run(["git", "apply", "--unidiff-zero", "-p2", "--whitespace=nowarn", "-v", str(p)],
                           cwd=dest, capture_output=True, text=True, env=env)
        applied = len(re.findall(r"^Applied patch .* cleanly\.$", r.stderr, re.M))
        wanted = len({f["path"] for f in files if any(hunk_id(f, h) in keep for h in f["hunks"])})
        if r.returncode or applied != wanted:
            raise SystemExit(f"task {task}: the developer's migration does not apply "
                             f"({applied} of {wanted} files): {r.stderr[:500]}")
    return sorted(keep)


# ---------------------------------------------------------------- the agent's migration

def agent_tree(model: str, run: str, dest: Path) -> list:
    """Write before + the run's changes to dest, less build artifacts and BYPRODUCTS.
    -> [(path, why)] of what was left out."""
    task = run.split("__")[0]
    out = ARCHIVE / model / run / "outputs"
    copy_tree(INPUT / task / "client", dest)
    files = parse_u0((out / "patch.diff").read_text(encoding="utf-8", errors="replace"), strip=1)
    left_out, by = [], BYPRODUCTS.get(task)
    for f in files:
        path = f["path"]
        if BUILT.search(path):
            left_out.append((path, "build artifact"))
            continue
        if by and f["status"] == "A" and by.search(path):
            left_out.append((path, "written by running the client"))
            continue
        target = dest / path
        if f["status"] == "D":
            target.unlink(missing_ok=True)
            continue
        src = out / "changed_files" / path
        if not src.is_file():
            raise SystemExit(f"{model}/{run}: {path} is changed but not in outputs/changed_files/")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    return left_out


def correct_runs(oracle: Path = ORACLE) -> dict:
    """{model: [run]} of the runs their task's oracle labels identical or semantically equivalent."""
    out = {m: [] for m in MODELS}
    for path in sorted(oracle.glob("[0-9][0-9].json")):
        for key, rec in json.loads(path.read_text(encoding="utf-8"))["runs"].items():
            model, run = key.split("/", 1)
            if rec.get("label") in CORRECT and model in out:
                out[model].append(run)
    return {m: sorted(runs) for m, runs in out.items()}


# ---------------------------------------------------------------- per-file measures

DEFENSIVE = ("try_except", "broad_except", "import_fallback", "hasattr_getattr", "version_check",
             "warning_filter")


def defensive(tree: ast.AST) -> dict:
    """Constructs that guard code rather than migrate it (counted per file):
    try_except       try statements
    broad_except     handlers of everything: bare except, Exception, BaseException
    import_fallback  try statements whose body imports and that catch ImportError/ModuleNotFoundError
    hasattr_getattr  hasattr(...) and getattr(obj, name, default) calls
    version_check    if/conditional tests that read a __version__ or call version()/parse_version()
    warning_filter   warnings.filterwarnings/simplefilter/catch_warnings calls"""
    c = dict.fromkeys(DEFENSIVE, 0)

    def names(e):
        if e is None:
            return set()
        if isinstance(e, ast.Tuple):
            return set().union(*(names(x) for x in e.elts)) if e.elts else set()
        if isinstance(e, ast.Name):
            return {e.id}
        if isinstance(e, ast.Attribute):
            return {e.attr}
        return set()

    def reads_version(e):
        for n in ast.walk(e):
            if isinstance(n, ast.Attribute) and n.attr == "__version__":
                return True
            if isinstance(n, ast.Name) and n.id == "__version__":
                return True
            if isinstance(n, ast.Call):
                f = n.func
                fn = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
                if fn in ("version", "parse_version", "get_distribution"):
                    return True
        return False

    for n in ast.walk(tree):
        if isinstance(n, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            c["try_except"] += 1
            caught = set().union(*(names(h.type) for h in n.handlers)) if n.handlers else set()
            if any(isinstance(s, (ast.Import, ast.ImportFrom)) for b in n.body for s in ast.walk(b)) \
                    and caught & {"ImportError", "ModuleNotFoundError", "Exception", "BaseException"}:
                c["import_fallback"] += 1
            for h in n.handlers:
                if h.type is None or names(h.type) & {"Exception", "BaseException"}:
                    c["broad_except"] += 1
        elif isinstance(n, ast.Call):
            f = n.func
            fn = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if fn == "hasattr" or (fn == "getattr" and len(n.args) >= 3):
                c["hasattr_getattr"] += 1
            if fn in ("filterwarnings", "simplefilter", "catch_warnings"):
                c["warning_filter"] += 1
        elif isinstance(n, (ast.If, ast.IfExp, ast.While)) and reads_version(n.test):
            c["version_check"] += 1
    return c


def file_measures(code: str) -> dict:
    """The measures of one source file's text, or {"parse_error": 1}."""
    from complexipy import code_complexity
    from radon.complexity import cc_visit
    from radon.metrics import h_visit, mi_visit
    from radon.raw import analyze
    from radon.visitors import ComplexityVisitor, Function
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return {"parse_error": 1}
    blocks = cc_visit(code)
    funcs = [b for b in blocks if isinstance(b, Function)] + \
            [m for b in blocks if not isinstance(b, Function) for m in b.methods]
    cc = sum(b.complexity for b in funcs) + ComplexityVisitor.from_code(code).complexity - 1
    m = {"cc": cc, "cognitive": code_complexity(code).complexity, "sloc": analyze(code).sloc,
         "halstead_volume": round(h_visit(code).total.volume, 3), "mi": round(mi_visit(code, True), 3),
         "parse_error": 0}
    m.update(defensive(tree))
    return m


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "surrogateescape")).hexdigest()[:20]


class Cache:
    """file text -> measures and Pylint messages, by content hash; the before trees repeat."""

    def __init__(self, path: Path):
        self.path = path
        self.data = json.loads(path.read_text()) if path.is_file() else {}
        self.pending = {}

    def measures(self, text: str) -> dict:
        k = sha(text)
        if k not in self.data:
            self.data[k] = {"m": file_measures(text)}
        if "pylint" not in self.data[k] and not self.data[k]["m"].get("parse_error"):
            self.pending[k] = text
        return self.data[k]["m"]

    def lint(self, jobs: int = 4) -> None:
        """Pylint over every file not yet linted, in one run (each file a module of its own)."""
        if not self.pending:
            return
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for k, text in self.pending.items():
                p = Path(tmp) / f"m_{k}.py"
                p.write_text(text, encoding="utf-8", errors="surrogateescape")
                paths.append(str(p))
            out = subprocess.run([sys.executable, "-m", "pylint", *PYLINT, f"--jobs={jobs}", *paths],
                                 capture_output=True, text=True).stdout
        msgs = {k: {} for k in self.pending}
        for msg in json.loads(out or "[]"):
            k = Path(msg["path"]).stem[2:]
            msgs[k][msg["symbol"]] = msgs[k].get(msg["symbol"], 0) + 1
        for k in self.pending:
            self.data[k]["pylint"] = msgs[k]
        self.pending = {}

    def pylint(self, text: str) -> dict:
        return self.data.get(sha(text), {}).get("pylint", {})

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, sort_keys=True))


# ---------------------------------------------------------------- per-patch measures

def enclosing(tree: ast.AST) -> list:
    """[(first line, last line, qualified name)] of every function, innermost last."""
    out = []

    def walk(n, prefix):
        for c in ast.iter_child_nodes(n):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + c.name
                if not isinstance(c, ast.ClassDef):
                    out.append((c.lineno, c.end_lineno, name))
                walk(c, name + ".")
            else:
                walk(c, prefix)
    walk(tree, "")
    return out


def scope_of(spans: list, line: int) -> str:
    inner = [s for s in spans if s[0] <= line <= s[1]]
    return max(inner, key=lambda s: s[0])[2] if inner else "<module>"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="surrogateescape") if p.is_file() else ""


def noncode(text: str) -> set:
    """The line numbers of text that are not code: blank, comment-only, or in a docstring (a string
    that is a statement of its own). If text does not parse, blank and comment-only lines."""
    out = {i for i, l in enumerate(text.splitlines(), 1) if not l.strip() or l.lstrip().startswith("#")}
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return out
    for n in ast.walk(tree):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
            out.update(range(n.lineno, n.end_lineno + 1))
    return out


def canonical(text: str) -> str:
    """text as code only: docstrings dropped, then unparsed (no comments, one formatting)."""
    tree = ast.parse(text)
    for n in ast.walk(tree):
        body = getattr(n, "body", None)
        if isinstance(body, list):
            kept = [b for b in body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant)
                                            and isinstance(b.value.value, str))]
            n.body = kept or [ast.Pass()]
    return ast.unparse(tree) + "\n"


def ast_actions(tb: str, ta: str) -> int:
    """GumTree's edit actions between the canonical code of two texts ("" = no file), or None
    while GumTree has not been run on the pair: the pair is then written under GUMTREE for
    `scripts/rq3/patch_quality.py gumtree`."""
    a, b = canonical(tb) if tb else "", canonical(ta) if ta else ""
    d = GUMTREE / f"{sha(a)}_{sha(b)}"
    out = d / "actions.json"
    if out.is_file() and out.stat().st_size:
        return len(json.loads(out.read_text())["actions"])
    d.mkdir(parents=True, exist_ok=True)
    (d / "before.py").write_text(a, encoding="utf-8", errors="surrogateescape")
    (d / "after.py").write_text(b, encoding="utf-8", errors="surrogateescape")
    return None


def patch_measures(before: Path, after: Path, cache: Cache, work: Path) -> dict:
    """Every measure of one patch: before and after are trees; their views are diffed. The line
    measures of source files count code lines (noncode()); la_all and ld_all count every line, and
    a source file whose change touches no code line counts in src_doc_files only."""
    vb, va = work / "vb", work / "va"
    view(before, vb)
    view(after, va)
    files = parse_u0(git_diff(Path("vb"), Path("va"), work), strip=2)
    m = {"files_changed": 0, "src_files": 0, "src_dirs": 0, "src_hunks": 0, "la": 0, "ld": 0,
         "entropy": 0.0, "src_functions": 0, "la_all": 0, "ld_all": 0, "src_doc_files": 0,
         "dep_files": 0, "dep_lines": 0, "other_files": 0, "other_lines": 0, "lock_files": 0,
         "parse_errors": 0}
    deltas = dict.fromkeys(("cc", "cognitive", "sloc", "halstead_volume") + DEFENSIVE, 0)
    mi_deltas, churn, dirs, scopes = [], [], set(), set()
    src_texts, actions = [], []
    for f in files:
        k = kind_of(f["path"])
        if k == "built":
            continue
        m["files_changed"] += 1
        lines = sum(len(h["added"]) + len(h["removed"]) for h in f["hunks"])
        if k == "lock":
            m["lock_files"] += 1
            continue
        if k in ("dependency", "other"):
            m[f"{'dep' if k == 'dependency' else 'other'}_files"] += 1
            m[f"{'dep' if k == 'dependency' else 'other'}_lines"] += lines
            continue
        tb, ta = read(vb / f["old"]) if f["old"] else "", read(va / f["new"]) if f["new"] else ""
        nb, na = noncode(tb), noncode(ta)
        code = [([n for n, _ in h["removed"] if n not in nb], [n for n, _ in h["added"] if n not in na])
                for h in f["hunks"]]
        m["la_all"] += sum(len(h["added"]) for h in f["hunks"])
        m["ld_all"] += sum(len(h["removed"]) for h in f["hunks"])
        mb = cache.measures(tb) if f["old"] else {}
        ma = cache.measures(ta) if f["new"] else {}
        parsed = not (mb.get("parse_error") or ma.get("parse_error"))
        if parsed:
            src_texts.append((tb if f["old"] else None, ta if f["new"] else None))
        changed = sum(len(r) + len(a) for r, a in code)
        if not changed:
            m["src_doc_files"] += 1
            continue
        m["src_files"] += 1
        m["src_hunks"] += sum(1 for r, a in code if r or a)
        m["ld"] += sum(len(r) for r, _ in code)
        m["la"] += sum(len(a) for _, a in code)
        churn.append(changed)
        dirs.add(str(Path(f["path"]).parent))
        if not parsed:
            m["parse_errors"] += 1
            continue
        for key in deltas:
            deltas[key] += ma.get(key, 0) - mb.get(key, 0)
        if f["old"] and f["new"]:
            mi_deltas.append(ma["mi"] - mb["mi"])
        actions.append(ast_actions(tb if f["old"] else "", ta if f["new"] else ""))
        sb = enclosing(ast.parse(tb)) if f["old"] else []
        sa = enclosing(ast.parse(ta)) if f["new"] else []
        for r, a in code:
            scopes.update((f["path"], scope_of(sb, n)) for n in r)
            scopes.update((f["path"], scope_of(sa, n)) for n in a)
    m["churn"] = m["la"] + m["ld"]
    m["src_dirs"] = len(dirs)
    m["src_functions"] = len(scopes)
    total = sum(churn)
    m["entropy"] = round(-sum(c / total * math.log2(c / total) for c in churn if c), 4) + 0.0 if total else 0.0
    m.update({f"d_{k}": round(v, 3) for k, v in deltas.items()})
    m["d_mi_mean"] = round(sum(mi_deltas) / len(mi_deltas), 3) if mi_deltas else ""
    m["mi_files"] = len(mi_deltas)
    m["ast_actions"] = "" if None in actions else sum(actions)
    m["_src_texts"] = src_texts                    # Pylint is counted after the batch run (lint_delta)
    m["_files"] = files
    return m


def lint_delta(m: dict, cache: Cache) -> None:
    """Pylint messages the patch adds and removes, over its source files, per symbol."""
    added = removed = 0
    by = {}
    for tb, ta in m.pop("_src_texts"):
        pb = cache.pylint(tb) if tb is not None else {}
        pa = cache.pylint(ta) if ta is not None else {}
        for s in set(pb) | set(pa):
            d = pa.get(s, 0) - pb.get(s, 0)
            if d:
                by[s] = by.get(s, 0) + d
            added += max(0, d)
            removed += max(0, -d)
    m["pylint_added"], m["pylint_removed"] = added, removed
    m["pylint_net"] = added - removed
    m["pylint_by_symbol"] = json.dumps(dict(sorted(by.items())), sort_keys=True)


def file_sets(files: list) -> dict:
    """The files a patch changes (raw tree paths, build artifacts out), by status."""
    out = {"changed": set(), "added": set(), "deleted": set()}
    for f in files:
        if kind_of(f["path"]) == "built":
            continue
        p = f["path"][:-3] if f["path"].endswith(".ipynb.py") else f["path"]
        out["changed"].add(p)
        if f["status"] == "A":
            out["added"].add(p)
        elif f["status"] == "D":
            out["deleted"].add(p)
    return out


# ---------------------------------------------------------------- RQ2's reach, for the files the developer left

RQ1_ISSUES = ROOT / "results" / "rq1" / "bc_issues.csv"
RQ1_PAIRS = ROOT / "data" / "rq1" / "pairs.csv"
RQ1_MODULES = ROOT / "data" / "rq1" / "library_modules.csv"
_BROKEN = {}


def lock_version(task: str, side: str, dist: str):
    """The library's version in a lock of the subject (before_old / after_new). Qiskit's core is
    qiskit-terra while the qiskit package was a metapackage, and RQ1 numbers Qiskit's releases by
    the core (task 15: qiskit 0.30.1 / 0.37.0 are terra 0.18.3 / 0.21.0); Cirq's is cirq-core once
    cirq became a metapackage (task 13: cirq 0.13.1 is installed as cirq-core)."""
    text = (BENCH / "subjects" / task / "locks" / f"{side}.txt").read_text(encoding="utf-8")
    pins = dict(re.findall(r"(?im)^([A-Za-z0-9_.\-]+)==([^\s;]+)", text))
    pins = {norm(k): v for k, v in pins.items()}
    if dist == "qiskit" and "qiskit-terra" in pins:
        return pins["qiskit-terra"]
    return pins.get(norm(dist)) or pins.get(norm(dist) + "-core")


def broken_apis(task: str) -> tuple:
    """-> (project, roots, [(owner, member, module, offered)]): the breaking changes RQ1 detects in
    the task's library over the release pairs between its two versions (old < post release <= new),
    as RQ2 matches them (library_model.messages.bc_identifiers; changes it cannot parse are left
    out, as in RQ2)."""
    if task in _BROKEN:
        return _BROKEN[task]
    import pandas as pd
    from packaging.version import Version
    from library_model.messages import bc_identifiers
    subject = json.loads((BENCH / "subjects" / task / "subject.json").read_text(encoding="utf-8"))
    project, dist = subject["project"], subject["dist"]
    old, new = Version(lock_version(task, "before_old", dist)), Version(lock_version(task, "after_new", dist))
    pairs = pd.read_csv(RQ1_PAIRS)
    pairs = pairs[pairs.project == project]
    nos = {r.pair_no for r in pairs.itertuples() if old < Version(str(r.post_release).lstrip("v")) <= new}
    issues = pd.read_csv(RQ1_ISSUES)
    issues = issues[(issues.project == project) & issues.pair_no.isin(nos) & issues.module.notna()]
    out = []
    for r in issues.itertuples():
        owner, member = bc_identifiers(r._asdict())
        if member is None:
            continue
        offered = frozenset(set(str(r.offered_before).split("|")) - {"", "nan"})
        out.append((owner, member, r.module, offered))
    mods = pd.read_csv(RQ1_MODULES)
    roots = set(mods[mods.project == project]["search_root"])
    _BROKEN[task] = (project, roots, out, sorted(nos))
    return _BROKEN[task]


def reached(task: str, path: str, text: str) -> list:
    """The breaking changes of broken_apis(task) that a file names, at RQ2's level L1
    (impact_analyzer.match), as owner.member."""
    from impact_analyzer import Usage, match
    _, roots, apis, _ = broken_apis(task)
    if not any(r in text for r in roots):
        return []
    u = Usage()
    try:
        u.feed(text, roots, {})
    except SyntaxError:
        return []
    u = u.index()
    return sorted({f"{o}.{m}" if o else m for o, m, mod, off in apis if match(u, o, m, mod, off) == "L1"})


def before_text(task: str, path: str) -> str:
    """The file as the agent was handed it ("" if it was not there), a notebook as its code."""
    from impact_analyzer import read_source
    p = INPUT / task / "client" / path
    return read_source(p) if p.is_file() else ""


def extra_kind(task: str, gt: dict, path: str) -> str:
    """Why the agent may have changed a file the developer's migration leaves:
    developer_missed  the ground truth records a site there that the developer did not migrate
    reaches_bc        a source file that names (RQ2, L1) a breaking change RQ1 detects in the range
    dependency        a dependency declaration (DEPS)
    other             anything else"""
    if any(m.get("file") == path for m in gt.get("developer_missed", [])):
        return "developer_missed"
    k = kind_of(path)
    if k == "dependency":
        return "dependency"
    if k == "source" and reached(task, path, before_text(task, path)):
        return "reaches_bc"
    return "other"


EXTRA_KINDS = ("developer_missed", "reaches_bc", "dependency", "other")


def against(agent: dict, dev: dict, task: str) -> dict:
    """The agent's files against the developer's migration's, and why it touched the others."""
    gt = json.loads((ANSWER / task / "ground_truth.json").read_text(encoding="utf-8"))
    a, d = agent["changed"], dev["changed"]
    both = a & d
    tests = {p for p in a if TEST_PATH.search(p)}
    extra = {p: extra_kind(task, gt, p) for p in sorted(a - d)}
    out = {"file_precision": round(len(both) / len(a), 4) if a else "",
           "file_recall": round(len(both) / len(d), 4) if d else "",
           "file_jaccard": round(len(both) / len(a | d), 4) if a | d else "",
           "files_not_in_dev": len(a - d), "files_missed": len(d - a),
           "added_files": len(agent["added"]), "added_not_in_dev": len(agent["added"] - dev["added"]),
           "deleted_files": len(agent["deleted"]), "deleted_not_in_dev": len(agent["deleted"] - dev["deleted"]),
           "test_files": len(tests), "test_files_not_in_dev": len(tests - d)}
    out.update({f"extra_{k}": sum(v == k for v in extra.values()) for k in EXTRA_KINDS})
    out["extra_paths"] = ";".join(f"{p}={k}" for p, k in extra.items())
    out["missed_paths"] = ";".join(sorted(d - a))
    return out


def dev_reach(task: str, dev: dict) -> dict:
    """How many of the developer's migrated source files name a breaking change of the range
    (RQ2, L1): how far reaches_bc can be trusted to point at code that needs migrating."""
    src = [p for p in dev["changed"] if kind_of(p) == "source" and p not in dev["added"]]
    hit = [p for p in src if reached(task, p, before_text(task, p))]
    _, _, apis, nos = broken_apis(task)
    return {"dev_src_files": len(src), "dev_src_reach": len(hit), "rq1_pairs": len(nos), "rq1_changes": len(apis)}


# ---------------------------------------------------------------- deprecated APIs the migrated code calls

DEPRECATIONS = QUALITY / "deprecations.csv"
# shown every time, whatever a library or Python's defaults would filter (DeprecationWarning is
# hidden outside __main__ by default)
WARN_ENV = "always::DeprecationWarning,always::PendingDeprecationWarning,always::FutureWarning"
WARNING_LINE = re.compile(r"^\s*(?P<file>[^\s:][^:\n]*):(?P<line>\d+): "
                          r"(?P<cat>\w*(?:DeprecationWarning|FutureWarning)): (?P<msg>.*)$", re.M)
LIBRARY_PATH = re.compile(r"site-packages|dist-packages|^/usr/|^/venv/|^/opt/|^<")
CLIENT_ROOT = "/w/"            # where the sandbox mounts the client's tree (benchmark.py)
DEP_HEAD = ["model", "run", "task", "status", "environment", "commands", "commands_failed",
            "deprecation_sites", "deprecation_messages", "warnings"]


def client_warnings(text: str) -> list:
    """The deprecation warnings in a command's output that Python attributes to the client's code
    (not to a library: the warning's location is outside site-packages and the interpreter),
    as (category, file, line, message)."""
    out = []
    for m in WARNING_LINE.finditer(text):
        if not LIBRARY_PATH.search(m["file"]):
            out.append((m["cat"], m["file"], int(m["line"]), " ".join(m["msg"].split())))
    return out


def hunk_regions(before: Path, after: Path, work: Path) -> list:
    """[(old path, its lines, new path, its lines)] per hunk of the change from before to after: the
    lines the hunk removes and adds (where it removes or adds none, its place), with NEAR lines of
    slack (a warning may point at another line of the statement the hunk edits)."""
    vb, va = work / "vb", work / "va"
    view(before, vb)
    view(after, va)
    out = []
    for f in parse_u0(git_diff(Path("vb"), Path("va"), work), strip=2):
        for h in f["hunks"]:
            old = site_lines([n for n, _ in h["removed"]] or [h["old"]]) if f["old"] else set()
            new = site_lines([n for n, _ in h["added"]] or [h["new"]]) if f["new"] else set()
            out.append((f["old"], old, f["new"], new))
    return out


def added_warnings(before: list, after: list, regions: list) -> list:
    """The client warnings (category, file, line, message) of after that a change adds: per file,
    those at the lines its hunks add (hunk_regions) beyond the ones with the same category and
    message that before has at the lines they remove (per file, not per hunk: the slack of
    neighbouring hunks overlaps)."""
    old, new = collections.defaultdict(set), collections.defaultdict(set)
    for old_path, old_lines, new_path, new_lines in regions:
        if old_path:
            old[old_path] |= old_lines
        if new_path:
            new[new_path] |= new_lines
    added = []
    for path, lines in new.items():
        left = collections.Counter((s[0], s[3]) for s in before
                                   if s[1] == CLIENT_ROOT + path and s[2] in old.get(path, ()))
        for s in after:
            if s[1] == CLIENT_ROOT + path and s[2] in lines:
                if left[(s[0], s[3])]:
                    left[(s[0], s[3])] -= 1
                else:
                    added.append(s)
    return added


def run_with_warnings(model: str, run: str, task: str, work: Path) -> dict:
    """Run the task's validation commands on a patch's tree (the developer's migration, or a
    correct run) or on the client before either (model "before": what a patch adds is measured
    against it) in a fresh sandbox of the new environment, every deprecation warning shown, and
    count the ones raised from the client's code. The run gets the before_new environment and the
    installs it declared, as its rerun did (rerun.json); the developer's migration gets the
    after_new environment, the one the developer's own fix ran in (some fixes add a package); the
    client before them gets before_new."""
    import copy
    from . import judge
    task_spec = json.loads((ROOT / "data" / "rq3" / "tasks" / f"{task}.json").read_text(encoding="utf-8"))
    tree = work / "tree"
    if tree.exists():
        shutil.rmtree(tree)
    p = copy.deepcopy(judge.plan(task_spec, "before_new"))
    if model == "developer":
        developer_tree(task, tree)
        p["sandbox"] = copy.deepcopy(judge.plan(task_spec, "after_new")["sandbox"])
        extra, env = [], "after_new"
    elif model == "before":
        copy_tree(INPUT / task / "client", tree)
        extra, env = [], "before_new"
    else:
        agent_tree(model, run, tree)
        extra = json.loads((ARCHIVE / model / run / "rerun.json").read_text()).get("extra_installs") or []
        env = "before_new"
    p["sandbox"]["environment"] = dict(p["sandbox"]["environment"], PYTHONWARNINGS=WARN_ENV)
    label = f"quality/{model}/{run}"
    out = judge.run_side(task_spec, label, p, source=tree, extra=extra)
    found = []
    for r in out["runs"]:
        found += client_warnings(Path(r["output_file"]).read_text(errors="replace"))
    sites = sorted(set(found))
    return {"model": model, "run": run, "task": task, "status": out.get("status"), "environment": env,
            "commands": len(out["runs"]), "commands_failed": sum(1 for r in out["runs"] if r["exit_code"]),
            "deprecation_sites": len(sites), "deprecation_messages": len({(c, m) for c, _, _, m in sites}),
            "warnings": json.dumps(sites, ensure_ascii=False)}

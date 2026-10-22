"""Run one migration window under the three conditions, each in a fresh container.

  A  before tree, library at the old version, environment as before/ declares   (run twice)
  B  before tree, library at the new version, environment as after/ declares
  C  after tree,  library at the new version, environment as after/ declares

B uses the developer's new environment, not the old one with the library
swapped: if the before tree already runs there, the developer's code changes
were not what the upgrade needed, and the window is not a code migration.

Every requirement the developer left open is resolved as of the commit date
(uv --exclude-newer); the result is frozen to name==version and kept as the
window's lock. Programs come first (scripts, then notebooks); importing the
package is the weaker fallback, and the test suite the last one.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import time
import uuid
import warnings
from pathlib import Path

import pandas as pd
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version

import compare
import manifests
import pypi
import trees

warnings.filterwarnings("ignore", category=SyntaxWarning)   # client sources with bad escapes

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT.parent / "rq3_work"
TOOLS = Path(__file__).resolve().parent / "incontainer"
# bookworm-based (glibc 2.36); see rq3_work/images/Dockerfile. 3.7 because
# the 2019-20 windows pin wheels that stop there (tensorflow 2.1, torch 1.3+cpu)
IMAGES = {v: f"rq3v3-py:{v}" for v in ("3.7", "3.8", "3.9", "3.10", "3.11", "3.12")}
# What importing the library means, per distribution; layouts newest first
# (qiskit-aer before 0.11 lived at qiskit.providers.aer). Each side checks that
# this imports before any client code runs.
TARGET_MODULES = {
    "qiskit": ["qiskit"], "qiskit-terra": ["qiskit"], "pennylane": ["pennylane"],
    "qiskit-aer": ["qiskit_aer", "qiskit.providers.aer"],
    "qiskit-aer-gpu": ["qiskit_aer", "qiskit.providers.aer"],
    "amazon-braket-sdk": ["braket.circuits"], "cirq": ["cirq"], "cirq-core": ["cirq"],
    "dimod": ["dimod"], "dwave-system": ["dwave.system"], "dwave-cloud-client": ["dwave.cloud"],
    "dwave-networkx": ["dwave_networkx"], "dwave-graphs": ["dwave.graphs", "dwave_networkx"],
    "qutip": ["qutip"], "openfermion": ["openfermion"], "simulaqron": ["simulaqron"],
    "mqt-ddsim": ["mqt.ddsim"], "mqt-qmap": ["mqt.qmap"], "mitiq": ["mitiq"],
}
PY_RELEASED = {"3.7": "2018-06-27", "3.8": "2019-10-14", "3.9": "2020-10-05", "3.10": "2021-10-04",
               "3.11": "2022-10-24", "3.12": "2023-10-02"}

_mods = pd.read_csv(ROOT / "data" / "corpus" / "library_modules.csv")
MODULES = {p: sorted(set(g["module"])) for p, g in _mods.groupby("project")}

MOD2DIST = {
    "sklearn": "scikit-learn", "cv2": "opencv-python", "PIL": "pillow", "yaml": "pyyaml",
    "bs4": "beautifulsoup4", "skimage": "scikit-image", "Crypto": "pycryptodome",
    "dotenv": "python-dotenv", "attr": "attrs", "IPython": "ipython", "dateutil": "python-dateutil",
    "jwt": "pyjwt", "serial": "pyserial", "docx": "python-docx", "git": "gitpython",
    "igraph": "python-igraph", "community": "python-louvain", "mpl_toolkits": "matplotlib",
    "google.protobuf": "protobuf", "braket": "amazon-braket-sdk", "dwave.samplers": "dwave-samplers",
    "dwave.cloud": "dwave-cloud-client", "dwave.system": "dwave-system", "dwave_networkx": "dwave-networkx",
    "dwave.preprocessing": "dwave-preprocessing", "dwave.inspector": "dwave-inspector",
    "pyqubo": "pyqubo", "tensorflow": "tensorflow", "torch": "torch", "Bio": "biopython",
    "pennylane_lightning": "pennylane-lightning", "pennylane_qiskit": "pennylane-qiskit",
    "qiskit_aer": "qiskit-aer", "qiskit_ibm_runtime": "qiskit-ibm-runtime",
    "qiskit_ibm_provider": "qiskit-ibm-provider", "qiskit_algorithms": "qiskit-algorithms",
    "qiskit_optimization": "qiskit-optimization", "qiskit_nature": "qiskit-nature",
    "qiskit_machine_learning": "qiskit-machine-learning", "qiskit_finance": "qiskit-finance",
    "qiskit_experiments": "qiskit-experiments", "qiskit_ibmq_provider": "qiskit-ibmq-provider",
    "mqt": "mqt-core", "cirq_google": "cirq-google", "openfermionpyscf": "openfermionpyscf",
    "tqdm": "tqdm", "seaborn": "seaborn", "pandas": "pandas", "scipy": "scipy",
    "networkx": "networkx", "sympy": "sympy", "pylatexenc": "pylatexenc", "pkg_resources": "setuptools",
    "pysat": "python-sat", "umap": "umap-learn",
}

# The first pipeline's import -> distribution map (benchmark_runner.PIP_NAME, recovered
# from its bytecode), merged under ours.
_PIP_NAME = Path("/tmp/claude-1000/-home-usr-workspace-quantum-breaking-change-analysis/"
                 "5882e7ee-3840-4a12-a3ba-cadd50159905/scratchpad/pyc_archaeology/pip_name_map.json")
if _PIP_NAME.exists():
    for k, v in json.loads(_PIP_NAME.read_text())["PIP_NAME"].items():
        if "<" not in v:
            MOD2DIST.setdefault(k, v)

SKIP_DIRS = {".git", "venv", ".venv", "env", ".env", "site-packages", "build", "dist", "node_modules",
             "__pycache__", ".tox", ".eggs", "docs", "doc", ".ipynb_checkpoints", ".github"}
NOT_ENTRY = re.compile(r"(^|/)(setup|setup_\w+|conftest|conf|_config|versioneer|_version|manage|noxfile|"
                       r"tasks|fabfile|__init__|__main__)\.py$", re.I)
PLUMBING = re.compile(r"(^|/)[\w.]*(config|logging|settings|constants|paths|registry|require|metas?|schema|"
                      r"types?|enums?|exceptions?|errors?|_?import|export|loader|utils?|helpers?)[\w.]*\.py$", re.I)
ACCOUNT = re.compile(r"IBMQ\.|QiskitRuntimeService\(|IBMProvider\(|least_busy|save_account|DWaveSampler\(|"
                     r"LeapHybrid|AwsDevice\(|AwsQuantumTask")
TEST_RE = re.compile(r"(^|/)(tests?|testing)(/|$)|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$")
INPUT_RE = re.compile(r"\binput\s*\(|getpass|sys\.argv\[\s*[1-9]|IBMQ\.(load|enable)_account|save_account|"
                      r"AwsSession|api_key|API_KEY|token\s*=\s*['\"]")


# ------------------------------------------------------------------ the tree

def walk_files(tree):
    for dp, dn, fn in os.walk(tree):
        # a committed virtualenv is not client code (the first pipeline offered a
        # venv's pip-review script, under a directory named `Microsoft/`, as an entry)
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith(".")
                 and not os.path.exists(os.path.join(dp, d, "pyvenv.cfg"))
                 and not os.path.isdir(os.path.join(dp, d, "Lib", "site-packages"))]
        for f in fn:
            yield os.path.relpath(os.path.join(dp, f), tree)


def module_name(rel):
    parts = rel[:-3].split("/")
    if parts[0] == "src" and len(parts) > 1:
        parts = parts[1:]
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def run_as(tree, rel, t, imports):
    """(module, cwd) to run or import a .py file as part of its package, or None
    to take it by path.

    A file with relative imports is its dotted module from the root: `python
    path` gives it no package. One directly in src/ keeps the `src.` (with
    /w/src on the path, `program` alone is top-level again). A file that
    imports its own package by name, as a Braket hybrid job's
    `source_scripts/qaoa_large_problem.py` does with `from
    source_scripts.QNSPSA import QNSPSA`, runs from that package's parent; the
    named module has to be there, so `examples/cirq/x.py` importing cirq stays
    a plain script."""
    parts = rel[:-3].split("/")
    if parts[-1] == "__init__":
        return None
    if any(isinstance(n, ast.ImportFrom) and n.level > 0 for n in ast.walk(t)):
        if parts[0] == "src" and len(parts) > 2:
            parts = parts[1:]
        return ".".join(parts), ""
    for i in range(len(parts) - 2, 0, -1):          # nearest enclosing directory first
        if i == 1 and parts[0] == "src":
            break                                   # /w/src is on the path already
        for name in imports:
            sub = name.split(".")
            if sub[0] != parts[i] or len(sub) < 2:
                continue
            base = os.path.join(tree, *parts[:i], *sub[:2])
            if os.path.exists(base + ".py") or os.path.isdir(base):
                return ".".join(parts[i:]), "/".join(parts[:i])
    return None


def runas_of(tree, rel):
    try:
        t = ast.parse(open(os.path.join(tree, rel), encoding="utf-8", errors="replace").read())
    except (OSError, SyntaxError, ValueError, RecursionError):
        return None
    return run_as(tree, rel, t, imports_of(t))


def imports_of(node):
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            out.add(n.module)
            out |= {f"{n.module}.{a.name}" for a in n.names}
    return out


def hits_target(names, project):
    pre = MODULES[project]
    return any(n == p or n.startswith(p + ".") for n in names for p in pre)


def needs_cli_args(tree_ast):
    """argparse positionals (required unless nargs is ? or *, whatever their
    default says), or required=True options."""
    for n in ast.walk(tree_ast):
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_argument" and n.args:
            first = n.args[0]
            kws = {k.arg: k.value for k in n.keywords}
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                if not first.value.startswith("-"):
                    nargs = kws.get("nargs")
                    if not (isinstance(nargs, ast.Constant) and nargs.value in ("?", "*")):
                        return True
                req = kws.get("required")
                if isinstance(req, ast.Constant) and req.value is True:
                    return True
    return False


def is_script(tree_ast):
    for n in tree_ast.body:
        if isinstance(n, ast.If) and "__name__" in ast.dump(n.test):
            return True
        if isinstance(n, (ast.For, ast.While, ast.With)):
            return True
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
            return True
    return False


def scan(tree, project):
    """-> {rel: info} for .py and .ipynb files of the tree."""
    info = {}
    for rel in walk_files(tree):
        p = os.path.join(tree, rel)
        if rel.endswith(".py"):
            try:
                src = open(p, encoding="utf-8", errors="replace").read()
                t = ast.parse(src)
            except (SyntaxError, ValueError, RecursionError):
                continue
            imps = imports_of(t)
            info[rel] = {"kind": "py", "imports": imps, "script": is_script(t), "runas": run_as(tree, rel, t, imps),
                         "input": bool(INPUT_RE.search(src)) or needs_cli_args(t), "size": len(src),
                         "module": module_name(rel), "account": bool(ACCOUNT.search(src)),
                         "relative": any(isinstance(n, ast.ImportFrom) and n.level > 0 for n in ast.walk(t))}
        elif rel.endswith(".ipynb"):
            try:
                nb = json.load(open(p, encoding="utf-8"))
            except Exception:
                continue
            cells = nb.get("cells") or (nb.get("worksheets") or [{}])[0].get("cells", [])
            code = "\n".join("".join(c.get("source", "")) if isinstance(c.get("source"), list)
                             else c.get("source", "") for c in cells if c.get("cell_type") == "code")
            names = set(re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w.]*)", code, re.M))
            info[rel] = {"kind": "nb", "imports": names, "script": True,
                         "input": bool(INPUT_RE.search(code)), "size": len(code), "module": None,
                         "account": bool(ACCOUNT.search(code)), "relative": False}
    return info


def closure_uses(info, project):
    """rel -> (uses the library directly or through local modules, set of local files reached)."""
    by_mod = {v["module"]: k for k, v in info.items() if v["module"]}
    memo = {}

    def reach(rel, seen):
        if rel in memo:
            return memo[rel]
        seen = seen | {rel}
        files = {rel}
        for name in info[rel]["imports"]:
            parts = name.split(".")
            for i in range(len(parts), 0, -1):
                m = ".".join(parts[:i])
                if m in by_mod and by_mod[m] not in seen:
                    files |= reach(by_mod[m], seen)
                    break
        memo[rel] = files
        return files

    out = {}
    for rel in info:
        files = reach(rel, frozenset())
        out[rel] = (any(hits_target(info[f]["imports"], project) for f in files), files)
    return out


def discover_entries(tree, project, changed, max_entries=6):
    info = scan(tree, project)
    clo = closure_uses(info, project)
    progs, skipped = [], []
    for rel, v in info.items():
        if TEST_RE.search(rel) or NOT_ENTRY.search(rel) or not v["script"]:
            continue
        uses, files = clo[rel]
        if not uses:
            continue
        if v["input"]:
            skipped.append({"path": rel, "why": "needs input or credentials"})
            continue
        touched = bool(set(files) & changed)
        direct = hits_target(v["imports"], project)
        progs.append(((not touched, v["account"], not direct, bool(PLUMBING.search(rel)),
                       v["kind"] != "py", rel.count("/"), v["size"]), rel, v["kind"]))
    progs.sort()
    entries = []
    for i, (key, rel, k) in enumerate(progs[:max_entries]):
        e = {"id": f"e{i}", "mode": "script" if k == "py" else "notebook", "path": rel,
             "cwd": os.path.dirname(rel), "touches_change": not key[0], "wants_account": key[1]}
        if info[rel].get("runas"):
            e["as_module"], e["cwd"] = info[rel]["runas"]
        entries.append(e)
    mods = sorted((not bool(set(clo[r][1]) & changed), r.count("/"), r) for r, v in info.items()
                  if v["kind"] == "py" and v["module"] and not TEST_RE.search(r)
                  and not NOT_ENTRY.search(r) and hits_target(v["imports"], project))
    # Importing a module is the weaker oracle. Up to three modules the window
    # changed (or, failing that, one that uses the library) are offered; when no
    # program reaches the changed code they go first, so at least one entry
    # exercises what the developer migrated.
    imports = []
    for touched, _, r in mods:
        if len(imports) >= (3 if not touched else 1) or (imports and touched):
            break
        d = os.path.dirname(r)
        if info[r].get("runas"):
            mod, cwd = info[r]["runas"]
        elif d and not os.path.exists(os.path.join(tree, d, "__init__.py")):
            # a loose script directory: import the file the way its siblings do,
            # from its own directory, so `from neighbour import x` still resolves
            mod, cwd = os.path.basename(r)[:-3], d
        else:
            mod, cwd = info[r]["module"], ""
        if not any(e.get("path") == r for e in entries):
            imports.append({"mode": "import", "module": mod, "path": r, "cwd": cwd, "touches_change": not touched})
    if imports and imports[0]["touches_change"] and not any(e["touches_change"] for e in entries):
        entries = imports + entries
    else:
        entries = entries + imports
    entries = [e for e in entries if e is not None]
    for i, e in enumerate(entries):
        e["id"] = f"e{i}"
    if any(TEST_RE.search(r) and clo[r][0] for r in info if info[r]["kind"] == "py"):
        entries.append({"id": f"e{len(entries)}", "mode": "tests", "path": "", "cwd": "", "touches_change": True})
    return entries, skipped


# ------------------------------------------------------------------ declarations

def is_project(d):
    pp = d / "pyproject.toml"
    return (d / "setup.py").exists() or (pp.exists() and re.search(
        r"^\[(project|tool\.poetry|build-system)\]", pp.read_text(errors="replace"), re.M))


def project_home(tree, project_dir):
    """Where the project that a manifest belongs to lives: project_dir if it is
    one, else the nearest enclosing directory that is (doc/requirements.txt
    belongs to the package at the root), else None."""
    d, top = (Path(tree) / project_dir).resolve(), Path(tree).resolve()
    while True:
        if is_project(d):
            return str(d.relative_to(top)) if d != top else ""
        if d == top:
            return None
        d = d.parent


def declared_requirements(tree, project, project_dir):
    """Requirement lines the tree declares in project_dir, the library itself removed,
    with those of the enclosing project when project_dir is not one itself.
    -> (lines, requires-python specs, directory to install as the project or None)"""
    dists = set(manifests.DISTS[project])
    base = Path(tree) / project_dir
    home = project_home(tree, project_dir)
    lines, pyreqs, seen_files = [], [], set()

    def add_file(path):
        if path in seen_files or not path.exists():
            return
        seen_files.add(path)
        res = manifests.parse(path.name, path.read_text(errors="replace"))
        if res["pyreq"]:
            pyreqs.append(res["pyreq"])
        for r in res["reqs"]:
            if r.get("editable") or r.get("conda"):
                continue
            if r.get("name") in dists:
                continue
            lines.append(r["line"])
        for inc in res["includes"]:
            add_file((path.parent / inc).resolve())

    for name in manifests.MANIFESTS:
        add_file(base / name)
    if home is not None and Path(tree) / home != base:
        for name in manifests.MANIFESTS:
            add_file(Path(tree) / home / name)
    # de-duplicate exact repeats, keep order
    out = list(dict.fromkeys(l for l in lines if l))
    return out, pyreqs, home


def py_ok(pyver, spec):
    """Does some 3.x.y of this minor satisfy spec? A runtime pinned to
    `==3.11.11.*` is met by our 3.11, `>=3.8.1` by our 3.8."""
    try:
        ss = SpecifierSet(spec)
        return any(Version(f"{pyver}.{p}") in ss for p in range(0, 40))
    except (InvalidSpecifier, ValueError):
        return True


def release_python_ok(dist, version, pyver):
    for v, _, rp, _ in pypi.releases(dist):
        if v == Version(str(version)):
            return not rp or py_ok(pyver, rp)
    return True


def choose_pythons(before_date, pyreqs, releases):
    """Interpreters to try, best first.

    Allowed: by the declarations' requires-python and by every library release
    in `releases` [(dist, version)]. Preferred: the newest one released at
    least a year before the commit (developers lag the newest Python, and their pins lag further);
    then the remaining older ones, newest first; then the ones released within
    that year; anything released after the commit last. The caller keeps the
    first on which the whole declaration installs."""
    from datetime import date, timedelta
    allv = sorted(IMAGES, key=lambda v: Version(v), reverse=True)

    def fits(v, decl=True):
        return ((not decl or all(py_ok(v, r) for r in pyreqs))
                and all(release_python_ok(dist, rv, v) for dist, rv in releases))
    d = date.fromisoformat(before_date[:10])
    year_before = str(d - timedelta(days=365))
    # a requires-python no interpreter of ours meets is dropped, not obeyed
    ok = [v for v in allv if fits(v)] or [v for v in allv if fits(v, decl=False)]
    settled = [v for v in ok if PY_RELEASED[v] <= year_before]
    recent = [v for v in ok if year_before < PY_RELEASED[v] <= before_date[:10]]
    later = [v for v in reversed(ok) if PY_RELEASED[v] > before_date[:10]]
    return (settled + list(reversed(recent)) + later) or ["3.8"]


PY_TOO_OLD = re.compile(r"cannot import name '(StrEnum|Self|TypeAlias|ParamSpec|Concatenate|TypeGuard|"
                        r"LiteralString|Never|assert_never|reveal_type|override|UTC)' from '(enum|typing|datetime)'|"
                        r"No module named '(tomllib|graphlib|zoneinfo)'|"
                        r"name 'ExceptionGroup' is not defined|"
                        r"SyntaxError: invalid syntax.*\bmatch\b|unsupported operand type\(s\) for \|: 'type'")

PY_TOO_NEW = re.compile(r"No module named '(distutils|imp|asynchat|asyncore|smtpd)'|"
                        r"module 'importlib' has no attribute 'abc'|"
                        r"cannot import name '(Mapping|MutableMapping|Iterable|Sequence|Callable)' from 'collections'|"
                        r"module 'asyncio' has no attribute 'coroutine'|"
                        r"module 'inspect' has no attribute 'getargspec'|"
                        r"'(SafeConfigParser|_Feature)'|configparser.*SafeConfigParser")


# ------------------------------------------------------------------ containers

MEM_FLOOR_GB = 6     # a container may grow to 3g; leave room for the one starting now


def wait_for_memory():
    """Docker shares the WSL VM's RAM with everything else on it (another
    session's containers among them): hold a new container until there is
    room for it."""
    while True:
        try:
            with open("/proc/meminfo") as fh:
                avail = next(int(l.split()[1]) for l in fh if l.startswith("MemAvailable:")) / 2**20
        except (OSError, StopIteration):
            return
        if avail >= MEM_FLOOR_GB:
            return
        time.sleep(20)


def run_side(name, outdir, tree, job, image):
    wait_for_memory()
    od = Path(outdir) / name
    od.mkdir(parents=True, exist_ok=True)
    spec = od / "spec"
    spec.mkdir(exist_ok=True)
    (spec / "job.json").write_text(json.dumps(job, indent=1))
    t0 = time.time()
    cname = f"rq3v2-{uuid.uuid4().hex[:12]}"
    cmd = ["docker", "run", "--rm", "--name", cname, "--label", "rq3v2=1",
           "--memory", "3g", "--memory-swap", "3g", "--cpus", "2", "--shm-size", "1g",
           "-v", f"{tree}:/src:ro", "-v", f"{spec}:/spec:ro", "-v", f"{od}:/out",
           # one uv cache root per interpreter: downloads are shared (shared/,
           # symlinked in), wheels built from sdists are not. A wheel built on
           # 3.8 from multiprocess 0.70.9's sdist (setup.py picks the source by
           # the building Python) is tagged py3 and was reused on 3.7.
           "-v", f"{TOOLS}:/rq3tools:ro", "-v", "rq3v2-uvcache:/cache",
           "-e", f"UV_CACHE_DIR=/cache/py{image.rsplit(':', 1)[-1]}",
           # wheels of sdists pip installs and uv refuses (see its README)
           "-v", f"{WORK / 'wheelhouse'}:/wheelhouse:ro",
           image, "python", "/rq3tools/run_side.py"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=job.get("container_timeout", 5400))
        out, err = p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        # killing `docker run` does not stop the container; the first pipeline
        # left 231 of them alive for twelve hours
        subprocess.run(["docker", "kill", cname], capture_output=True)
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = "container timeout"
        p = None
    (od / "container.log").write_text(out[-200000:] + "\n--- stderr ---\n" + err[-50000:])
    res = json.loads((od / "result.json").read_text()) if (od / "result.json").exists() else \
        {"env": {"error": f"container exited {p.returncode if p else 'timeout'} without a result"}}
    res["secs"] = round(time.time() - t0)
    return res


def tree_spec(repo, sha, spec_path, project):
    """-> (dist, spec, path, kind) the commit itself declares for the library, or
    None when it does not declare it. An exact pin (== or ~=) wins, from spec_path
    first, then the other manifests beside it and at the root; failing that a
    range or a bare name, in the same order, which is resolved by the commit's
    date like any other open requirement (the user's rule, 2026-10-12).

    The window record's spec is the version history's reading and can be stale:
    the operator may have changed with the number kept (purplecaffeine's
    qiskit==0.43.0 became >=0.43.0), or the line been removed (qdao declared
    qiskit only through qiskit-aer), so 110 of 1,033 windows were run on a
    version their before commit did not declare."""
    bare = trees.bare(repo)
    d = os.path.dirname(spec_path)
    paths = [spec_path] + [os.path.join(d, m) for m in manifests.MANIFESTS] + list(manifests.MANIFESTS)
    files = {}
    for path in dict.fromkeys(p for p in paths if p):
        r = subprocess.run(["git", "-C", str(bare), "show", f"{sha}:{path}"], capture_output=True, text=True,
                           errors="replace")
        if r.returncode == 0:
            files[path] = r.stdout
    found = []
    for k, path in enumerate(files):
        try:
            found += [(k,) + t for t in manifests.target_specs({path: files[path]}, project)]
        except Exception:
            continue
    if not found:
        return None
    pinned = [f for f in found if f[4] in ("==", "~=")]
    k, path, dist, spec, kind = min(pinned or found, key=lambda f: f[0])
    return dist, spec, path, kind


def lower_bound(spec):
    """`>=0.43.0` and `>=1.3.1,<2.0` -> `==0.43.0`, `==1.3.1`: the version the
    developer declared as the least that works (the user's rule, 2026-10-12, for
    the old side). A spec with no `>=` is returned as it is and resolved by date."""
    try:
        lows = [Version(x.version) for x in SpecifierSet(spec) if x.operator == ">="]
    except (InvalidSpecifier, ValueError):
        return spec
    return f"=={max(lows)}" if lows else spec


def run_window(w, outdir, pythons=None, max_entries=3, timeout=300):
    """w: dict(project, repo, dist, before_sha, after_sha, before_date, after_date,
    old_spec, new_spec, spec_path). -> summary dict (also written to outdir/window.json)."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    summary = {"window": w}
    # what the two commits declare, read from them, not the window record
    bdecl = tree_spec(w["repo"], w["before_sha"], w.get("spec_path", ""), w["project"])
    adecl = tree_spec(w["repo"], w["after_sha"], w.get("spec_path", ""), w["project"])
    if bdecl is None and w.get("old_spec_override"):
        # the commit declares the library only through another package; the
        # version is chosen by hand to satisfy that package (qdao: qiskit-aer
        # 0.13.0 needs qiskit>=0.44.0) and recorded as such
        bdecl = (w["dist"], w["old_spec_override"], "override", "==")
    summary["declared"] = {"before": bdecl, "after": adecl, "record": [w.get("old_spec"), w.get("new_spec")]}
    if bdecl and bdecl[3] == "range":
        summary["declared"]["before_applied"] = lower_bound(bdecl[1])
        bdecl = (bdecl[0], lower_bound(bdecl[1]), bdecl[2], bdecl[3])
    if bdecl is None or adecl is None:
        summary["verdict"] = "undeclared"
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    w = dict(w, dist=bdecl[0], old_spec=bdecl[1], to_dist=adecl[0], new_spec=adecl[1])
    summary["window"] = w
    to_dist = w.get("to_dist") or w["dist"]          # qiskit-terra 0.x -> qiskit 1.x changes the name
    old_v = pypi.resolve(w["dist"], w["old_spec"], w["before_date"])
    new_v = pypi.resolve(to_dist, w["new_spec"], w["after_date"])
    summary["old_version"], summary["new_version"] = str(old_v), str(new_v)
    if old_v is None or new_v is None or (old_v == new_v and to_dist == w["dist"]):
        # None: the pin names no release PyPI has (catalyst pins nightly
        # pennylane 0.38.0.dev11, published elsewhere)
        summary["verdict"] = "unresolved" if old_v is None or new_v is None else "no_upgrade"
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    tb = trees.materialise(w["repo"], w["before_sha"])
    ta = trees.materialise(w["repo"], w["after_sha"])
    changed = set(trees.git(trees.bare(w["repo"]), "diff", "--name-only", w["before_sha"],
                            w["after_sha"]).stdout.split())
    pdir = os.path.dirname(w.get("spec_path", ""))
    req_b, pyr_b, home_b = declared_requirements(tb, w["project"], pdir)
    req_a, pyr_a, home_a = declared_requirements(ta, w["project"], pdir)
    inst_b, inst_a = home_b is not None, home_a is not None
    entries, skipped = discover_entries(tb, w["project"], changed, max_entries)
    summary.update({"entries": entries, "skipped_entries": skipped, "changed_files": len(changed),
                    "declared_before": req_b, "declared_after": req_a})
    if not entries:
        summary["verdict"] = "no_entry"
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    target_imports = sorted({m.split(".")[0] for m in MODULES[w["project"]]})
    common = {"target_dist": w["dist"], "module_to_dist": MOD2DIST, "target_imports": target_imports,
              "target_modules": TARGET_MODULES.get(w["dist"]), "timeout": timeout,
              "pythonpath": ["src"] if (Path(tb) / "src").is_dir() else []}
    # 1. the interpreter: the first that holds the before declaration whole, the
    #    library pin included without forcing it. The old side's interpreter
    #    answers to the old release only; the new side keeps it if it can.
    pys = pythons or choose_pythons(w["before_date"], pyr_b, [(w["dist"], old_v)])
    jobA = dict(common, date=w["before_date"], target_version=str(old_v), requirements=req_b,
                install_project=inst_b, project_dir=home_b or "", entries=entries, repeat=2, want_ok=3)
    #    The old side itself is the first candidate's probe: when the
    #    declaration installs whole there (most windows), it goes on to run the
    #    entries, and no separate install is spent on asking. When it does not,
    #    it stops before the entries and the other candidates are probed.
    first = run_side("A_before_old", outdir, tb, dict(jobA, stop_unless_whole=True, quick=True), IMAGES[pys[0]])
    probes = [probe_record(pys[0], first)]
    if whole(probes[0]):
        py, A = pys[0], first
    else:
        shutil.rmtree(outdir / f"probe_py{pys[0]}", ignore_errors=True)
        (outdir / "A_before_old").rename(outdir / f"probe_py{pys[0]}")
        py, more = probe_pythons(pys, "probe_py", outdir, tb, jobA, skip_quick=1)
        probes += more
        A = None
    summary["python_probes"] = probes
    # 2. the old side; if every entry dies of the interpreter being too new for
    #    the code, step down once or twice
    tried = []
    for k in range(3):
        tried.append(py)
        if A is None or k > 0:
            A = run_side("A_before_old", outdir, tb, jobA, IMAGES[py])
        ents = A.get("entries", [])
        if "error" in A.get("env", {}) or any(e["runs"] and e["runs"][0]["rc"] == 0 for e in ents):
            break
        text = [e["runs"][0]["stderr"] + e["runs"][0]["stdout"] for e in ents if e["runs"]]
        if any(PY_TOO_OLD.search(t) for t in text):
            # the code is newer than the interpreter (enum.StrEnum is 3.11+): step up
            step = sorted((v for v in pys if Version(v) > Version(py) and v not in tried), key=Version)
        elif any(PY_TOO_NEW.search(t) for t in text):
            step = [v for v in pys if Version(v) < Version(py) and v not in tried]
        else:
            break
        if not step:
            break
        py = step[0]
    summary["pythons_tried"] = tried
    summary["python"] = py
    summary["A"] = slim(A)
    if "error" in A.get("env", {}):
        summary["verdict"] = "old_env_fails"
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    ok_ids = {e["id"] for e in A.get("entries", []) if e["runs"] and e["runs"][0]["rc"] == 0}
    entries = [e for e in entries if e["id"] in ok_ids]
    if not entries:
        summary["verdict"] = "old_fails"
        summary["per_entry"] = [{"id": e["id"], "path": e.get("path"), "mode": e["mode"], "verdict": "old_fails",
                                 "why": None if not e["runs"] else ("timeout", "") if e["runs"][0]["timed_out"]
                                 else compare.locate(e["runs"][0]["stderr"], target_imports,
                                                     e["runs"][0]["stdout"])}
                                for e in A.get("entries", [])]
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    common_new = dict(common, target_dist=to_dist, target_modules=TARGET_MODULES.get(to_dist))
    jobC = dict(common_new, date=w["after_date"], target_version=str(new_v), requirements=req_a,
                install_project=inst_a, project_dir=home_a or "", repeat=1)
    # the new side: on the old side's interpreter when the new release and the
    # after declaration allow it, else on the one they would have been run on
    # (pennylane 0.23 pins and pennylane 0.44 share no Python)
    py_new = py
    if not (release_python_ok(to_dist, new_v, py) and all(py_ok(py, r) for r in pyr_a)):
        pys_new = choose_pythons(w["after_date"], pyr_a, [(to_dist, new_v)])
        py_new, summary["python_probes_new"] = probe_pythons(pys_new, "probe_new_py", outdir, ta, jobC)
    summary["python_new"] = py_new
    img = IMAGES[py_new]
    B = run_side("B_before_new", outdir, tb, dict(common_new, date=w["after_date"], target_version=str(new_v),
                 requirements=req_a, install_project=inst_b, project_dir=home_b or "", entries=entries,
                 repeat=1), img)
    summary["B"] = slim(B)
    if "error" in B.get("env", {}):
        # the library does not even install or import as after/ declares it:
        # nothing on the new side can be judged, C included
        summary["verdict"] = "new_env_fails"
        summary["per_entry"] = []
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    full = {k: json.loads((outdir / name / "result.json").read_text())
            for k, name in (("A", "A_before_old"), ("B", "B_before_new"))}
    verdict, per = compare.window_verdict(full, target_imports)
    if not any(p["verdict"] in ("breaks", "silent") for p in per):
        # C (the after tree) only says what became of a break or a change;
        # with neither on B there is nothing for it to say
        summary["verdict"], summary["per_entry"] = verdict, per
        summary["C"] = None
        (outdir / "window.json").write_text(json.dumps(summary, indent=1))
        return summary
    renames = {}
    for line in trees.git(trees.bare(w["repo"]), "diff", "--name-status", "-M", w["before_sha"],
                          w["after_sha"]).stdout.splitlines():
        parts = line.split("\t")
        if parts[0].startswith("R") and len(parts) == 3:
            renames[parts[1]] = parts[2]
    entries_a = []
    for e in entries:
        e2 = dict(e)
        if e.get("path") and not (Path(ta) / e["path"]).exists() and e["path"] in renames:
            e2["path"] = renames[e["path"]]
            e2["renamed_from"] = e["path"]
            if e2.get("as_module"):
                ra = runas_of(ta, e2["path"])
                if ra:
                    e2["as_module"], e2["cwd"] = ra
                else:
                    e2.pop("as_module")
                    e2["cwd"] = os.path.dirname(e2["path"])
            elif e2.get("cwd") is not None and e["mode"] != "import":
                e2["cwd"] = os.path.dirname(e2["path"])
        if e2["mode"] in ("import", "tests") or (Path(ta) / e2["path"]).exists():
            entries_a.append(e2)
    C = run_side("C_after_new", outdir, ta, dict(jobC, entries=entries_a), img)
    summary["C"] = slim(C)
    full = {}
    for k, name in (("A", "A_before_old"), ("B", "B_before_new"), ("C", "C_after_new")):
        f = outdir / name / "result.json"
        if f.exists():
            full[k] = json.loads(f.read_text())
    if "error" in full.get("B", {}).get("env", {}):
        summary["verdict"] = "new_env_fails"
        summary["per_entry"] = []
    else:
        summary["verdict"], summary["per_entry"] = compare.window_verdict(full, target_imports)
    (outdir / "window.json").write_text(json.dumps(summary, indent=1))
    return summary


def probe_record(cand, res):
    env = res.get("env", {})
    return {"python": cand, "error": env.get("error"),
            "partial": [p["line"] for p in env.get("partial", [])],
            "overridden": bool(env.get("overridden"))}


def whole(p):
    return not p["error"] and not p["partial"] and not p["overridden"]


def pick(probes, default):
    """The first interpreter on which the declaration installed whole without
    the library having to be forced; failing that, the one that lost the
    fewest lines."""
    for p in probes:
        if whole(p):
            return p["python"]
    usable = [p for p in probes if not p["error"]]
    if usable:
        return min(usable, key=lambda p: (len(p["partial"]), p["overridden"]))["python"]
    return default


def probe_pythons(pys, prefix, outdir, tree, job, skip_quick=0):
    """-> (interpreter, probe records). First every candidate is asked, in
    order, only whether the declaration installs whole there (a quick probe
    stops at the first failed resolution); the first that does is taken. Only
    when none does are the first four probed line by line, for the one that
    loses the fewest lines. (Line by line on every candidate cost a window
    with an unsatisfiable declaration ~9 minutes per interpreter.)"""
    probes = []
    for cand in pys[skip_quick:]:
        P = run_side(f"{prefix}{cand}", outdir, tree, dict(job, install_only=True, quick=True), IMAGES[cand])
        probes.append(dict(probe_record(cand, P), quick=True))
        if whole(probes[-1]):
            return cand, probes
    detailed = []
    for cand in pys[:4]:
        P = run_side(f"{prefix}full_{cand}", outdir, tree, dict(job, install_only=True), IMAGES[cand])
        detailed.append(probe_record(cand, P))
    return pick(detailed, pys[0] if pys else None), probes + detailed


def slim(res):
    """Keep what the verdict needs; the full streams stay in result.json."""
    out = {"env": res.get("env", {}), "secs": res.get("secs"),
           "undeclared_added": res.get("undeclared_added", [])}
    out["entries"] = [{"id": e["id"], "path": e.get("path"), "mode": e["mode"],
                       "runs": [{"rc": r["rc"], "timed_out": r["timed_out"], "secs": r["secs"],
                                 "stdout_tail": r["stdout"][-1500:], "stderr_tail": r["stderr"][-2500:]}
                                for r in e["runs"]]} for e in res.get("entries", [])]
    return out


def reverdict(outdir):
    """Recompute a window's verdict from the stored result.json files (after a change
    to compare.py), without running anything again."""
    outdir = Path(outdir)
    f = outdir / "window.json"
    if not f.exists():
        return None
    summary = json.loads(f.read_text())
    if summary.get("verdict") in ("no_upgrade", "unresolved", "no_entry", "old_env_fails", "old_fails",
                                  "new_env_fails", "undeclared"):
        return summary
    w = summary["window"]
    target_imports = sorted({m.split(".")[0] for m in MODULES[w["project"]]})
    full = {}
    for k, name in (("A", "A_before_old"), ("B", "B_before_new"), ("C", "C_after_new")):
        g = outdir / name / "result.json"
        if g.exists():
            full[k] = json.loads(g.read_text())
    summary["verdict"], summary["per_entry"] = compare.window_verdict(full, target_imports)
    f.write_text(json.dumps(summary, indent=1))
    return summary

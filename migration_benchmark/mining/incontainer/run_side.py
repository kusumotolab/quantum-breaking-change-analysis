"""Build one environment and run a tree's entries in it. Runs INSIDE the container.

Kept compatible with Python 3.8: it runs on the image's interpreter, which may
be the oldest one we support.

Input  /spec/job.json   (written by rq3/harness.py on the host)
       /src             the commit's tree, read-only; copied to /w
Output /out/result.json
       /out/freeze_declared.txt  name==version of everything the declaration resolved to
       /out/freeze.txt           the same after undeclared imports were added: the
                                 lock this side of the window is recorded with

The environment is fresh for every container and the library is installed at
one version only; nothing is ever upgraded in place. A requirement left open by
the developer is resolved by uv against the index as it stood on the commit
date (--exclude-newer), never by a pin of ours.
"""
import ast
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tokenize

JOB = json.load(open("/spec/job.json"))
OUT = "/out"
VENV = "/venv"
PY = VENV + "/bin/python"
LOG = []


def log(msg):
    LOG.append(msg)
    print(msg, flush=True)


def sh(cmd, timeout=None, env=None, cwd=None, stdin=subprocess.DEVNULL):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env, cwd=cwd,
                           stdin=stdin, errors="replace")
        return p.returncode, p.stdout, p.stderr, time.time() - t0, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        return -9, out, err, time.time() - t0, True


OVERRIDDEN = []
# What the index served on the commit date and no longer serves today, fetched
# into a local directory uv is pointed at. Only what a failed resolution names
# is fetched, so nothing else can come in through it: uv applies
# --exclude-newer to PyPI and not to a find-links page (an unpinned torch with
# a 2021 cutoff resolved to 2.3.1+rocm6.0 off PyTorch's page).
LINKS = "/tmp/links"
FETCHED = []
YANKED = re.compile(r"all versions of ([A-Za-z0-9_.\-]+) were yanked|([A-Za-z0-9_.\-]+)==\S+ (?:is|was) yanked")
VANISHED = re.compile(r"there is no version of ([A-Za-z0-9_.\-]+)==([^\s,]+)")
# Exact pins whose files a project serves from its own index: PyTorch's +cpu
# builds never were on PyPI (requirements files name the page with -f, which
# the parser drops), and JAX deleted every jaxlib before 0.4.18 from PyPI.
OWN_INDEX = {
    "jaxlib": "https://storage.googleapis.com/jax-releases/jax_releases.html",
    "torch": "https://download.pytorch.org/whl/torch_stable.html",
    "torchvision": "https://download.pytorch.org/whl/torch_stable.html",
    "torchaudio": "https://download.pytorch.org/whl/torch_stable.html",
}
_PAGES = {}


def _get(url, dest):
    import urllib.request
    try:
        urllib.request.urlretrieve(url, dest)
        return 1
    except Exception as e:
        log("fetch %s: %s" % (url, e))
        return 0


def unyank(name, date):
    """The files of `name` that PyPI now marks yanked but that were uploaded by
    `date`. A yank is today's state of the index: Amazon yanked every
    amazon-braket-schemas release as deprecated, so no 2021 braket SDK resolves
    any more although every one did then. PyPI does not say when a file was
    yanked; one uploaded by the date is taken to have been available on it."""
    import urllib.request
    try:
        with urllib.request.urlopen("https://pypi.org/pypi/%s/json" % name, timeout=60) as r:
            d = json.load(r)
    except Exception as e:
        log("unyank %s: %s" % (name, e))
        return 0
    n = 0
    for files in d.get("releases", {}).values():
        old = [f for f in files if f.get("yanked") and f["upload_time_iso_8601"][:19] <= date[:19]]
        wheels = [f for f in old if f["filename"].endswith(".whl")]
        for f in wheels or old:
            n += _get(f["url"], os.path.join(LINKS, f["filename"]))
    return n


def own_index(name, version):
    """The wheels of exactly name==version for this interpreter, from the
    project's own index."""
    import urllib.parse
    import urllib.request
    page = OWN_INDEX.get(name.lower())
    if not page:
        return 0
    if page not in _PAGES:
        try:
            with urllib.request.urlopen(page, timeout=300) as r:
                _PAGES[page] = r.read().decode("utf-8", "replace")
        except Exception as e:
            log("own index %s: %s" % (page, e))
            _PAGES[page] = ""
    stem = "%s-%s-" % (re.sub(r"[-_.]+", "_", name.lower()), version)
    tag = "cp%d%d" % sys.version_info[:2]
    n = 0
    for href in set(re.findall(r'href="([^"#]+\.whl)', _PAGES[page])):
        url = urllib.parse.urljoin(page, href)
        fname = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        if (fname.lower().startswith(stem) and ("-%s-" % tag in fname or "-py3-" in fname)
                and (("linux" in fname and "x86_64" in fname) or fname.endswith("-any.whl"))):
            n += _get(url, os.path.join(LINKS, fname))
    return n


def uv_run(cmd, date, env=None):
    """One uv call; if it failed because the index no longer serves what it
    served on the date, fetch that and try again."""
    def links():
        return ["--find-links", LINKS] if os.path.isdir(LINKS) and os.listdir(LINKS) else []
    r = sh(cmd + links(), timeout=1800, env=env)
    for _ in range(3):
        if r[0] == 0:
            break
        os.makedirs(LINKS, exist_ok=True)
        got = 0
        for a, b in YANKED.findall(r[2]):
            key = "yanked:" + (a or b)
            if key not in [f["what"] for f in FETCHED]:
                k = unyank(a or b, date)
                FETCHED.append({"what": key, "files": k})
                got += k
        for name, ver in VANISHED.findall(r[2]):
            key = "own_index:%s==%s" % (name, ver)
            if name.lower() in OWN_INDEX and key not in [f["what"] for f in FETCHED]:
                k = own_index(name, ver)
                FETCHED.append({"what": key, "files": k})
                got += k
        if not got:
            break
        r = sh(cmd + links(), timeout=1800, env=env)
    return r


def uv_install(args, date, pin=True, env=None, what=None, force=True):
    """Every install holds the library at its version, so nothing pulled in later
    can move it: the first pipeline lost a run to `pip install
    qiskit-machine-learning` quietly moving qiskit from 1.1.0 to 2.5.2.

    It is held as a constraint, the way pip would hold `pennylane==0.18.0`: the
    resolver then picks a pennylane-lightning that accepts 0.18. Only when that
    cannot be satisfied is the version forced with --override (which also hides
    every other package's requirement on the library), and that is recorded."""
    cmd = ["uv", "pip", "install", "--python", PY, "--exclude-newer", date] + args
    if os.path.isdir("/wheelhouse"):
        cmd += ["--find-links", "/wheelhouse"]
    if not pin or not os.path.exists("/tmp/override.txt") or "--override" in args:
        return uv_run(cmd, date, env=env)
    r = uv_run(cmd + ["--constraint", "/tmp/override.txt"], date, env=env)
    if r[0] == 0 or not force:
        return r
    r2 = uv_run(cmd + ["--override", "/tmp/override.txt"], date, env=env)
    if r2[0] == 0:
        OVERRIDDEN.append({"args": what or " ".join(a for a in args if not a.startswith("/tmp/"))[:200],
                           "why": " ".join(r[2].split())[-300:]})
    return r2


def installed_target():
    # asked of uv, not of the venv's interpreter: 3.7 has no importlib.metadata
    rc, out, err, _, _ = sh(["uv", "pip", "show", "--python", PY, JOB["target_dist"]])
    m = re.search(r"^Version:\s*(\S+)", out, re.M)
    return m.group(1) if rc == 0 and m else None


TARGET_IMPORT = """
import importlib, importlib.util
for m in %r:
    try:
        if importlib.util.find_spec(m) is None:
            continue
    except ModuleNotFoundError as e:
        if e.name and m.startswith(e.name):
            continue    # this layout is not the installed one (qiskit.providers.aer)
    except Exception:
        pass            # a parent that exists but fails: import it and fail below
    importlib.import_module(m)
    print(m)
    break
else:
    print("no known module of the library is present")
"""


def target_import_error():
    """None if the library itself imports in this environment, else the error.
    Run from / with nothing of the tree on the path, so only the environment is
    asked. pennylane 0.40 resolved as of 2025 takes an autoray that has dropped
    NumpyMimic and dies on `import pennylane`: no client code can run there,
    and a failure in it is not the client's."""
    mods = JOB.get("target_modules")
    if not mods:
        return None
    rc, out, err, _, _ = sh([PY, "-c", TARGET_IMPORT % (mods,)], timeout=600, cwd="/")
    if rc == 0:
        return None
    lines = [l for l in err.strip().splitlines() if l.strip()]
    return " | ".join(lines[-3:])[-500:]


# ------------------------------------------------------------------ environment

def bundled():
    """{name: version} of what this interpreter's ensurepip would put in a venv."""
    import ensurepip
    out = {}
    if hasattr(ensurepip, "_get_packages"):
        for name, p in ensurepip._get_packages().items():
            out[name] = p.version
    elif hasattr(ensurepip, "_PROJECTS"):
        for name, ver, _ in ensurepip._PROJECTS:
            out[name] = ver
    return out


def build_env():
    res = {"python": sys.version.split()[0], "date": JOB["date"], "partial": [], "notes": []}
    shutil.copytree("/src", "/w", symlinks=True)
    rc, out, err, _, _ = sh(["uv", "venv", "-q", VENV, "--python", sys.executable])
    if rc:
        res["error"] = "venv: " + err[-500:]
        return res
    target = "%s==%s" % (JOB["target_dist"], JOB["target_version"])
    with open("/tmp/override.txt", "w") as fh:
        fh.write(target + "\n")
    # `python -m venv` ships what the interpreter's ensurepip bundles (pip, and
    # setuptools up to 3.11); uv's venv ships nothing. Clients and old libraries
    # (pennylane 0.14 imports pkg_resources) rely on it, so it goes in first: the
    # bundled version, or the newest as of the commit date when that is older.
    # (Seeding the newest outright put setuptools 82, which dropped
    # pkg_resources, under 2026 commits that pin pennylane 0.23.)
    seed = ["%s<=%s" % (name, ver) for name, ver in sorted(bundled().items())]
    res["seed"] = seed
    rc, out, err, _, _ = uv_install(seed, JOB["date"])
    if rc:
        res["notes"].append("seed failed: " + " ".join(err.split())[-200:])
    if JOB.get("lock"):
        # replay (rq3/replay.py): the side's recorded lock, exactly, and nothing
        # resolved anew
        with open("/tmp/lock.txt", "w") as fh:
            fh.write("".join(l + "\n" for l in JOB["lock"]))
        rc, out, err, secs, _ = uv_install(["--no-deps", "-r", "/tmp/lock.txt"], JOB["date"], pin=False)
        res["install_secs"] = round(secs)
        if rc:
            res["error"] = "lock install: " + " ".join(err.split())[-800:]
            return res
        return finish_env(res)
    reqs = JOB["requirements"]          # declared lines, target removed, host-filtered
    with open("/tmp/reqs.txt", "w") as fh:
        fh.write("\n".join(reqs) + "\n")
    quick = JOB.get("quick")
    rc, out, err, secs, _ = uv_install(["-r", "/tmp/reqs.txt", target], JOB["date"], force=not quick)
    res["install_secs"] = round(secs)
    if rc and quick:
        # a quick probe only asks whether the declaration installs whole here
        # (library held, not forced); the line-by-line fallback is spent only
        # when no interpreter can
        res["quick"] = True
        res["partial"].append({"line": "*", "why": "not whole: " + " ".join(err.split())[-300:]})
        return res
    if rc:
        res["notes"].append("full install failed: " + " ".join(err.split())[-600:])
        # The declaration as a whole cannot be satisfied on this interpreter.
        # Install the library first, then add the declared lines one at a time,
        # each resolved together with the library and the lines already kept,
        # and record every line that did not land: the environment is then
        # partial and says so. (Installed on its own, `semantic_version==2.6`
        # went in under a pennylane that needs >=2.7: an environment pip would
        # never have built.)
        rc, out, err, _, _ = uv_install([target], JOB["date"])
        if rc:
            res["error"] = "target install: " + " ".join(err.split())[-800:]
            return res
        kept = []
        for line in reqs:
            with open("/tmp/kept.txt", "w") as fh:
                fh.write("\n".join(kept + [line]) + "\n")
            r2 = uv_install(["-r", "/tmp/kept.txt", target], JOB["date"], what=line)
            if r2[0]:
                res["partial"].append({"line": line, "why": " ".join(r2[2].split())[-300:]})
            else:
                kept.append(line)
    return finish_env(res)


def finish_env(res):
    if JOB.get("install_project"):
        pdir = "/w/" + JOB.get("project_dir", "")
        rc, out, err, _, _ = uv_install(["--no-deps", "-e", pdir], JOB["date"], pin=False)
        if rc and re.search(r"setuptools.scm|unable to detect version|necessary\s+metadata", err):
            # the tree is an archive, not a clone: setuptools-scm finds no git
            # history to read the project's own version from
            env = dict(os.environ, SETUPTOOLS_SCM_PRETEND_VERSION="0.0.0")
            rc, out, err, _, _ = uv_install(["--no-deps", "-e", pdir], JOB["date"], pin=False, env=env)
            if not rc:
                res["notes"].append("project version unknown without git history: installed as 0.0.0")
        if rc and re.search(r"build_editable|PEP 660", err):
            # a setuptools of the commit's date may predate editable builds
            # (PEP 660); pip fell back to `setup.py develop`, uv does not. A
            # regular build gives the same code and, what scripts ask
            # pkg_resources for, the metadata.
            rc, out, err2, _, _ = uv_install(["--no-deps", pdir], JOB["date"], pin=False)
            if not rc:
                res["notes"].append("project installed non-editable: " + " ".join(err.split())[-200:])
            err = err2
        if rc:
            res["notes"].append("project install failed, using PYTHONPATH: " + " ".join(err.split())[-300:])
    res["overridden"] = OVERRIDDEN      # same list; later installs append to it
    res["fetched"] = FETCHED            # same list
    # what is importable now, asked of the environment and not assumed
    res["target_installed"] = installed_target()
    if res["target_installed"] != JOB["target_version"]:
        res["error"] = "target is %r, expected %r" % (res["target_installed"], JOB["target_version"])
        return res
    bad = target_import_error()
    if bad:
        res["error"] = "target does not import: " + bad
    return res


def freeze(name):
    rc, out, err, _, _ = sh(["uv", "pip", "freeze", "--python", PY])
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(out)


# ------------------------------------------------------------------ entries

MOD2DIST = JOB.get("module_to_dist", {})
ENV_RES = {}


_LOCAL = None


def local_module(name):
    """True if the repository itself has a module or package of that name, at any
    depth: the first pipeline let pip install PyPI's `algorithms` over a client's
    own package, and a `tests/baseline` module must not become PyPI's `baseline`."""
    global _LOCAL
    if _LOCAL is None:
        _LOCAL = set()
        for dp, dn, fn in os.walk("/w"):
            dn[:] = [d for d in dn if not d.startswith(".") and d not in ("venv", "site-packages", "node_modules")]
            _LOCAL |= set(dn)
            _LOCAL |= {f[:-3] for f in fn if f.endswith(".py")}
    return name.split(".")[0] in _LOCAL


def missing_module(text):
    m = re.findall(r"ModuleNotFoundError: No module named '([^']+)'", text)
    return m[-1] if m else None


def display_last(code, last):
    """The cell with its last expression's value printed, as a notebook shows
    it. The expression is cut out by tokens, so that a trailing `;` or comment
    stays outside the parentheses (wrapping the whole last line had 21 windows'
    notebooks die of the SyntaxError); a trailing `;` suppresses the display,
    as in IPython. Tokens and not ast end positions: those are 3.8+, and this
    runs on 3.7 too."""
    lines = code.splitlines()
    # ast columns are UTF-8 bytes, tokenize's are characters
    col = len(lines[last.lineno - 1].encode("utf-8")[:last.col_offset].decode("utf-8", "replace"))
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(code + "\n").readline)
                if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
                                  tokenize.DEDENT, tokenize.ENDMARKER) and t.start >= (last.lineno, col)]
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return code
    if not toks or (toks[-1].type == tokenize.OP and toks[-1].string == ";"):
        return code
    (l1, c1) = toks[-1].end
    if l1 == last.lineno:
        expr = lines[l1 - 1][col:c1]
    else:
        expr = "\n".join([lines[last.lineno - 1][col:]] + lines[last.lineno:l1 - 1] + [lines[l1 - 1][:c1]])
    head = lines[:last.lineno - 1] + [lines[last.lineno - 1][:col]]
    return ("\n".join(head) + "\n__rq3_v = (" + expr + ")\n"
            "if __rq3_v is not None:\n    print(repr(__rq3_v))\n")


def notebook_to_script(path, dest):
    """Code cells as one script. A cell's last bare expression is printed, as a
    notebook would display it; magics and shell lines are dropped and counted."""
    nb = json.load(open(path, encoding="utf-8"))
    cells = nb.get("cells") or (nb.get("worksheets") or [{}])[0].get("cells", [])
    parts, dropped = [], 0
    for c in cells:
        if c.get("cell_type") != "code":
            continue
        src = c.get("source", "")
        src = "".join(src) if isinstance(src, list) else src
        keep = []
        for line in src.splitlines():
            if line.lstrip().startswith(("%", "!")):
                dropped += 1
                continue
            keep.append(line)
        code = "\n".join(keep)
        try:
            tree = ast.parse(code)
        except SyntaxError:
            parts.append("# cell skipped: syntax error\n")
            dropped += 1
            continue
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            code = display_last(code, tree.body[-1])
        parts.append(code)
    with open(dest, "w") as fh:
        # a kernel puts the notebook's directory on sys.path ('' with cwd
        # there); the script runs from /tmp, so `import context` next to the
        # notebook would otherwise fail
        fh.write("import sys as __rq3_sys, os as __rq3_os\n__rq3_sys.path.insert(0, __rq3_os.getcwd())\n\n")
        fh.write("\n\n".join(parts))
    return dropped


def run_entry(e, env):
    if e["mode"] == "notebook":
        script = "/tmp/nb_%s.py" % re.sub(r"\W", "_", e["path"])
        e["dropped_lines"] = notebook_to_script(os.path.join("/w", e["path"]), script)
        cmd = [PY, script]
    elif e["mode"] == "script" and e.get("as_module"):
        cmd = [PY, "-m", e["as_module"]]
    elif e["mode"] == "script":
        cmd = [PY, os.path.join("/w", e["path"])]
    elif e["mode"] == "import":
        cmd = [PY, "-c", "import %s" % e["module"]]
    elif e["mode"] == "tests":
        cmd = [PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"] + e.get("args", [])
    else:
        raise ValueError(e["mode"])
    cwd = os.path.join("/w", e.get("cwd", ""))
    return sh(cmd, timeout=JOB.get("timeout", 600), env=env, cwd=cwd)


def run_entries():
    env = dict(os.environ)
    env.update({"MPLBACKEND": "Agg", "PYTHONHASHSEED": "0", "HOME": "/tmp/home",
                "PYTHONPATH": ":".join(["/w"] + [os.path.join("/w", p) for p in JOB.get("pythonpath", [])]),
                "PYTHONDONTWRITEBYTECODE": "1", "TQDM_DISABLE": "1"})
    os.makedirs("/tmp/home", exist_ok=True)
    results, added = [], []
    # what the declaration resolved to is held from here on: an undeclared
    # import is added around it or not at all (adding qiskit-ibm-runtime once
    # moved a declared numpy==1.22.4 to 2.2.6 and broke scikit-learn's ABI)
    with open(os.path.join(OUT, "freeze_declared.txt")) as fh, open("/tmp/held.txt", "w") as out:
        out.write("".join(l for l in fh if re.match(r"^[A-Za-z0-9_.\-]+==\S+\s*$", l)))
    held = ["--constraint", "/tmp/held.txt"]
    if any(e["mode"] == "tests" for e in JOB["entries"]) and not JOB.get("lock"):
        uv_install(["pytest"] + held, JOB["date"])
        added.append({"module": "pytest", "dist": "pytest", "why": "test runner"})
    # Programs (scripts, notebooks) are tried in rank order until `want_ok` of
    # them run; imports are weak evidence and do not count toward that, so
    # they are all run; the test suite is the last resort, run when no
    # program ran.
    want = JOB.get("want_ok")
    n_ok = 0
    for e in JOB["entries"]:
        program = e["mode"] in ("script", "notebook")
        if want and program and n_ok >= want:
            continue
        if want and e["mode"] == "tests" and n_ok > 0:
            continue
        runs = []
        for k in range(JOB.get("repeat", 1)):
            if k > 0 and runs and runs[0]["rc"] != 0:
                break
            for attempt in range(6):
                rc, out, err, secs, to = run_entry(e, env)
                mod = missing_module(err + "\n" + out) if rc and not JOB.get("lock") else None
                if not mod or k > 0:
                    break
                top = mod.split(".")[0]
                if local_module(mod) or top in JOB.get("target_imports", []):
                    break
                dist = MOD2DIST.get(mod) or MOD2DIST.get(top) or top.replace("_", "-")
                if any(a["dist"] == dist for a in added):
                    break
                # declared but not installable: do not guess a stand-in from PyPI
                # (`pysat` is not `python-sat`); the environment stays partial and says so
                failed = " ".join(p["line"].lower() for p in ENV_RES.get("partial", []))
                if dist.lower() in failed or top.lower() in failed.replace("-", "_"):
                    break
                r2 = uv_install([dist] + held, JOB["date"], what=dist)
                added.append({"module": mod, "dist": dist, "for": e["id"], "ok": r2[0] == 0})
                log("undeclared import %s -> %s (%s)" % (mod, dist, "ok" if r2[0] == 0 else "failed"))
                if r2[0]:
                    break
            runs.append({"rc": rc, "stdout": out[-200000:], "stderr": err[-60000:],
                         "secs": round(secs, 1), "timed_out": to, "target": installed_target()})
        results.append(dict(e, runs=runs))
        if runs and runs[0]["rc"] == 0 and program:
            n_ok += 1
    return results, added


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {"job": {k: v for k, v in JOB.items() if k not in ("module_to_dist",)}}
    res["env"] = build_env()
    ENV_RES.update(res["env"])
    env = res["env"]
    partial = "error" in env or env.get("partial") or env.get("overridden")
    if JOB.get("install_only") or (JOB.get("stop_unless_whole") and partial):
        # a probe: can this interpreter hold the declaration whole? (The old
        # side is first tried as the probe of its first interpreter, and stops
        # here when it cannot.)
        res["stopped"] = bool(JOB.get("stop_unless_whole") and partial)
        res["log"] = LOG
        with open(os.path.join(OUT, "result.json"), "w") as fh:
            json.dump(res, fh, indent=1)
        return
    if "error" not in res["env"]:
        freeze("freeze_declared.txt")   # exactly what the declaration resolved to
        res["entries"], res["undeclared_added"] = run_entries()
        freeze("freeze.txt")            # after undeclared additions: the lock as run
    res["log"] = LOG
    with open(os.path.join(OUT, "result.json"), "w") as fh:
        json.dump(res, fh, indent=1)


main()

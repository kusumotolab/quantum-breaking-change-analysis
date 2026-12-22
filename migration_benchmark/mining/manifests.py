"""What a repository declares about its dependencies, read from its manifests.

The manifest names are RQ2's (scripts/rq2/verify_clients.py, MANIFESTS), so the
population and the windows are read from the same files.

Two questions are answered here:

  target_specs()  which version of the library under study a tree asks for,
                  used to find the commits where that version moved;
  declared()      everything else the tree asks for, used to build the
                  environment exactly as the developer declared it.

Nothing here invents a version. A requirement the developer left open stays
open; it is resolved later against the index as it stood on the commit date.
"""
import ast
import re
import tomllib

from packaging.requirements import InvalidRequirement, Requirement
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.utils import canonicalize_name

MANIFESTS = ("requirements.txt", "requirements-dev.txt", "setup.py", "setup.cfg",
             "pyproject.toml", "Pipfile", "environment.yml")

# PyPI distributions that carry each library. Older names are listed too
# (qiskit-terra before 1.0, jkq-* before mqt-*), since a window may straddle a
# rename only if both names are tracked.
DISTS = {
    "Qiskit": ["qiskit", "qiskit-terra"],
    "qiskit-aer": ["qiskit-aer", "qiskit-aer-gpu"],
    "PennyLane": ["pennylane"],
    "qutip": ["qutip"],
    "Cirq": ["cirq", "cirq-core"],
    "dimod": ["dimod"],
    "dwave-system": ["dwave-system"],
    "openfermion": ["openfermion"],
    "Braket": ["amazon-braket-sdk"],
    "dwave-graphs": ["dwave-networkx", "dwave-graphs"],
    "dwave-cloud-client": ["dwave-cloud-client"],
    "mitiq": ["mitiq"],
    "qbraid": ["qbraid"],
    "simulaqron": ["simulaqron"],
    "tequila": ["tequila-basic"],
    "ddsim": ["mqt-ddsim", "jkq-ddsim"],
    "pyqrack": ["pyqrack"],
    "mqt-qmap": ["mqt-qmap", "jkq-qmap"],
}


def is_manifest(path):
    return path.rsplit("/", 1)[-1] in MANIFESTS


# ---------------------------------------------------------------- requirement strings

def _req(text, source):
    """-> dict for one requirement string, or None if it is not one."""
    text = text.strip()
    if not text or text.startswith(("#", "-", "--")):
        return None
    if re.match(r"^(git\+|hg\+|svn\+|https?://|file:)", text):
        m = re.search(r"#egg=([A-Za-z0-9._-]+)", text)
        return {"name": canonicalize_name(m.group(1)) if m else None, "spec": "", "line": text,
                "source": source, "url": True}
    try:
        r = Requirement(text)
    except InvalidRequirement:
        return None
    return {"name": canonicalize_name(r.name), "spec": str(r.specifier), "line": text,
            "marker": str(r.marker) if r.marker else "", "extras": sorted(r.extras),
            "source": source, "url": bool(r.url)}


def parse_requirements(text, source):
    out, includes = [], []
    text = re.sub(r"\\\n", " ", text)
    for raw in text.splitlines():
        line = raw.split(" #", 1)[0].strip()
        if line.startswith(("-r ", "--requirement", "-c ", "--constraint")):
            includes.append(line.split(None, 1)[-1].strip())
            continue
        if line.startswith(("-e ", "--editable")):
            out.append({"name": None, "spec": "", "line": line, "source": source, "url": True,
                        "editable": True})
            continue
        r = _req(line, source)
        if r:
            out.append(r)
    return out, includes


# ---------------------------------------------------------------- poetry

def _poetry_spec(v):
    """Poetry constraint -> PEP 440 specifier string ('' when unconstrained)."""
    if isinstance(v, dict):
        if "git" in v or "path" in v or "url" in v:
            return None
        v = v.get("version", "*")
    if not isinstance(v, str):
        return ""
    v = v.strip()
    if v in ("", "*"):
        return ""
    parts = []
    for c in re.split(r"\s*,\s*|\s+(?=[<>=!^~])", v):
        c = c.strip()
        if not c:
            continue
        if c.startswith("^"):
            base = c[1:]
            nums = [int(x) if x.isdigit() else 0 for x in base.split(".")]
            while len(nums) < 3:
                nums.append(0)
            i = next((k for k, n in enumerate(nums) if n), len(nums) - 1)
            upper = nums[:i + 1]
            upper[-1] += 1
            parts += [f">={base}", "<" + ".".join(map(str, upper))]
        elif c.startswith("~") and not c.startswith("~="):
            base = c[1:]
            nums = base.split(".")
            if len(nums) >= 2:
                parts += [f">={base}", f"<{nums[0]}.{int(nums[1]) + 1}"]
            else:
                parts += [f">={base}", f"<{int(nums[0]) + 1}"]
        elif re.match(r"^\d", c):
            parts.append(f"=={c}")
        else:
            parts.append(c)
    return ",".join(parts)


# ---------------------------------------------------------------- per file

def parse_pyproject(text, source):
    try:
        data = tomllib.loads(text)
    except Exception:
        return [], None
    out, pyreq = [], None
    proj = data.get("project", {})
    for s in proj.get("dependencies", []) or []:
        r = _req(s, source)
        if r:
            out.append(r)
    pyreq = proj.get("requires-python")
    poetry = data.get("tool", {}).get("poetry", {})
    for name, v in (poetry.get("dependencies", {}) or {}).items():
        if name.lower() == "python":
            pyreq = pyreq or _poetry_spec(v)
            continue
        if isinstance(v, dict) and v.get("optional"):
            continue
        spec = _poetry_spec(v)
        if spec is None:
            out.append({"name": canonicalize_name(name), "spec": "", "line": f"{name} (vcs/path)",
                        "source": source, "url": True})
            continue
        out.append({"name": canonicalize_name(name), "spec": spec, "line": f"{name}{spec}",
                    "source": source, "url": False})
    flit = data.get("tool", {}).get("flit", {}).get("metadata", {})
    for s in flit.get("requires", []) or []:
        r = _req(s, source)
        if r:
            out.append(r)
    pyreq = pyreq or flit.get("requires-python")
    return out, pyreq


def _literal_strings(node, names):
    """Strings in a list/tuple literal, following simple Name assignments."""
    if isinstance(node, (ast.List, ast.Tuple)):
        vals = []
        for e in node.elts:
            if isinstance(e, ast.Constant) and isinstance(e.value, str):
                vals.append(e.value)
        return vals
    if isinstance(node, ast.Name) and node.id in names:
        return _literal_strings(names[node.id], names)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [l for l in node.value.splitlines() if l.strip()]
    return None


def parse_setup_py(text, source):
    """install_requires and python_requires when they are literals. -> (reqs, pyreq, reads_file)."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [], None, False
    names = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            names[n.targets[0].id] = n.value
    out, pyreq, reads = [], None, False
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "setup":
            for kw in n.keywords:
                if kw.arg == "install_requires":
                    vals = _literal_strings(kw.value, names)
                    if vals is None:
                        reads = True
                    else:
                        for s in vals:
                            r = _req(s, source)
                            if r:
                                out.append(r)
                elif kw.arg == "python_requires" and isinstance(kw.value, ast.Constant):
                    pyreq = kw.value.value
    if not out and re.search(r"requirements[^\"']*\.txt", text):
        reads = True
    return out, pyreq, reads


def parse_setup_cfg(text, source):
    out, pyreq = [], None
    m = re.search(r"^install_requires\s*=\s*\n((?:[ \t]+.*\n?)+)", text, re.M)
    if m:
        for line in m.group(1).splitlines():
            r = _req(line.strip(), source)
            if r:
                out.append(r)
    m = re.search(r"^python_requires\s*=\s*(.+)$", text, re.M)
    if m:
        pyreq = m.group(1).strip()
    return out, pyreq


def parse_pipfile(text, source):
    try:
        data = tomllib.loads(text)
    except Exception:
        return [], None
    out = []
    for name, v in (data.get("packages", {}) or {}).items():
        if isinstance(v, dict):
            if any(k in v for k in ("git", "path", "file")):
                out.append({"name": canonicalize_name(name), "spec": "", "line": name,
                            "source": source, "url": True})
                continue
            v = v.get("version", "*")
        spec = "" if v in ("*", "") else v
        out.append({"name": canonicalize_name(name), "spec": spec, "line": f"{name}{spec}",
                    "source": source, "url": False})
    pyreq = (data.get("requires", {}) or {}).get("python_version")
    return out, (f"=={pyreq}.*" if pyreq else None)


def parse_environment_yml(text, source):
    """pip: entries, plus conda entries written as name=version (conda's single =)."""
    out, in_pip, pyreq = [], False, None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        s = line.strip()
        if not s.startswith("-"):
            in_pip = in_pip and line.startswith((" ", "\t")) and not s.endswith(":")
            continue
        item = s[1:].strip().strip("'\"")
        if item.startswith("pip:") or item == "pip:":
            in_pip = True
            continue
        if not item or item.endswith(":"):
            continue
        indent = len(line) - len(line.lstrip())
        if in_pip and indent >= 4:
            r = _req(item, source)
            if r:
                out.append(r)
            continue
        in_pip = False
        m = re.match(r"^([A-Za-z0-9._-]+)\s*(?:=\s*([0-9][^=\s]*))?", item)
        if not m:
            continue
        name, ver = m.group(1), m.group(2)
        if name.lower() == "python":
            pyreq = f"=={ver}.*" if ver else None
            continue
        if name.lower() == "pip":
            continue
        spec = f"=={ver}" if ver and "*" not in ver else (f"=={ver}" if ver else "")
        out.append({"name": canonicalize_name(name), "spec": spec, "line": item,
                    "source": source, "url": False, "conda": True})
    return out, pyreq


def parse(path, text):
    """-> {'reqs': [...], 'pyreq': str|None, 'includes': [...], 'setup_reads_file': bool}."""
    name = path.rsplit("/", 1)[-1]
    res = {"reqs": [], "pyreq": None, "includes": [], "setup_reads_file": False}
    if name.startswith("requirements"):
        res["reqs"], res["includes"] = parse_requirements(text, path)
    elif name == "pyproject.toml":
        res["reqs"], res["pyreq"] = parse_pyproject(text, path)
    elif name == "setup.py":
        res["reqs"], res["pyreq"], res["setup_reads_file"] = parse_setup_py(text, path)
    elif name == "setup.cfg":
        res["reqs"], res["pyreq"] = parse_setup_cfg(text, path)
    elif name == "Pipfile":
        res["reqs"], res["pyreq"] = parse_pipfile(text, path)
    elif name == "environment.yml":
        res["reqs"], res["pyreq"] = parse_environment_yml(text, path)
    return res


# ---------------------------------------------------------------- the library under study

def pin_kind(spec):
    """'==' exact, '~=' compatible, 'range' bounded/open, '' none, '*' wildcard ==."""
    if not spec:
        return ""
    try:
        ss = SpecifierSet(spec)
    except InvalidSpecifier:
        return "invalid"
    ops = [s.operator for s in ss]
    if len(ops) == 1 and ops[0] in ("==", "===") and "*" not in str(ss):
        return "=="
    if len(ops) == 1 and ops[0] == "==":
        return "*"
    if "~=" in ops:
        return "~="
    return "range"


def target_specs(files, project):
    """files: {path: text}. -> [(path, dist, spec, kind)] for the library under study.

    Within one file the primary distribution comes first (DISTS order): a file
    pinning both qiskit-terra==0.45.1 and qiskit==0.45.1 is read as qiskit."""
    order = {d: i for i, d in enumerate(DISTS[project])}
    out = []
    for path in sorted(files):
        found = [r for r in parse(path, files[path])["reqs"] if r.get("name") in order and not r.get("url")]
        found.sort(key=lambda r: order[r["name"]])
        out += [(path, r["name"], r["spec"], pin_kind(r["spec"])) for r in found]
    return out

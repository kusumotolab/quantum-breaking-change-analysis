"""Read the identifiers back out of the prose the detector writes.

bc_detector states its findings in prose -- "Method 'run' removed from class
'Backend'" -- so the names have to be recovered before anything can be matched
against client code. That is a silent coupling: reword a message in
bc_detector/detector.py and the change stops matching, drops out of the results,
and nothing looks wrong. tests/test_message_parsing.py pins every bc_type against
a minimal before/after for exactly that reason; a reworded message fails there
instead of quietly shrinking the numbers.

Order matters. The class-qualified patterns are tried first, or "Method 'm'
removed from class 'C'" is read as a module-level function called m.
"""

import re
import subprocess

PATTERNS = [
    ("method_removal",  r"Method '([^']+)' removed from class '([^']+)'", ("member", "owner")),
    ("field_removal",   r"attribute '([^']+)' removed/renamed in class '([^']+)'", ("member", "owner")),
    ("attr_type",       r"Type of attribute '([^']+)' in class '([^']+)' changed", ("member", "owner")),
    ("alias_removal",   r"Re-exported name '([^']+)' removed", ("name",)),
    ("class_removal",   r"Class '([^']+)' removed", ("name",)),
    ("base_class",      r"Class '([^']+)' no longer inherits", ("name",)),
    ("func_removal",    r"Function '([^']+)' removed", ("name",)),
    ("modattr_removal", r"Public module-level attribute '([^']+)' removed", ("name",)),
    ("param_add",       r"parameter '([^']+)' added to '([^']+)'", ("param", "target")),
    ("param_remove",    r"Parameter '([^']+)' removed from '([^']+)'", ("param", "target")),
    ("param_reorder",   r"Parameter '([^']+)' inserted into middle of signature in '([^']+)'", ("param", "target")),
    ("param_moved",     r"Parameter '([^']+)' moved from position \d+ to \d+ in '([^']+)'", ("param", "target")),
    ("param_kwonly",    r"Parameter '([^']+)' changed from positional_or_keyword to keyword_only.*?in '([^']+)'", ("param", "target")),
    ("var_kw",          r"Variadic keyword parameter '([^']+)' removed from '([^']+)'", ("param", "target")),
    ("var_pos",         r"Variadic positional parameter '([^']+)' removed from '([^']+)'", ("param", "target")),
    ("default_change",  r"Default value of parameter '([^']+)' in '([^']+)'", ("param", "target")),
    ("default_removed", r"Default value removed from parameter '([^']+)' in '([^']+)'", ("param", "target")),
    ("default_added",   r"Default value added to parameter '([^']+)' in '([^']+)'", ("param", "target")),
]

def parse_message(msg):
    """-> dict with whichever of name/owner/member/param/target the message carries."""
    for _, rx, keys in PATTERNS:
        m = re.search(rx, msg)
        if m:
            return dict(zip(keys, m.groups()))
    return {}


def bc_identifiers(row):
    """-> (owner, member) the client would have to name. owner may be None.

    `target` in a parameter message is either `Class.method` or a bare function.
    """
    f = parse_message(row["message"])
    if "target" in f:
        t = f["target"]
        return tuple(t.rsplit(".", 1)) if "." in t else (None, t)
    if "owner" in f:
        return f["owner"], f["member"]
    if "name" in f:
        return None, f["name"]
    return None, None


# Directories a library keeps beside what it ships. A change in one of them
# cannot reach a client, because no client can import it.
NON_PACKAGE = frozenset((
    "test", "tests", "testing", "docs", "doc", "examples", "example",
    "benchmarks", "benchmark", "dev_tools", "tools", "rtd_docs", "perf",
    "scripts", "conftest", "tests_integration", "unit_tests",
))


def module_in(path, roots):
    """-> the module a change lives in, or None when the file does not ship.

    `roots` are the top-level names the library publishes, read out of
    library_modules.csv -- the same file client discovery searched by. Deriving
    them from the paths breaking changes were found in instead put `test`,
    `tools`, `program` and `dev_tools` among them, and a client with its own
    tests/ package would then resolve through a root the library never shipped.

    The distribution directory in front is skipped (`cirq-core/cirq/...`,
    `qchem/pennylane_qchem/...`), but not when it is one a library keeps its
    tests and tooling in: `test/unit_tests/braket/aws/...` reaches a real root
    and still ships to nobody.
    """
    parts = [p for p in path.split("/") if p]
    for i, part in enumerate(parts):
        if part in roots:
            if any(x in NON_PACKAGE for x in parts[:i]):
                return None
            return module_of("/".join(parts[i:]))
    return None


def module_of(path):
    """-> the dotted module a repository path names.

    Short aliases need no resolving here. A client writing
    `dimod.BinaryQuadraticModel.to_json` and one writing the full
    `dimod.binary.binary_quadratic_model.BinaryQuadraticModel.to_json` both come
    out of the resolver with the same last two segments, and matching reads only
    those. Following re-exports through __init__.py -- which Zhang et al. do with
    runtime reflection -- would answer a question the matcher never asks.
    """
    parts = [p for p in path.split("/") if p]
    while parts and parts[0] in ("src", "python", "lib", "packages"):
        parts = parts[1:]
    if len(parts) > 1 and not parts[0].isidentifier() and parts[1].isidentifier():
        parts = parts[1:]
    parts[-1] = parts[-1].removesuffix(".py").removesuffix(".pyx")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def library_modules(repo_dir, shas, roots):
    """-> every dotted module the library ships, across these commits.

    Needed to tell `qiskit.pulse.builder.num_qubits` (a module's function) from
    `qiskit.QuantumCircuit.num_qubits` (an object's property) when the change
    names no enclosing class. Packages are included as well as leaves, so that
    `qiskit.transpile` -- a re-export read off the package -- resolves.
    """
    out = set()
    for sha in shas:
        r = subprocess.run(["git", "-C", str(repo_dir), "ls-tree", "-r",
                            "--name-only", sha], capture_output=True, text=True)
        for f in r.stdout.splitlines():
            if not f.endswith((".py", ".pyx")):
                continue
            m = module_in(f, roots)
            if not m:
                continue
            parts = m.split(".")
            for i in range(1, len(parts) + 1):
                out.add(".".join(parts[:i]))
    return out

"""Which modules a library offers each of its names from.

A breaking change names an identifier, and an identifier on its own does not say
which entity it is. `cirq.google.sim.Simulator` and `cirq.Simulator` are
different classes; so are `qiskit.qasm.node.Gate` and `qiskit.circuit.gate.Gate`,
and `qml.exp` and `pennylane.numpy.exp`. A client that wrote one of them meant
one of them, and telling which needs to know what each module offered.

This sits beside the detector because that is where the question is cheap: the
release pair's two commits are already open. Working it out downstream means
rebuilding from git what was in hand here, and the rebuilt version got it wrong
three ways -- an internal import read as a re-export, a wildcard read as
carrying a name, `__all__` not read at all.

So the re-export edges are read out of the package `__init__.py` files and the
question becomes reachability: starting from the module the client named, can
this name be followed down to the module the change was found in?

    qiskit/__init__.py           from qiskit.compiler import transpile
    qiskit/compiler/__init__.py  from .transpiler import transpile
    -> qiskit . transpile  reaches  qiskit.compiler.transpiler   the change matches

    cirq/__init__.py             from cirq.sim import Simulator
    -> cirq . Simulator    never reaches cirq.google.sim          it does not

One rule covers both kinds of change. For a removed re-export the module is a
link in the chain; for a changed function or class it is the end of it. Either
way it has to be on the path.

The graph is the union over every commit the study spans. A name that moved
between releases is reachable through both homes, which keeps this from dropping
clients of the older one -- the same worst-case stance the rest of the
measurement takes.
"""

import ast
import subprocess
import warnings
from collections import defaultdict

MAX_HOPS = 12   # deeper than any real re-export chain; stops cycles


class Library:
    """The modules a library ships and how names travel between them."""

    def __init__(self, modules=(), exports=None, defines=None):
        self.modules = set(modules)
        self.exports = exports or {}
        # What each module states itself, as opposed to what it forwards. A
        # module that defines a class does not import it, so asking only the
        # forwarding table drops the defining module from `offers` and empties
        # the entry points of every ordinary class or method change.
        self.defines = defines or {}

    def names_of(self, module):
        """The names this module offers, for expanding `from module import *`."""
        return self.exports.get(module, {}).keys()

    def offers(self, name, target, wildcards=True, held=False):
        """-> the packages a client could read `name` off and get `target`'s.

        The question a removed re-export really asks. A name that moved inside a
        package breaks whoever named the module it left and nobody who named the
        package: `from openfermion import MolecularData` survived it moving from
        hamiltonians to chem, `from openfermion.hamiltonians import
        MolecularData` did not. One boolean cannot say that; the set of entry
        points can.

        `held` says the caller already knows the target offered the name. The
        detector knows it for a removed re-export -- that is what it detected --
        and the graph does not, because an ordinary module's imports leave no
        edge behind. Without it every alias_removal, 40% of the corpus, came out
        with no entry point at all and so reached no client.
        """
        # Membership of `modules` is not enough on its own: a module keeps its
        # place in the tree after it stops offering a name, so accepting the
        # target unconditionally put the change's own module on both sides of
        # every removal and made dwave-cloud-client look as if not one of its
        # 227 changes took a name away from anywhere. The target counts when it
        # states the name or forwards it, and not otherwise.
        def holds(m):
            return (name in self.defines.get(m, ())
                    or name in self.exports.get(m, ()))

        return {m for m in self.modules
                if ((held or holds(m)) if m == target
                    else (m in self.exports
                          and self.reaches(m, name, target, wildcards)))}

    def reaches(self, module, name, target, wildcards=True):
        """Can `name`, read off `module`, be followed to `target`?

        `from X import *` is an edge that carries every name at once, which is
        right when asking where an entity lives but wrong when asking which
        module handed a name over. dimod's package star-imports its composites,
        so following wildcards let `dimod.SampleSet` reach a composite that
        merely imported SampleSet for its own use -- and a re-export removed
        there was counted against 177 clients who get the name from elsewhere.
        Set `wildcards=False` to require every hop to name what it carries.
        """
        if module == target:
            return True
        seen, frontier = {module}, [module]
        for _ in range(MAX_HOPS):
            nxt = []
            for m in frontier:
                e = self.exports.get(m)
                if not e:
                    continue
                srcs = e.get(name, frozenset())
                if wildcards:
                    srcs = srcs | e.get("*", frozenset())
                for src in srcs:
                    if src == target:
                        return True
                    if src not in seen:
                        seen.add(src)
                        nxt.append(src)
            if not nxt:
                return False
            frontier = nxt
        return False


def _tree(repo_dir, sha):
    r = subprocess.run(["git", "-C", str(repo_dir), "ls-tree", "-r", sha],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        meta, _, path = line.partition("\t")
        parts = meta.split()
        if len(parts) >= 3:
            yield parts[2], path


def _blobs(repo_dir, shas):
    """-> (path, text) for every module across these commits, read once each.

    Keyed by blob id, so a file that did not change between releases is read
    once however many commits it appears in.
    """
    want = {}
    for sha in shas:
        for oid, path in _tree(repo_dir, sha):
            if path.endswith(".py"):
                want[oid] = path
    if not want:
        return
    r = subprocess.run(["git", "-C", str(repo_dir), "cat-file", "--batch"],
                       input=("\n".join(want) + "\n").encode(),
                       capture_output=True)
    data, pos = r.stdout, 0
    for oid in want:
        nl = data.find(b"\n", pos)
        if nl < 0:
            return
        header = data[pos:nl].split()
        if len(header) < 3:
            return
        size = int(header[2])
        yield want[oid], data[nl + 1:nl + 1 + size].decode("utf-8", "replace")
        pos = nl + 1 + size + 1


def _dunder_all(tree):
    """-> the names a module declares in __all__, or None if it declares none."""
    for n in tree.body:
        targets = (n.targets if isinstance(n, ast.Assign)
                   else [n.target] if isinstance(n, ast.AnnAssign) else [])
        if not any(isinstance(t, ast.Name) and t.id == "__all__" for t in targets):
            continue
        v = n.value
        if isinstance(v, (ast.List, ast.Tuple, ast.Set)):
            return {e.value for e in v.elts
                    if isinstance(e, ast.Constant) and isinstance(e.value, str)}
    return None


def _is_shim(tree):
    """A module that is nothing but imports exists to forward them.

    qiskit/tools/visualization.py is one line, `from qiskit.visualization import
    *`, with no __all__ and no code of its own. Requiring __all__ would drop it,
    and dropping it lost the one client in a hundred-row sample that reached
    circuit_drawer through qiskit.tools. A module with statements of its own is
    a different thing: its imports are for its own use.
    """
    body = [n for n in tree.body
            if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
    return bool(body) and all(isinstance(n, (ast.Import, ast.ImportFrom))
                              for n in body)


def build(repo_dir, shas, roots, module_of):
    """-> Library, from the files that hand names on across these commits.

    Only re-export sites count: a package `__init__.py`, a module that declares
    `__all__`, or a module that is nothing but imports. Each of those has said,
    one way or another, that the names passing through are on offer.

    Every other module's imports are its own business. dimod's scalecomposite
    imports SampleSet to use it, not to offer it, and treating that as an edge
    made `dimod.SampleSet` resolve into a composite that never published the
    name -- 177 clients counted against a re-export removal that broke none of
    them.
    """
    modules, exports = set(), defaultdict(lambda: defaultdict(set))
    defines = defaultdict(set)
    for sha in shas:
        for _, path in _tree(repo_dir, sha):
            if path.endswith((".py", ".pyx")):
                m = module_of(path, roots)
                if m:
                    parts = m.split(".")
                    for i in range(1, len(parts) + 1):
                        modules.add(".".join(parts[:i]))

    for path, text in _blobs(repo_dir, shas):
        pkg = module_of(path, roots)
        if pkg is None:
            continue
        is_pkg = path.endswith("__init__.py")
        # `from . import x` means the containing package. For __init__.py that
        # is the module itself; for a plain module it is its parent.
        home = pkg.split(".")
        if not is_pkg:
            home = home[:-1]
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError):
            continue
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defines[pkg].add(n.name)
            elif isinstance(n, ast.Assign):
                defines[pkg].update(t.id for t in n.targets
                                    if isinstance(t, ast.Name))
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                defines[pkg].add(n.target.id)

        offered = None
        if not is_pkg:
            offered = _dunder_all(tree)
            if offered is None and not _is_shim(tree):
                continue          # an ordinary module hands nothing on
        for n in ast.walk(tree):
            if not isinstance(n, ast.ImportFrom):
                continue
            if n.level:                       # from .x import y
                up = n.level - 1
                base = home[:len(home) - up] if up else home
                if not base:
                    continue
                src = ".".join(base + ([n.module] if n.module else []))
            elif n.module and n.module.split(".")[0] in roots:
                src = n.module
            else:
                continue                      # a third-party import, not ours
            for a in n.names:
                name = a.asname or a.name
                if offered is not None and name not in offered:
                    continue
                exports[pkg][name].add(src)
    return Library(modules, {k: dict(v) for k, v in exports.items()},
                   dict(defines))

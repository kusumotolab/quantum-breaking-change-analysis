"""Resolve what a client file names, through its own import aliases.

This is Algorithm 1 of DLocator (Wang et al., "Exploring How Deprecated Python
Library APIs Are (Not) Handled", ESEC/FSE 2020): parse to an AST, build an alias
table from the import statements, then rewrite every reference through that table
into the fully qualified path the library knows it by. Python gives a client
several ways to say the same thing --

    from qiskit.circuit import QuantumCircuit ;  QuantumCircuit(2)
    from qiskit import circuit                ;  circuit.QuantumCircuit(2)
    from qiskit import circuit as c           ;  c.QuantumCircuit(2)
    import qiskit                             ;  qiskit.circuit.QuantumCircuit(2)

-- and resolving them is the paper's stated contribution, "a long-run challenge"
in its words.

Three things are collected that DLocator does not, each forced by the input being
breaking changes rather than deprecations:

  attribute accesses  DLocator keeps only call nodes (`func_calls_visitor.py`),
                      which is enough when the deprecated thing is a function.
                      3,229 of our changes remove a field and 304 change an
                      attribute's type; neither is ever a call. Zhang et al. found
                      AttributeError behind 48% of real Python API issues.
  imported names      14,053 changes -- 40%, the largest group -- remove a
                      re-exported name. `from qiskit import X` breaks at the
                      import, not at a call.
  call targets        3,745 changes are to `__init__`. Nobody writes
                      `obj.__init__(...)`, so matching that name finds nothing;
                      the client wrote `Owner(...)`, and the matcher needs to know
                      which resolved paths were called.

The receiver has to be resolved, not just the attribute name. Collecting bare
`.foo` for every attribute in the file makes the measure meaningless: `.energy`,
`.variables` and `.data` appear throughout optimisation code whatever object they
sit on, and matching on the name alone put `BinaryQuadraticModel.energy` in 293
of 730 dimod clients. Resolving receivers dropped the API-side L1 rate from 82.2%
to 57.6%.
"""

import ast
import warnings
from collections import defaultdict


class Usage:
    """Everything one client file (or repository) names from the studied libraries."""

    def __init__(self, track=False):
        self.modules = set()      # dotted library modules imported
        self.names = set()        # bare names bound by `from lib import name`
        self.resolved = set()     # library-rooted dotted paths referenced
        self.called = set()       # of those, the ones in call position
        self.imported = set()     # (module, name) each from-import brought in
        self.star = False
        # Where each path was written, for manual checking of a sample. Off by
        # default: the measurement needs the set, not the provenance, and
        # keeping every site costs memory across 15,228 repositories.
        self.track = track
        self.where = defaultdict(list) if track else None
        self.file = None

    def feed(self, src, roots, exports=None):
        """Add one file's uses. `roots` are the top-level names the libraries ship.

        `exports` maps a library module to the names it offers, and is what makes
        `from qiskit import *` resolvable: without it the client writes
        `QuantumCircuit(2)` and nothing in the file says where the name came
        from.
        """
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")   # client code trips SyntaxWarning
                tree = ast.parse(src)
        except (SyntaxError, ValueError, RecursionError):
            return False

        alias = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name.split(".")[0] not in roots:
                        continue
                    self.modules.add(a.name)
                    if a.asname:
                        alias[a.asname] = a.name
                    else:
                        # `import qiskit.circuit` binds `qiskit`, and the client
                        # then writes the whole path again. Binding the head to
                        # the dotted name repeats a segment -- qiskit.circuit.X
                        # would resolve to qiskit.circuit.circuit.X. DLocator
                        # keys on the dotted name instead and so never matches
                        # on the head at all.
                        head = a.name.split(".")[0]
                        alias[head] = head
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                if n.module.split(".")[0] not in roots:
                    continue
                self.modules.add(n.module)
                for a in n.names:
                    if a.name == "*":
                        self.star = True
                        for name in (exports or {}).get(n.module, ()):
                            alias.setdefault(name, f"{n.module}.{name}")
                    else:
                        self.names.add(a.name)
                        self.imported.add((n.module, a.name))
                        alias[a.asname or a.name] = f"{n.module}.{a.name}"
                        if self.track:
                            self.where[a.name].append((self.file, n.lineno))

        def resolve(node):
            """-> the library path this expression stands for, or None.

            Recursive rather than a walk up an attribute chain, because the
            receiver is often not a plain name. `QuantumCircuit(2).measure_all()`
            is the ordinary way to write it, and a chain walk gives up at the
            call: that one form was silently resolving to the class only, so
            every member reached through a constructor read as L0 instead of L1.

            A call stands for what was called and a subscript for what was
            indexed, which is the same convention the assignment pass uses when
            it lets `qc = QuantumCircuit(2)` make `qc.measure_all` resolvable.
            """
            if isinstance(node, ast.Name):
                return alias.get(node.id)
            if isinstance(node, ast.Call):
                return resolve(node.func)
            if isinstance(node, ast.Attribute):
                base = resolve(node.value)
                return f"{base}.{node.attr}" if base else None
            if isinstance(node, ast.Subscript):
                return resolve(node.value)
            return None

        # Names bound to something the library produced. Assignment is the
        # obvious one -- `bqm = BinaryQuadraticModel(...)` has to make
        # `bqm.energy` resolvable -- but three more carry a library object into a
        # local name just as definitely, and each was measured on a sample of
        # client files before being added: a type annotation says outright what a
        # parameter is (977 of 3,491 Qiskit files), a `with` binds what the
        # context manager returned, and an annotated assignment states the type.
        #
        # `for x in expr` and tuple unpacking are deliberately left out. What
        # they bind is an element of what the library returned, not the thing
        # itself, and calling `circuit.data`'s elements circuits would invent
        # uses that are not there.
        for _ in range(2):
            for n in ast.walk(tree):
                tgt = val = None
                if isinstance(n, ast.Assign) and len(n.targets) == 1:
                    tgt, val = n.targets[0], n.value
                elif isinstance(n, ast.AnnAssign) and n.annotation is not None:
                    tgt, val = n.target, n.annotation
                elif isinstance(n, ast.With):
                    for item in n.items:
                        if isinstance(item.optional_vars, ast.Name):
                            path = resolve(item.context_expr)
                            if path:
                                alias.setdefault(item.optional_vars.id, path)
                    continue
                elif isinstance(n, ast.arg) and n.annotation is not None:
                    path = resolve(n.annotation)
                    if path:
                        alias.setdefault(n.arg, path)
                    continue
                if not isinstance(tgt, ast.Name) or val is None:
                    continue
                path = resolve(val.func if isinstance(val, ast.Call) else val)
                if path:
                    alias.setdefault(tgt.id, path)

        for n in ast.walk(tree):
            if isinstance(n, (ast.Attribute, ast.Name)):
                path = resolve(n)
                if path:
                    self.resolved.add(path)
                    if self.track:
                        self.where[path].append((self.file, getattr(n, "lineno", 0)))
            elif isinstance(n, ast.Call):
                path = resolve(n.func)
                if path:
                    self.called.add(path)
                # getattr(obj, "name") is the one dynamic access that is not
                # dynamic: the name is right there.
                if (isinstance(n.func, ast.Name) and n.func.id == "getattr"
                        and len(n.args) > 1
                        and isinstance(n.args[1], ast.Constant)
                        and isinstance(n.args[1].value, str)):
                    base = resolve(n.args[0])
                    if base:
                        self.resolved.add(f"{base}.{n.args[1].value}")
            elif isinstance(n, ast.ClassDef):
                # A client that subclasses a library class reaches its members
                # through `self`, which no alias can name. Resolving those
                # inside the class body is scoped on purpose: binding `self`
                # in the alias table would leak into every other class in the
                # file.
                paths = [p for p in (resolve(b) for b in n.bases) if p]
                for sub in ast.walk(n):
                    if (isinstance(sub, ast.Attribute)
                            and isinstance(sub.value, ast.Name)
                            and sub.value.id == "self"):
                        for base in paths:
                            self.resolved.add(f"{base}.{sub.attr}")
        # `names` stays what the imports brought in. Local bindings must not join
        # it: a client is free to call a variable SampleSet.
        return True

    def index(self):
        """Fold the resolved paths into hash sets, so matching is O(1) per change.

        Scanning every path per change is what this used to do: fine for dimod
        (516 x 730) and hopeless for Qiskit (14,085 x 9,689). Only two questions
        are ever asked of a path -- is this identifier its last segment, and is
        this pair its last two -- so both are precomputed, for references, calls
        and base classes alike.
        """
        def fold(paths):
            tails, pairs = set(), set()
            for p in paths:
                parts = p.split(".")
                tails.add(parts[-1])
                if len(parts) >= 2:
                    pairs.add((parts[-2], parts[-1]))
            return tails, pairs

        self.tails, self.pairs = fold(self.resolved)
        self.call_tails, _ = fold(self.called)
        # Importing a name is itself a reference -- that is the whole of what a
        # removed re-export breaks -- but it is not a call, so `names` joins only
        # the reference side.
        self.tails |= self.names

        # For a change with no enclosing class, what matters is whether the
        # client reached the name through a module or through an object. Both
        # end in the same identifier, so the prefix has to be kept and checked
        # against the library's module list: `qiskit.pulse.builder.num_qubits`
        # is the pulse DSL function, `qiskit.QuantumCircuit.num_qubits` is a
        # property of a circuit, and matching on the tail alone called every
        # client of the second a client of the first.
        self.by_member = defaultdict(set)
        for p in self.resolved:
            head, _, last = p.rpartition(".")
            if head:
                self.by_member[last].add(head)
        for m, name in self.imported:
            self.by_member[name].add(m)

        # Every dotted prefix of every imported module, so `covers` is a lookup
        # rather than a scan. Asking it per (change, client) the other way is
        # 14,085 x 9,689 scans of a module list for Qiskit alone.
        self.module_prefixes = set()
        for m in self.modules:
            parts = m.split(".")
            for i in range(1, len(parts) + 1):
                self.module_prefixes.add(".".join(parts[:i]))
        return self

    def covers(self, mod):
        """Does this client import the module a change lives in, or part of it?

        True when the client imports the module itself, an ancestor of it (`import
        qiskit` for a change in qiskit.circuit), or something under it (`import
        qiskit.circuit.library` for a change in qiskit.circuit).
        """
        if not mod:
            return False
        if mod in self.module_prefixes:      # mod itself, or an ancestor of one
            return True
        parts = mod.split(".")
        return any(".".join(parts[:i]) in self.modules for i in range(1, len(parts)))

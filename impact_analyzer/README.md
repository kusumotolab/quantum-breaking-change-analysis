# impact_analyzer

`bc_detector` says what a library broke. This package says **who was using it**.

## What it borrows

Its skeleton is **Algorithm 1 of DLocator (Wang et al., "Exploring How Deprecated Python
Library APIs Are (Not) Handled", ESEC/FSE 2020)**, taken as is.

```
1. parse into an AST
2. build an alias table from the import statements
     import a.b as c        ->  c = a.b
     from a.b import x      ->  x = a.b.x
3. resolve references to fully qualified names through the alias table
4. match them against the set of target APIs
```

In Python a client can write the same API in many ways, and resolving that statically is
the point of that paper ("a long-run challenge by the literature"). This package does not
reinvent it.

## What it extends

Three things, all because **the input is breaking changes rather than deprecated APIs**.

| | Extension | Why it is needed |
|---|---|---|
| Attribute access | Collect `ast.Attribute` as well as `ast.Call` | DLocator collects only call nodes (`func_calls_visitor.py`), which was enough because what gets deprecated is almost always a function. Breaking changes include `field_removal` and `attribute_type_change`, which never appear as calls. In Zhang et al.'s Table IV, 48% of the real issues are `AttributeError` |
| Import statements | Match the bound name itself | An `alias_removal`, such as the removal of `from qiskit import X`, breaks at the import, not at a call |
| Constructors | Read `__init__` as "the class is called" | Nobody writes `obj.__init__(...)`, so matching the name as is would never succeed |

DLocator binds `import a.b` (without an alias) incorrectly. Python binds `a` with this
statement, so `a.b.c` is the full path, but DLocator keys it as `a.b` and fails to look up
the first segment. Fixing it is a bug fix, not a change of method.

Other dunders (`__eq__` used as `a == b`, `__call__` used as `obj(...)`) are not handled
halfway; they are stated as a limit (see below).

## The receiver is always resolved

Collecting attribute names alone is not enough. `.energy`, `.variables` and `.data` appear
all over optimization code, whatever object they are attached to, so matching by name
alone would attribute them to a library's class wherever they appear. The receiver of an
attribute is therefore resolved.

Assignments are followed too. If `bqm.energy` cannot be resolved through
`bqm = BinaryQuadraticModel(...)`, the most ordinary way of writing it is lost.

## Levels (L0 / L1)

| | Meaning |
|---|---|
| `L0` | The client names the enclosing class (Xavier et al.'s rule) |
| `L1` | The client uses the changed member itself |

Xavier et al. (SANER 2017) write that types are looked up directly by their fully
qualified names, while methods and fields are matched through **the import of the
enclosing type**. In Java, `import com.foo.Bar` names a class, so this is a rule at the
granularity of classes.

**Read at the granularity of modules, it becomes meaningless in Python.** `import qiskit`
pulls in the whole package, so every client of qiskit would match every breaking change of
qiskit. It is therefore not kept as a level. Whether the client imports the module remains
as a gate of the matching.

Both levels are reported because they answer different questions: L0 is the loose upper
bound of exposure, and L1 is the closer estimate of use. Reporting only the upper bound
would overstate the impact.

## Modules

| | |
|---|---|
| `source.py` | What the client's own code is (leaving out environment directories and files the library itself published). Reading notebooks |
| `resolver.py` | Algorithm 1. A `Usage` holds the resolved references, calls and base classes of one repository |
| `matcher.py` | The L0 / L1 decision |

This package does not import `bc_detector`. Which module offers what
(`library_model/exports.py`) and the vocabulary of the change messages
(`library_model/messages.py`) are in a third package shared with the detector.

## The same spelling is not always the same thing

`qiskit.pulse.schedule.draw` and `qc.draw()`, `cirq.google.sim.Simulator` and
`cirq.Simulator`, `qml.exp` and `pennylane.numpy.exp` are different things. Conversely,
`pennylane.ops.qubit.parametric_ops.RY` and `qml.RY` are the same thing, but clients do not
write where it is defined.

**Neither can be solved from the client side alone.** What is needed is which modules the
name could be read from before the change. `detect_bc.py` works this out while it holds
both commits of the release pair open, and writes it to the `offered_before` column of
`bc_issues.csv`. Matching checks against that set (`matcher.py`).

Do not rebuild it downstream. A version that reread `__init__.py` on the RQ2 side to build
the graph read imports for internal use as re-exports, read `from X import *` as evidence
that a name was carried, and ignored `__all__`.

The driver is `../scripts/rq2/measure_impact.py`.

## Limits

- **Argument values are not inspected.** `TypeError` makes up 31% of Zhang et al.'s real
  issues, but matching actual arguments would need constant propagation. A change to
  parameters is counted at L1 whenever the client calls the function, taking the same
  worst-case position as Xavier et al. DLocator acknowledges the same limit.
- **Star imports are expanded only to the names the library's modules offer.**
  `from qiskit import *` is resolved through the names each module offers in the studied
  releases (`library_model/exports.py`); a name a module provides at runtime only is not seen.
- **Dynamic access such as `getattr`** is not caught.
- **Dunders other than the constructor** (`__eq__`, `__call__`, and so on) are matched only
  at L0, since their use is not written as their name.

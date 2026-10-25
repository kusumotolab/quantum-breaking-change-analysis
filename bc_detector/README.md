# Detected categories and their correspondence to existing taxonomies

This document lists the categories of breaking changes (BCs) this detector reports,
and how they correspond to the taxonomies of prior work.

Two taxonomies are referenced:

- **Zhang et al., "How Do Python Framework APIs Evolve? An Exploratory Study" (SANER 2020)**:
  the 14 API evolution patterns of Table II (11 of them breaking)
- **Du and Ma, "AexPy: Detecting API Breaking Changes in Python Packages" (ISSRE 2022)**:
  the change kinds its diff rules emit

AexPy cites Zhang et al., and its taxonomy subsumes Zhang's breaking patterns.
Hence **all 16 categories of this detector correspond to an AexPy category, and 11 of
them also correspond to Zhang Table II**. The detector defines no category of its own.

In the code, the mapping is `ZHANG_TABLE2_INDEX` in `detector.py`, and the conversion
from AexPy's output is `KIND_MAP` in `../scripts/rq1/aexpy_issues.py`.

## Naming of bc_type

A name is `<target>_<change>`, and **always ends in a noun of change**.

| Change | Suffix | Examples |
|---|---|---|
| Something disappears | `_removal` | `class_removal`, `alias_removal` |
| Something is added | `_addition` | `required_param_addition` |
| The content changes | `_change` | `default_value_change`, `attribute_type_change` |

Only `param_reordering` does not end in one of these suffixes. It keeps the pattern
name "Parameter Reordering" of Zhang Table II as is.

## Mapping

`bc_type` and `zhang_index` are the values written to `results/rq1/bc_issues.csv`.
**Each category's definition is taken as is from the reference studies.**

| bc_type | What happened | Zhang Table II | AexPy kind |
|---|---|---:|---|
| `class_removal` | A public class disappears | 1 Class Removal | `RemoveClass` |
| `method_removal` | A public function or method disappears | 3 Method Removal | `RemoveFunction` / `RemoveMethod` |
| `required_param_addition` | A parameter without a default is added. Earlier calls now lack an argument | 5 Required Parameter Addition | `AddRequiredParameter` |
| `required_param_removal` | A parameter without a default is removed. Calls that passed it no longer go through | 6 Required Parameter Removal | `RemoveRequiredParameter` |
| `param_reordering` | A parameter present on both sides changes position, including when another parameter is inserted before it or removed. A positional call binds to a different parameter | 7 Parameter Reordering | `MoveParameter` |
| `optional_param_addition` | A parameter with a default is added | 8 Optional Parameter Addition | `AddOptionalParameter` |
| `optional_param_removal` | A parameter with a default is removed | 9 Optional Parameter Removal | `RemoveOptionalParameter` |
| `default_value_addition` | A required parameter gets a default | 10 Parameter Default Value Addition | `AddParameterDefault` |
| `default_value_removal` | A default is dropped and the parameter becomes required | 11 Parameter Default Value Removal | `RemoveParameterDefault` |
| `default_value_change` | A default changes to another value. Calls that omit the argument behave differently | 12 Parameter Default Value Change | `ChangeParameterDefault` |
| `field_removal` | A public attribute disappears. `@property` belongs here too | 13 Field Removal | `RemoveAttribute` / `RemoveInstanceAttribute` |
| `alias_removal` | A name a module bound disappears. Imports through that module no longer go through | — | `RemoveAlias` |
| `base_class_removal` | A class no longer inherits from one of its base classes | — | `RemoveBaseClass` |
| `attribute_type_change` | An attribute's type becomes another type | — | `ChangeAttributeType` |
| `var_positional_removal` | `*args` disappears. Calls that passed extra positional arguments no longer go through | — | `RemoveVarPositional` |
| `var_keyword_removal` | `**kwargs` disappears. Calls that passed unknown keywords no longer go through | — | `RemoveVarKeyword` |

Every breaking pattern of Zhang Table II (1, 3, 5–13) is covered.

### Borderline calls

This section only fills in what the table above leaves open.

**`@property` is an attribute, not a method.**
In AexPy's API model, a `def` decorated with `@property` / `@cached_property` becomes
an `AttributeEntry` (with a `property: bool` flag, `aexpy/models/description.py`),
not a `FunctionEntry`. Its removal is therefore `field_removal`, not `method_removal`.

**Class members are counted with inheritance.**
AexPy collects members by following `ClassEntry.mros`. A member still reachable
through a base class has not disappeared from the class.

**For parameter additions and default changes, the two taxonomies split on whether the parent is a class.**
AexPy treats `AddOptionalParameter` / `AddParameterDefault` / `ChangeParameterDefault`
differently depending on whether the parent is a `ClassEntry`, and considers them
non-breaking for module-level functions. Zhang Table II patterns 8, 10 and 12 do not
distinguish the parent (the `Element` column groups patterns 5–12 together as
`Method (m)`, with the footnote "functions in a class as well as those out of class").
This detector follows Zhang and reports them.

**An alias removal counts only when the same path does not resolve in the new API.**
AexPy's `RemoveAlias` fires on `new.resolve(f"{a.id}.{name}") is None`.
If the definition moved elsewhere but the old module binds the same name again by
re-exporting it, the change does not fall into this category.

## Detections folded into existing categories

Three kinds of change are visible only to static analysis, or look different under
dynamic analysis. **None of them gets a new category.** Each is reported in the
existing category the two taxonomies assign, and the extra information goes into
the message.

| Detected | Reported bc_type | Basis |
|---|---|---|
| Class rename | `class_removal` (Zhang 1) | Zhang's matching rule is `c ∈ C ∧ c ∉ C′`, which a rename satisfies. The new name is Class Addition (2), which is non-breaking, so it is not reported |
| Function or method rename | `method_removal` (Zhang 3) | Same as above (`m ∈ M ∧ m ∉ M′`) |
| Narrowing of a parameter kind | `required_param_removal` (6) or `optional_param_removal` (9) | AexPy's `matchParameters` returns `(old, None)` for the parameter, that is, models it as a removal. Whether it is 6 or 9 follows the old parameter's `optional` |

A rename is inferred only when, within one comparison unit, exactly one public name
disappears and exactly one appears, and it is noted in the message as
`(possibly renamed to 'X')`. A wrong guess still leaves a removal, which is the
correct category, so an error of the heuristic never becomes an error of category.

A narrowing of a parameter kind is one of the following four transitions. Each one
takes away a way of passing the argument that callers could use before.

```
positional_or_keyword -> keyword_only      breaks positional calls
positional_or_keyword -> positional_only   breaks keyword calls
positional_only       -> keyword_only
keyword_only          -> positional_only
```

The opposite direction (a relaxation) accepts every earlier call. It is therefore not
breaking and is not reported.

## Out of scope

### Non-breaking patterns of Zhang Table II

These are deliberately not detected.

| Index | Pattern |
|---:|---|
| 2 | Class Addition |
| 4 | Method Addition |
| 14 | Field Addition |

### Categories AexPy has and this detector does not

These need information that a single-file AST diff cannot give, so the detector has
no rule for them. They are named by the same convention, and the comparison script
reports them under these names as out of scope (`OUT_OF_SCOPE` in
`../scripts/rq1/recall_vs_aexpy.py`).

| bc_type | AexPy kind | Information needed |
|---|---|---|
| `module_removal` | `RemoveModule` | The removal of a module or file itself, which a method that compares pairs of files cannot handle |
| `abstract_base_class_deimplementation` | `DeimplementAbstractBaseClass` | A class hierarchy resolved across files |
| `param_type_change` | `ChangeParameterType` | Type inference |
| `return_type_change` | `ChangeReturnType` | Type inference |

## What counts as public API

The criterion is **not whether a name can be imported**. In Python, members treated
as private and test modules can be imported too, so that criterion would stretch
the public API to nearly every reachable name. This tool follows the definition of
the reference studies.

Zhang et al. are explicit about this. They acknowledge that no language mechanism
prevents access, and treat names as private **by naming convention**.

> Python has no access modifiers. Python developers often follow a widely-adopted
> convention to make the name of class members that should be treated as "private"
> start with underscores. However, there is **no language-level mechanism to prevent
> accessing** such "private" members of library modules.

| Target | Treatment | Basis |
|---|---|---|
| `_private.py`, `_private` members | Excluded | Zhang et al. above (naming convention). AexPy also has `if fa.private: rank = min(rank, Low)` |
| `tests/`, `foo_test.py` | Excluded | Ferdous et al. (from which this tool's file filter is ported): "exclude non-essential directories (e.g. tests, examples, etc)" |
| Fully qualified names inside library modules | **Included** | Zhang et al. extract long fully qualified names as APIs too (see below). AexPy also ranks the removal of an alias to an internal target as High |
| Imports of external or standard libraries (`import os`) | Excluded | AexPy lowers them to rank Low as `RemoveExternalAlias` |

The line is drawn by two questions: whether something is a component of the library,
and whether a name is in the namespace of a library module. Test code is not a
feature of the library, so it fails the first. `qiskit/transpiler/transpiler.py`,
on the other hand, is a genuine library module, so a name bound there passes the second.

### Why fully qualified names are included

When `from qiskit.converters import dag_to_circuit` is removed,
`qiskit.transpiler.transpiler.dag_to_circuit` does raise ImportError.
Zhang et al. count names of this form as APIs.

> In practice, Python developers often leverage this feature to map long fully
> qualified names of certain APIs to shorter ones. For example, in TensorFlow,
> **`tf.python.ops.array_ops.concat` is mapped to `tf.concat`**.

The same paper lists unifying API aliases as future work, which states that it
counts the long and the short name as separate APIs.

> we plan to enhance the API change extraction algorithm
> (e.g., **recognizing and unifying API aliases caused by mapping**)

## References

- Z. Zhang, H. Zhu, M. Wen, Y. Tao, Y. Liu, and Y. Xiong,
  "How Do Python Framework APIs Evolve? An Exploratory Study,"
  *SANER 2020*, pp. 81–92.
- X. Du and J. Ma, "AexPy: Detecting API Breaking Changes in Python Packages,"
  *ISSRE 2022*, pp. 470–481. doi:10.1109/ISSRE55969.2022.00052
- J. Ferdous et al., "Safer Builders, Risky Maintainers: A Comparative Study of
  Breaking Changes in Human vs Agentic PRs," *MSR 2026*.
  (`filters.py` ports its method.)

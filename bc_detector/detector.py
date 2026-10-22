"""AST-based potential breaking change detector.

Detection rules were originally ported from code_analyzer.py in
AIDev_BC_Analyser, then extended to cover all breaking patterns of Zhang et
al. (SANER 2020) Table II: optional parameter addition (#8) and default
value addition/removal/change (#10-12). Structurally, the hunk comparison
logic is extracted into analyze_hunk(), so the detector accepts either a
git patch (analyze_patch) or two full source snapshots (analyze_sources).

Each detected issue is a dict {"type", "zhang_index", "message"}.
"type" is a slug for the BC pattern; "zhang_index" is the Index of the
corresponding breaking pattern in Table II of Zhang et al., "How Do Python
Framework APIs Evolve? An Exploratory Study" (SANER 2020), or None for
patterns not covered by Zhang et al.
"""

import ast
import re
import textwrap

# Cython keyword → Python equivalent mapping for pre-processing .pyx files.
# Applied in order; each transforms one construct at a time.
# Key semantics:
#   cpdef  = accessible from both C and Python  → keep as public def
#   cdef   = C-only (not accessible from Python) → keep as private def (prefix _cdef_)
#             so our detector's _ filtering excludes it from BC reports
_CYTHON_SUBS = [
    # 1. cdef class → class (cdef classes are Python-visible types)
    (re.compile(r'\bcdef\s+class\b'), 'class'),
    # 2. cpdef function → def (Python-accessible public method)
    (re.compile(r'\bcpdef\b[^(\n]*?(\w+)\s*(?=\()'), r'def \1'),
    # 3. cdef function → def _cdef_NAME (C-only; prefix makes it private → filtered out)
    (re.compile(r'\bcdef\b[^(\n]*?(\w+)\s*(?=\()'), r'def _cdef_\1'),
    # 4. Remaining cdef/cpdef lines without parens (variable/type declarations) → blank
    (re.compile(r'^\s*(?:cdef|cpdef)\b[^\n]*$', re.MULTILINE), ''),
    # 5. ctypedef lines → blank
    (re.compile(r'^\s*ctypedef\b[^\n]*$', re.MULTILINE), ''),
    # 6. include "..." → blank
    (re.compile(r'^\s*include\s+["\'][^"\']+["\']\s*$', re.MULTILINE), ''),
    # 7. C type annotations in function args: "int shots" → "shots", "double x" → "x"
    (re.compile(
        r'\b(?:unsigned\s+)?'
        r'(?:int|long|double|float|char|bint|Py_ssize_t|size_t|void)\s+(\w)'
    ), r'\1'),
]

# BC pattern slug -> Index in Zhang et al. (SANER 2020) Table II.
# Only breaking patterns appear here; the detector does not report
# non-breaking changes (additions of classes/methods/fields).
ZHANG_TABLE2_INDEX = {
    "class_removal": 1,
    "method_removal": 3,
    "required_param_addition": 5,
    "required_param_removal": 6,
    "param_reordering": 7,
    "optional_param_addition": 8,
    "optional_param_removal": 9,
    "default_value_addition": 10,
    "default_value_removal": 11,
    "default_value_change": 12,
    "field_removal": 13,
    # AexPy-aligned extensions (no Zhang et al. index)
    "var_positional_removal": None,
    "var_keyword_removal": None,
    "alias_removal": None,
    "base_class_removal": None,
    "attribute_type_change": None,
}

# Every slug above comes from one of the two reference taxonomies: patterns 1-13
# of Zhang et al. Table II (indices 5, 6, 8-12 are the parameter ones), or an
# AexPy change kind snake_cased (RemoveAlias -> alias_removal). The detector
# deliberately introduces no category of its own; three changes it can report
# that neither taxonomy names separately are folded into the closest existing
# pattern instead, and carry the extra detail in their message:
#
#   renamed class/method  -> class_removal (1) / method_removal (3).
#       Zhang's rule is "c in C and c not in C'", which a rename satisfies; the
#       new name is a Class/Method Addition, which is non-breaking (2 and 4).
#   parameter kind narrowed -> required/optional_param_removal (6 / 9).
#       AexPy's matchParameters yields (old, None) for such a parameter, i.e.
#       it models the change as a removal, with the old parameter's optionality
#       choosing between the two.

# Kind transitions that narrow how an existing parameter may be passed, and so
# break callers. The reverse transitions widen the signature and are not
# breaking (a keyword-only param becoming positional-or-keyword still accepts
# every call that worked before).
_NARROWING_KINDS = frozenset({
    ("positional_or_keyword", "keyword_only"),      # breaks positional callers
    ("positional_or_keyword", "positional_only"),   # breaks keyword callers
    ("positional_only", "keyword_only"),
    ("keyword_only", "positional_only"),
})


# Parameter kinds a caller can fill positionally: their order is part of the
# contract, so both take part in reordering detection.
_POSITIONAL_KINDS = ("positional_only", "positional_or_keyword")


# Decorators that turn a def into something callers read as an attribute
# rather than call. AexPy's API model records these as AttributeEntry, not
# FunctionEntry, so they belong to field_removal rather than method_removal.
_PROPERTY_DECORATORS = ("property", "cached_property")


def _is_property(node):
    """True for a def whose decorators make it read like an attribute."""
    for dec in node.decorator_list:
        if isinstance(dec, ast.Name) and dec.id in _PROPERTY_DECORATORS:
            return True
        if isinstance(dec, ast.Attribute) and dec.attr in _PROPERTY_DECORATORS:
            return True
    return False


_DOTTED_NAME = re.compile(r"^[A-Za-z_]\w*(\.[A-Za-z_]\w*)*$")


def _alias_map(tree):
    """{bound name: what it refers to} for a module's top-level imports."""
    aliases = {}
    for node in getattr(tree, "body", []):
        if isinstance(node, ast.Import):
            for a in node.names:
                aliases[a.asname or a.name.split(".")[0]] = a.name
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for a in node.names:
                if a.name != "*":
                    aliases[a.asname or a.name] = f"{node.module}.{a.name}"
    return aliases


def _canonical_name(expr, aliases):
    """A dotted expression rewritten through `aliases`, or None if not one.

    `qml.QueuingManager` under `import pennylane as qml` becomes
    `pennylane.QueuingManager`; a bare `QueuingManager` brought in by
    `from pennylane.queuing import QueuingManager` becomes
    `pennylane.queuing.QueuingManager`. Two spellings of the same import
    therefore compare equal.
    """
    if not expr or not _DOTTED_NAME.match(expr):
        return None
    head, _, rest = expr.partition(".")
    target = aliases.get(head, head)
    return f"{target}.{rest}" if rest else target


def make_issue(bc_type, message):
    return {"type": bc_type,
            "zhang_index": ZHANG_TABLE2_INDEX[bc_type],
            "message": message}


class BreakingChangeDetector:
    # ---- input adapters -------------------------------------------------

    def analyze_patch(self, patch, filename="unknown"):
        """Detect BCs from a unified diff string (hunk-fragment mode)."""
        reports = []
        for hunk in self.extract_code_hunks(patch):
            self.analyze_hunk(hunk["before"], hunk["after"], reports, filename)
        return reports

    def analyze_sources(self, src_before, src_after, filename="unknown"):
        """Detect BCs from two full source snapshots (snapshot mode).

        Full files always parse (as long as they are valid Python), so this
        mode avoids the hunk-fragment weaknesses: parse failures, false
        removals on intra-file moves, and rename rescue limited to one hunk.
        """
        reports = []
        self.analyze_hunk(src_before, src_after, reports, filename)
        return reports

    # ---- patch handling -------------------------------------------------

    def extract_code_hunks(self, patch):
        """Split a unified diff into per-hunk before/after pseudo-sources."""
        hunks = []
        if not patch:
            return hunks

        raw_hunks = re.split(r"^@@\s.*@@", patch, flags=re.MULTILINE)
        if len(raw_hunks) == 1:
            return hunks  # no @@ marker: the "preamble" is not a hunk
        raw_hunks = raw_hunks[1:]  # drop preamble before the first @@

        for raw in raw_hunks:
            if not raw.strip():
                continue
            src_before, src_after = [], []
            # Strip newlines only: .strip() would eat the indentation of the
            # first context line, dropping enclosing "class X:" headers (the
            # line no longer starts with " ") and so losing class context.
            for line in raw.strip("\n").splitlines():
                if line.startswith("-"):
                    src_before.append(line[1:])
                elif line.startswith("+"):
                    src_after.append(line[1:])
                elif line.startswith(" "):
                    src_before.append(line[1:])
                    src_after.append(line[1:])
            hunks.append({"before": "\n".join(src_before),
                          "after": "\n".join(src_after)})
        return hunks

    def parse_code_tree(self, source_code, filename=""):
        if not source_code.strip():
            return None
        try:
            dedented = textwrap.dedent(source_code)
            return ast.parse(dedented + "\npass")
        except SyntaxError:
            if not filename.endswith(".pyx"):
                return None
            # Best-effort: strip Cython-specific syntax and retry
            try:
                cleaned = self._strip_cython(dedented)
                return ast.parse(cleaned + "\npass")
            except SyntaxError:
                return None

    @staticmethod
    def _strip_cython(source):
        """Strip common Cython constructs to allow Python AST parsing of .pyx files."""
        for pattern, repl in _CYTHON_SUBS:
            source = pattern.sub(repl, source)
        return BreakingChangeDetector._fix_empty_bodies(source)

    @staticmethod
    def _fix_empty_bodies(source):
        """Insert 'pass' into class/def bodies left empty after Cython stripping."""
        _BLOCK_KEYWORDS = frozenset(
            ('class', 'def', 'async', 'if', 'elif', 'else', 'for',
             'while', 'try', 'except', 'finally', 'with'))
        out = []
        lines = source.splitlines()
        n = len(lines)
        for i, line in enumerate(lines):
            out.append(line)
            rstripped = line.rstrip()
            if not rstripped.endswith(':'):
                continue
            first_word = rstripped.lstrip().split()[0] if rstripped.strip() else ''
            if first_word not in _BLOCK_KEYWORDS:
                continue
            header_indent = len(line) - len(line.lstrip())
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            next_indent = (len(lines[j]) - len(lines[j].lstrip())) if j < n else -1
            if next_indent <= header_indent:
                out.append(' ' * (header_indent + 4) + 'pass')
        return '\n'.join(out)

    # ---- comparison core ------------------------------------------------

    def analyze_hunk(self, before_src, after_src, reports, filename=""):
        tree_before = self.parse_code_tree(before_src, filename)
        tree_after = self.parse_code_tree(after_src, filename)
        if not tree_before and not tree_after:
            return

        # Per-file import aliases, used to compare default values by what they
        # name rather than by how they are spelled. Reset on every call.
        self._aliases_before = _alias_map(tree_before)
        self._aliases_after = _alias_map(tree_after)

        # Public name filter at module level: honour __all__ if defined in before version
        all_before = self._get_all_exports(tree_before)

        def is_public_mod(name):
            if all_before is not None:
                return name in all_before
            return not name.startswith("_")

        # 1. Top-level classes (tree.body only — excludes nested/conditional classes)
        classes_before = self._get_toplevel(tree_before, ast.ClassDef)
        classes_after = self._get_toplevel(tree_after, ast.ClassDef)

        # A rename can only be pinned down when exactly one public name
        # disappears and exactly one appears. Deciding this per removed name
        # (as this used to) pairs every one of N removals with the same single
        # addition, emitting N bogus renames for one real change.
        removed_classes = [n for n in classes_before
                           if is_public_mod(n) and n not in classes_after]
        added_classes = [n for n in classes_after
                         if n not in classes_before and not n.startswith("_")]
        class_rename_to = (added_classes[0]
                           if len(removed_classes) == 1 and len(added_classes) == 1
                           else None)

        for name in removed_classes:
            # A rename is still a Class Removal under Zhang's rule; the likely
            # new name is reported as detail rather than as its own category.
            renamed = f" (possibly renamed to '{class_rename_to}')" if class_rename_to else ""
            reports.append(make_issue(
                "class_removal",
                f"BREAKING: Class '{name}' removed{renamed}."))

        for name, node_before in classes_before.items():
            if not is_public_mod(name) or name not in classes_after:
                continue
            node_after = classes_after[name]

            # Gap C: base class removal
            bases_before = {ast.unparse(b) for b in node_before.bases}
            bases_after = {ast.unparse(b) for b in node_after.bases}
            for base in sorted(bases_before - bases_after):
                if not base.startswith("_"):
                    reports.append(make_issue(
                        "base_class_removal",
                        f"BREAKING: Class '{name}' no longer inherits from '{base}'."))

            # field_removal + Gap D: attribute_type_change
            attrs_before = self.get_class_attributes(node_before)
            attrs_after = self.get_class_attributes(node_after)
            for attr, ann_before in attrs_before.items():
                if attr.startswith("_"):
                    continue
                if attr not in attrs_after:
                    reports.append(make_issue(
                        "field_removal",
                        f"BREAKING: Public attribute '{attr}' removed/renamed in class '{name}'."))
                else:
                    ann_after = attrs_after[attr]
                    # Falls short of the definition: AexPy's ChangeAttributeType
                    # resolves both types and ranks the change Compatible when the
                    # new type is compatible with the old, Medium only when it is
                    # not. Comparing the annotation text cannot tell the two apart,
                    # so a widening such as `int` -> `int | None` is reported here
                    # even though the definition calls it non-breaking.
                    if (ann_before is not None and ann_after is not None
                            and ann_before != ann_after):
                        reports.append(make_issue(
                            "attribute_type_change",
                            f"BREAKING: Type of attribute '{attr}' in class '{name}' "
                            f"changed from '{ann_before}' to '{ann_after}'."))

            # Public method removals and param changes (scoped to this class)
            methods_before = self._get_class_methods(node_before)
            methods_after = self._get_class_methods(node_after)
            # Same one-in/one-out rule as for classes (see above).
            removed_methods = [m for m in methods_before
                               if not m.startswith("_") and m not in methods_after]
            added_methods = [m for m in methods_after
                             if m not in methods_before and not m.startswith("_")]
            method_rename_to = (added_methods[0]
                                if len(removed_methods) == 1 and len(added_methods) == 1
                                else None)

            for mname, mnode_before in methods_before.items():
                # Skip private methods (single-underscore prefix)
                if mname.startswith("_") and not mname.startswith("__"):
                    continue
                if mname not in methods_after:
                    renamed = (f" (possibly renamed to '{method_rename_to}')"
                               if method_rename_to and not mname.startswith("__") else "")
                    reports.append(make_issue(
                        "method_removal",
                        f"BREAKING: Method '{mname}' removed from class '{name}'{renamed}."))
                else:
                    self._analyze_params(mnode_before, methods_after[mname], reports,
                                         is_method=True, owner=name)

        # 2. Top-level functions (tree.body only — excludes class methods and nested funcs)
        funcs_before = self._get_toplevel_funcs(tree_before)
        funcs_after = self._get_toplevel_funcs(tree_after)

        def func_reported(name):
            """Public module-level function the detector reports on."""
            if name.startswith("_") and not name.startswith("__"):
                return False  # private (single-underscore)
            # Dunders bypass __all__; they are never listed there.
            return name.startswith("__") or is_public_mod(name)

        # Same one-in/one-out rule as for classes (see above).
        removed_funcs = [n for n in funcs_before
                         if not n.startswith("_") and is_public_mod(n)
                         and n not in funcs_after]
        added_funcs = [n for n in funcs_after
                       if n not in funcs_before and not n.startswith("_")]
        func_rename_to = (added_funcs[0]
                          if len(removed_funcs) == 1 and len(added_funcs) == 1
                          else None)

        for name, node_before in funcs_before.items():
            if not func_reported(name):
                continue
            if name not in funcs_after:
                renamed = (f" (possibly renamed to '{func_rename_to}')"
                           if func_rename_to and not name.startswith("__") else "")
                reports.append(make_issue(
                    "method_removal",
                    f"BREAKING: Function '{name}' removed{renamed}."))
            else:
                self._analyze_params(node_before, funcs_after[name], reports)

        # 3. Gap B: re-exported names removed (alias_removal)
        pkg_root = self._infer_package_root(filename)
        locally_defined = (set(classes_before) | set(funcs_before)
                           | set(classes_after) | set(funcs_after))
        reexports_before = self._get_reexported_names(tree_before, pkg_root, locally_defined)
        reexports_after = self._get_reexported_names(tree_after, pkg_root, locally_defined)
        # A name that some other module-level import still binds has not left
        # the namespace, even though the internal import that used to provide
        # it is gone: "import pkg.numpy as np" becoming "import numpy as np"
        # keeps np importable.
        still_imported = self._get_imported_names(tree_after)
        for name in sorted(reexports_before - reexports_after - still_imported):
            reports.append(make_issue(
                "alias_removal",
                f"BREAKING: Re-exported name '{name}' removed from module."))

        # 4. Module-level variable/constant removals (field_removal).
        # Covers public constants (PY2, NORMAL, CPU_COUNT, etc.) removed from a module.
        # Excludes names already covered by class/function/re-export detection.
        already_covered = (set(classes_before) | set(funcs_before) | reexports_before
                           | set(classes_after) | set(funcs_after) | reexports_after)
        modvars_before = self._get_module_vars(tree_before, already_covered)
        modvars_after = self._get_module_vars(tree_after, already_covered)
        for name in sorted(modvars_before - modvars_after):
            if not is_public_mod(name):
                continue
            reports.append(make_issue(
                "field_removal",
                f"BREAKING: Public module-level attribute '{name}' removed."))

    # ---- helpers --------------------------------------------------------

    @staticmethod
    def _iter_assigned_names(target):
        """Yield the names an assignment target binds, incl. 'A, B = ...' forms."""
        if isinstance(target, ast.Name):
            yield target.id
        elif isinstance(target, ast.Starred):
            yield from BreakingChangeDetector._iter_assigned_names(target.value)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                yield from BreakingChangeDetector._iter_assigned_names(elt)

    def _get_module_vars(self, tree, exclude):
        """Return public module-level variable names (ast.Assign / ast.AnnAssign targets)."""
        names = set()
        if not tree:
            return names
        for node in tree.body:
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, ast.AnnAssign):
                targets = [node.target]
            else:
                continue
            for target in targets:
                for n in self._iter_assigned_names(target):
                    if not n.startswith("_") and n not in exclude:
                        names.add(n)
        return names

    def _get_all_exports(self, tree):
        """Return the set of names in __all__ if defined at module level, else None.

        Modules commonly build __all__ in several statements ("__all__ = [...]"
        followed by "__all__ += [...]"), so every module-level binding is merged.
        If any of them is not a literal list/tuple the set cannot be known
        statically, and None asks the caller to fall back to the "_" prefix rule
        rather than treat the names seen so far as the whole public API.
        """
        if not tree:
            return None
        exports = None
        for node in tree.body:
            if isinstance(node, ast.Assign):
                targets, value = node.targets, node.value
            elif isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add):
                targets, value = [node.target], node.value
            else:
                continue
            for target in targets:
                if not (isinstance(target, ast.Name) and target.id == "__all__"):
                    continue
                if not isinstance(value, (ast.List, ast.Tuple)):
                    return None  # dynamic __all__
                names = {elt.value for elt in value.elts
                         if isinstance(elt, ast.Constant) and isinstance(elt.value, str)}
                exports = names if exports is None else exports | names
        return exports

    def _get_toplevel(self, tree, node_type):
        """Get top-level named definitions from module body only (not nested)."""
        if not tree:
            return {}
        return {node.name: node for node in tree.body if isinstance(node, node_type)}

    def _get_toplevel_funcs(self, tree):
        """Get top-level function definitions (sync and async) from module body only."""
        if not tree:
            return {}
        return {node.name: node
                for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}

    def _get_class_methods(self, class_node):
        """Methods defined directly in a class body (excludes nested classes).

        A @property is an AttributeEntry in AexPy's API model, not a
        FunctionEntry, so it belongs to field_removal and is excluded here --
        get_class_attributes() picks it up. Collecting every def regardless of
        its decorators made the two halves of this file disagree about the same
        name: a property that vanished was counted once as a removed attribute
        and again as a removed method, and `@property def x` turning into
        `x = 3`, which leaves `obj.x` reading exactly the same, was reported as
        a removed method.

        Still short of the definition in one way: a class's members are counted
        through its MRO, but only this class's own body is visible here, and
        resolving a base class needs the whole tree rather than the one file
        pair being compared. Dropping an override that a base class still
        provides therefore reads as a removal.
        """
        return {node.name: node
                for node in class_node.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not _is_property(node)}

    def get_class_attributes(self, class_node):
        """Return {attr_name: annotation_str_or_None} for class body and __init__ self.attr assignments."""
        attrs = {}
        for node in class_node.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        attrs[target.id] = None
            elif isinstance(node, ast.AnnAssign):
                if isinstance(node.target, ast.Name):
                    attrs[node.target.id] = ast.unparse(node.annotation)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name != "__init__":
                # @property / @cached_property treated as a public attribute
                if node.name not in attrs and _is_property(node):
                    attrs[node.name] = None
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "__init__":
                for stmt in ast.walk(node):
                    if isinstance(stmt, ast.Assign):
                        for target in stmt.targets:
                            if (isinstance(target, ast.Attribute)
                                    and isinstance(target.value, ast.Name)
                                    and target.value.id == "self"
                                    and target.attr not in attrs):
                                attrs[target.attr] = None
                    elif isinstance(stmt, ast.AnnAssign):
                        if (isinstance(stmt.target, ast.Attribute)
                                and isinstance(stmt.target.value, ast.Name)
                                and stmt.target.value.id == "self"
                                and stmt.target.attr not in attrs):
                            attrs[stmt.target.attr] = ast.unparse(stmt.annotation)
        return attrs

    def _infer_package_root(self, filename):
        """Infer top-level package name from a file path like 'dwave/cloud/utils.py'."""
        skip = {"src", "lib", "source", "pkg", "python"}
        for part in filename.replace("\\", "/").split("/"):
            if part and part not in skip and not part.startswith(".") and "." not in part:
                return part
        return ""

    def _get_imported_names(self, tree):
        """Every name bound by a module-level import, internal or external."""
        names = set()
        if not tree or not hasattr(tree, "body"):
            return names
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    names.add(alias.asname or alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    names.add(alias.asname or alias.name)
        return names

    def _get_reexported_names(self, tree, pkg_root, exclude):
        """Collect public names re-exported via module-level internal imports."""
        names = set()
        if not tree or not hasattr(tree, "body"):
            return names
        def keep(exposed):
            return (exposed and not exposed.startswith("_")
                    and exposed != "*" and exposed not in exclude)

        def same_pkg(mod):
            # Compare on the module boundary: a plain prefix test makes
            # 'qbraid_core' look like part of 'qbraid', and 'qiskit_aer' part
            # of 'qiskit', though each is a separate distribution.
            return bool(pkg_root) and (mod == pkg_root
                                       or mod.startswith(pkg_root + "."))

        for node in tree.body:
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if not (bool(node.level) or same_pkg(mod)):
                    continue
                for alias in node.names:
                    if keep(alias.asname or alias.name):
                        names.add(alias.asname or alias.name)
            elif isinstance(node, ast.Import):
                # "import pkg.sub as alias" and "import pkg" bind a name in this
                # module too, so dropping the statement takes that name away.
                # "import pkg.sub" without an alias binds only "pkg".
                for alias in node.names:
                    if not same_pkg(alias.name):
                        continue  # external module: same rule as ImportFrom
                    exposed = alias.asname or alias.name.split(".")[0]
                    if keep(exposed):
                        names.add(exposed)
        return names

    def _analyze_params(self, node_before, node_after, reports, is_method=False,
                        owner=""):
        # Qualify the function with the class it belongs to. Without it a
        # message like "Parameter 'data' removed from '__init__'" does not say
        # which class it is about, and a file defining several classes reports
        # the same sentence more than once.
        func = f"{owner}.{node_after.name}" if owner else node_after.name
        params_before = self._get_params_metadata(node_before, is_method)
        params_after = self._get_params_metadata(node_after, is_method)

        params_before_map = {p["name"]: p for p in params_before}
        params_after_map = {p["name"]: p for p in params_after}

        # Ordered list of positionally-passed params (preserves position for reordering)
        pos_names_before = [p["name"] for p in params_before
                            if p["kind"] in _POSITIONAL_KINDS]
        pos_names_before_set = set(pos_names_before)
        pos_names_after = [p["name"] for p in params_after
                           if p["kind"] in _POSITIONAL_KINDS]

        # Removals (all kinds)
        for p_name, param in params_before_map.items():
            if p_name not in params_after_map:
                if param["kind"] == "var_positional":
                    reports.append(make_issue(
                        "var_positional_removal",
                        f"BREAKING: Variadic positional parameter '{p_name}' removed "
                        f"from '{func}'."))
                elif param["kind"] == "var_keyword":
                    reports.append(make_issue(
                        "var_keyword_removal",
                        f"BREAKING: Variadic keyword parameter '{p_name}' removed "
                        f"from '{func}'."))
                else:
                    bc_type = ("optional_param_removal" if param["has_default"]
                               else "required_param_removal")
                    reports.append(make_issue(
                        bc_type,
                        f"BREAKING: Parameter '{p_name}' removed from '{func}'."))

        # Positional additions + insertion-reordering.
        # Only genuinely new names count: a parameter that merely changed kind
        # (e.g. keyword-only -> positional-or-keyword) is absent from
        # pos_names_before yet is not an addition, and reporting it as one is a
        # false positive. Such transitions are handled as kind changes below.
        for i, p_name in enumerate(pos_names_after):
            if p_name not in params_before_map:
                new_param = params_after_map[p_name]
                bc_type = ("optional_param_addition" if new_param["has_default"]
                           else "required_param_addition")
                reports.append(make_issue(
                    bc_type,
                    f"BREAKING: {'Optional' if new_param['has_default'] else 'Required'} "
                    f"parameter '{p_name}' added to '{func}'."))
                if i < len(pos_names_after) - 1:
                    subsequent = pos_names_after[i + 1:]
                    if any(s in pos_names_before_set for s in subsequent):
                        reports.append(make_issue(
                            "param_reordering",
                            f"BREAKING: Parameter '{p_name}' inserted into middle of "
                            f"signature in '{func}'."))

        # Detect left-shifts of existing params caused by removal of preceding params.
        # E.g., label moves from absolute position 7 to 5 when duration/unit (before it)
        # are removed.  Only left-shifts are checked here; right-shifts (params displaced
        # by a newly-inserted param) are already covered by "inserted into middle" above.
        for p_name in pos_names_after:
            if p_name not in pos_names_before_set:
                continue  # new param, already handled
            old_abs = pos_names_before.index(p_name)
            new_abs = pos_names_after.index(p_name)
            if new_abs < old_abs:
                reports.append(make_issue(
                    "param_reordering",
                    f"BREAKING: Parameter '{p_name}' moved from position "
                    f"{old_abs + 1} to {new_abs + 1} in '{func}'."))

        # Keyword-only additions (genuinely new params only; skip params that
        # already existed as positional-or-keyword — those are kind changes,
        # not additions)
        kwonly_before_names = {p["name"] for p in params_before if p["kind"] == "keyword_only"}
        for p in params_after:
            if p["kind"] != "keyword_only":
                continue
            if p["name"] not in kwonly_before_names and p["name"] not in params_before_map:
                bc_type = ("optional_param_addition" if p["has_default"]
                           else "required_param_addition")
                reports.append(make_issue(
                    bc_type,
                    f"BREAKING: {'Optional' if p['has_default'] else 'Required'} "
                    f"parameter '{p['name']}' added to '{func}'."))

        # Parameter kind changes. A parameter that survives under the same name
        # is neither an addition nor a removal, so both loops above skip it, yet
        # narrowing how it may be passed (positional-or-keyword -> keyword-only,
        # say) breaks every caller using the old calling convention.
        for p_name, param in params_before_map.items():
            param_new = params_after_map.get(p_name)
            if param_new is None:
                continue
            if (param["kind"], param_new["kind"]) in _NARROWING_KINDS:
                # AexPy models this as the removal of the old parameter (its
                # matchParameters yields (old, None)), so it is reported under
                # Zhang's parameter-removal patterns rather than a new category.
                bc_type = ("optional_param_removal" if param["has_default"]
                           else "required_param_removal")
                reports.append(make_issue(
                    bc_type,
                    f"BREAKING: Parameter '{p_name}' changed from {param['kind']} to "
                    f"{param_new['kind']} and can no longer be passed the old way "
                    f"in '{func}'."))

        # Default value changes
        for p_name, param in params_before_map.items():
            if p_name not in params_after_map or param["kind"] == "var_positional":
                continue
            param_new = params_after_map[p_name]
            fn = func
            if not param["has_default"] and param_new["has_default"]:
                reports.append(make_issue(
                    "default_value_addition",
                    f"BREAKING: Default value added to parameter '{p_name}' in '{fn}'."))
            elif param["has_default"] and not param_new["has_default"]:
                reports.append(make_issue(
                    "default_value_removal",
                    f"BREAKING: Default value removed from parameter '{p_name}' "
                    f"in '{fn}' (now required)."))
            elif (param["has_default"] and param_new["has_default"]
                    and not self._same_default(param["default"],
                                               param_new["default"])):
                reports.append(make_issue(
                    "default_value_change",
                    f"BREAKING: Default value of parameter '{p_name}' in '{fn}' "
                    f"changed from {param['default']} to {param_new['default']}."))

    def _same_default(self, before, after):
        """Whether two default expressions denote the same thing.

        AexPy compares the default values of the *installed* objects, so a
        release that only respells a default leaves it unchanged. Comparing the
        source text does not: `import pennylane as qml` giving way to a direct
        import turned `context=qml.QueuingManager` into `context=QueuingManager`
        and read as a changed default, though pennylane/__init__.py does
        `from pennylane.queuing import QueuingManager` and both name one object.

        Dotted names are therefore resolved through the imports of the file
        they appear in before being compared. Anything else is compared as
        written -- two different literals stay two different literals.
        """
        if before == after:
            # Written the same. Resolving both sides anyway would be more
            # faithful -- an alias can be repointed under an unchanged default
            # -- but in this corpus that only ever fires on a package rename
            # (cirq.google -> cirq_google moved 14 defaults in one pair), where
            # the default still names the same function. It also produced
            # messages reading "changed from X to X". Which module a name lives
            # in is beyond a file-pair comparison; left to the threats section.
            return True
        a = _canonical_name(before, getattr(self, "_aliases_before", {}))
        b = _canonical_name(after, getattr(self, "_aliases_after", {}))
        if a is None or b is None:
            # Not a dotted name on one side or the other: literals, calls,
            # anything with structure. Compare as written.
            return False
        if a == b:
            return True
        # A name re-exported by its own package resolves two ways:
        # `pennylane.QueuingManager` via `import pennylane as qml`, and
        # `pennylane.queuing.QueuingManager` via the direct import. Same final
        # name and one module path inside the other means one object seen
        # through a re-export. `mod_a.MAX` and `mod_b.MAX` share a final name
        # but neither path contains the other, so they stay two values.
        pa, _, na = a.rpartition(".")
        pb, _, nb = b.rpartition(".")
        if na != nb or not pa or not pb:
            return False
        sa, sb = pa.split("."), pb.split(".")
        short, long_ = (sa, sb) if len(sa) <= len(sb) else (sb, sa)
        return long_[: len(short)] == short

    def _get_params_metadata(self, node, drop_receiver=False):
        args = node.args
        # args.defaults covers the tail of (posonlyargs + args) taken as one
        # sequence, so both lists have to be numbered together. Walking
        # args.args alone drops every positional-only parameter and binds the
        # remaining defaults to the wrong names (first_default_idx can even go
        # negative, which silently indexes defaults from the end).
        positional = ([(arg, "positional_only") for arg in args.posonlyargs]
                      + [(arg, "positional_or_keyword") for arg in args.args])
        first_default_idx = len(positional) - len(args.defaults)
        params = []

        for i, (arg, kind) in enumerate(positional):
            has_default = i >= first_default_idx
            default = (ast.unparse(args.defaults[i - first_default_idx])
                       if has_default else None)
            params.append({"name": arg.arg, "has_default": has_default,
                           "default": default, "kind": kind})

        # 'self'/'cls' is supplied by the call itself, so it is not part of the
        # signature callers write. Keeping it reports bogus removals when a
        # method becomes a staticmethod and shifts every reported position by one.
        if drop_receiver and params and params[0]["name"] in ("self", "cls"):
            params.pop(0)

        # Gap A: *args (var_positional)
        if args.vararg:
            params.append({"name": f"*{args.vararg.arg}", "has_default": False,
                           "default": None, "kind": "var_positional"})

        # Gap A: keyword-only args (after * or *args)

        for i, arg in enumerate(args.kwonlyargs):
            default_node = args.kw_defaults[i]
            has_default = default_node is not None
            default = ast.unparse(default_node) if has_default else None
            params.append({"name": arg.arg, "has_default": has_default,
                           "default": default, "kind": "keyword_only"})

        # **kwargs (var_keyword)
        if args.kwarg:
            params.append({"name": f"**{args.kwarg.arg}", "has_default": False,
                           "default": None, "kind": "var_keyword"})

        return params

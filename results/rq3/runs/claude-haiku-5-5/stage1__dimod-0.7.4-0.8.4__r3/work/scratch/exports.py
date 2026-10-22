"""Static top-level export table of a dimod tag, read with git show (no import)."""
import ast, subprocess, sys

REPO, TAG = sys.argv[1], sys.argv[2]


def src(path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def public_names(path, seen):
    """Names a module defines at module level (classes, functions, assignments)."""
    text = src(path)
    if text is None or path in seen:
        return set()
    seen.add(path)
    tree = ast.parse(text)
    names = set()
    all_list = None
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
                    if t.id == "__all__":
                        all_list = [e.value for e in node.value.elts]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            for a in node.names:
                if a.name != "*":
                    names.add(a.asname or a.name)
    return names if all_list is None else set(all_list) | (names & set(all_list))


def star_export(modpath, seen):
    """Names a 'from modpath import *' brings in (follows nested star imports)."""
    path = modpath.replace(".", "/") + ".py"
    if src(path) is None:
        path = modpath.replace(".", "/") + "/__init__.py"
    text = src(path)
    if text is None:
        return set()
    tree = ast.parse(text)
    all_list = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            all_list = {e.value for e in node.value.elts}
    if all_list is not None:
        return all_list
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and not t.id.startswith("_"):
                    names.add(t.id)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            if any(a.name == "*" for a in node.names):
                names |= star_export(node.module, set())
            else:
                names |= {a.asname or a.name for a in node.names if not (a.asname or a.name).startswith("_")}
    return names


tree = ast.parse(src("dimod/__init__.py"))
exports = set()
for node in tree.body:
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module and node.module.startswith("dimod"):
        for a in node.names:
            if a.name == "*":
                exports |= star_export(node.module, set())
            else:
                exports.add(a.asname or a.name)
for n in sorted(exports):
    print(n)

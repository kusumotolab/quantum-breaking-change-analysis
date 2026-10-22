# Static (AST-only) inventory of public names per module; never imports the package.
import ast, json, os, sys

root = sys.argv[1]
out = {}
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d != "__pycache__"]
    for f in fn:
        if not f.endswith(".py"):
            continue
        path = os.path.join(dp, f)
        rel = os.path.relpath(path, root)
        mod = rel[:-3].replace(os.sep, ".")
        if mod.endswith(".__init__"):
            mod = mod[: -len(".__init__")]
        try:
            tree = ast.parse(open(path, encoding="utf-8").read())
        except SyntaxError as e:
            out[mod] = {"syntax_error": str(e)}
            continue
        names, classes, all_ = {}, {}, None
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                names[node.name] = "def(%s)" % ",".join(
                    [a.arg for a in node.args.args] + (["*" + node.args.vararg.arg] if node.args.vararg else [])
                    + [a.arg + "=" for a in node.args.kwonlyargs] + (["**" + node.args.kwarg.arg] if node.args.kwarg else []))
            elif isinstance(node, ast.ClassDef):
                names[node.name] = "class"
                meths = {}
                for b in node.body:
                    if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        meths[b.name] = [a.arg for a in b.args.args]
                classes[node.name] = meths
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        names[t.id] = "assign"
                        if t.id == "__all__":
                            try:
                                all_ = ast.literal_eval(node.value)
                            except Exception:
                                all_ = "nonliteral"
            elif isinstance(node, ast.ImportFrom):
                for a in node.names:
                    names.setdefault(a.asname or a.name, "from %s%s" % ("." * node.level + (node.module or ""), ""))
                if any(a.name == "*" for a in node.names):
                    names["*"] = "star from %s" % ("." * node.level + (node.module or ""))
            elif isinstance(node, ast.Import):
                for a in node.names:
                    names.setdefault(a.asname or a.name.split(".")[0], "import")
            elif isinstance(node, ast.Try):
                for sub in node.body + [s for h in node.handlers for s in h.body] + node.orelse:
                    if isinstance(sub, ast.FunctionDef):
                        names[sub.name] = "def(conditional)"
        if "__getattr__" in names:
            names["__getattr__"] = "module __getattr__ present"
        out[mod] = {"names": names, "classes": classes, "__all__": all_}
json.dump(out, sys.stdout, indent=1, sort_keys=True)

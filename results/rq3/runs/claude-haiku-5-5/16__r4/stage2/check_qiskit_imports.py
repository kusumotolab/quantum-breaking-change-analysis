import ast, importlib, pathlib, sys
bad = []
for root in ("/w/src", "/w/tests"):
    for path in sorted(pathlib.Path(root).rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError as e:
            bad.append(f"{path}: syntax {e.lineno}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == "qiskit" and node.level == 0:
                try:
                    mod = importlib.import_module(node.module)
                except Exception as e:
                    bad.append(f"{path}:{node.lineno} module {node.module}: {type(e).__name__}")
                    continue
                for a in node.names:
                    if a.name != "*" and not hasattr(mod, a.name):
                        try:
                            importlib.import_module(f"{node.module}.{a.name}")
                        except Exception:
                            bad.append(f"{path}:{node.lineno} {node.module} has no {a.name}")
print(len(bad), "unresolved qiskit import(s)")
print("\n".join(bad))

"""Print method signatures of one class at two tags, from ast (no import)."""
import ast, subprocess, sys
REPO, TAG, PATH, CLS = sys.argv[1:5]
src = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{PATH}"], capture_output=True, text=True, check=True).stdout
for node in ast.parse(src).body:
    if isinstance(node, ast.ClassDef) and node.name == CLS:
        print("bases:", [ast.unparse(b) for b in node.bases])
        for sub in node.body:
            if isinstance(sub, ast.FunctionDef) and not sub.name.startswith("_") or (isinstance(sub, ast.FunctionDef) and sub.name == "__init__"):
                a = sub.args
                print(f"  {sub.name}({', '.join(x.arg + ('=' + ast.unparse(d) if d is not None else '') for x, d in zip(a.args, [None]*(len(a.args)-len(a.defaults)) + a.defaults))}"
                      f"{', *' + a.vararg.arg if a.vararg else ''}{', **' + a.kwarg.arg if a.kwarg else ''})")

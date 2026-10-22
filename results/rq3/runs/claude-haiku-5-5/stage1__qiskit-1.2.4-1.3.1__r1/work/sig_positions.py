import ast, subprocess, sys
repo, tag, path, func = sys.argv[1:5]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True, check=True).stdout
tree = ast.parse(src)
def find(nodes, name):
    for n in nodes:
        if isinstance(n, (ast.FunctionDef,)) and n.name == name:
            return n
        if isinstance(n, ast.ClassDef) and n.name == func.split(".")[0] and "." in func:
            for m in n.body:
                if isinstance(m, ast.FunctionDef) and m.name == func.split(".")[1]:
                    return m
    return None
f = find(tree.body, func) if "." not in func else find(tree.body, None)
a = f.args
pos = [x.arg for x in a.posonlyargs + a.args if x.arg not in ("self", "cls")]
print(tag, path, func, "positional:", pos.index("qubits_initially_zero") if "qubits_initially_zero" in pos else "not positional",
      "kwonly:", [x.arg for x in a.kwonlyargs if x.arg == "qubits_initially_zero"])

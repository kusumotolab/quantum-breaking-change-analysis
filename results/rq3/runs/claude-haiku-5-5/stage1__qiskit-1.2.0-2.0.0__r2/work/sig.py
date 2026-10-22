import ast, sys
# usage: sig.py FUNC_OR_CLASS_NAME  (reads python source on stdin; prints positional params with index, defaults, kw-only)
name = sys.argv[1]
tree = ast.parse(sys.stdin.read())
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name == name:
        a = node.args
        pos = [x.arg for x in a.args]
        off = len(pos) - len(a.defaults)
        print(" pos:", [(i, n) for i, n in enumerate(pos)])
        print(" kwonly:", [x.arg for x in a.kwonlyargs])
        print(" defaults:", {pos[off + i]: ast.unparse(d) for i, d in enumerate(a.defaults)})
        break
else:
    print(" not found:", name)

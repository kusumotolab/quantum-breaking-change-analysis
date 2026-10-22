import ast, sys
# usage: exports.py FILE... -> prints bound top-level names from `from X import Y [as Z]` and defs
for path in sys.argv[1:]:
    tree = ast.parse(open(path, encoding="utf-8").read())
    names = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                names.add(a.asname or a.name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                names.add((a.asname or a.name).split(".")[0])
    print(path, len(names))
    for n in sorted(names):
        print(n)

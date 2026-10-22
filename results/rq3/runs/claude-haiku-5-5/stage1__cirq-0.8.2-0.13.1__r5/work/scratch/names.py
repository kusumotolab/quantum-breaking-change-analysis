import ast, sys
def names(path):
    t = ast.parse(open(path).read())
    out = set()
    for n in t.body:
        if isinstance(n, ast.ImportFrom):
            for a in n.names:
                out.add(a.asname or a.name)
        elif isinstance(n, ast.Import):
            for a in n.names:
                out.add(a.asname or a.name)
    return out
old = names(sys.argv[1]); new = names(sys.argv[2])
print("old", len(old), "new", len(new))
print("REMOVED:", " ".join(sorted(old - new)))
print("ADDED count:", len(new - old))

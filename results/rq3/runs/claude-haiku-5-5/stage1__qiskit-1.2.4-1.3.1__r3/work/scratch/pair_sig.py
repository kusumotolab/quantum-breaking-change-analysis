# Compare public signatures of names defined in file A at OLD tag vs file B at NEW tag.
# Usage: pair_sig.py REPO OLD_TAG OLD_PATH NEW_TAG NEW_PATH [NAME ...]
import ast, subprocess, sys
repo, ot, op, nt, np_ = sys.argv[1:6]
names = set(sys.argv[6:])
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0])
def show(tag, path):
    return subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout
def sig(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    d = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    out = [(x.arg, None if y is None else ast.unparse(y)) for x, y in zip(pos, d)]
    out += [("*" + a.vararg.arg, None)] if a.vararg else []
    out += [(x.arg, None if y is None else ast.unparse(y)) for x, y in zip(a.kwonlyargs, a.kw_defaults)]
    out += [("**" + a.kwarg.arg, None)] if a.kwarg else []
    return out
def table(src):
    t = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.ClassDef):
            t[node.name] = ("class", [ast.unparse(b) for b in node.bases],
                            {s.name: sig(s) for s in node.body if isinstance(s, ast.FunctionDef) and (not s.name.startswith("_") or s.name == "__init__")})
        elif isinstance(node, ast.FunctionDef):
            t[node.name] = ("func", sig(node))
    return t
o, n = table(show(ot, op)), table(show(nt, np_))
for name in sorted(names or set(o)):
    if name not in o:
        print(f"{name}: not in OLD file"); continue
    if name not in n:
        print(f"{name}: NOT in NEW file"); continue
    same = o[name] == n[name]
    print(f"{name}: {'SAME' if same else 'DIFFERENT'}")
    if not same and o[name][0] == "func":
        print("   old", o[name][1]); print("   new", n[name][1])
    if not same and o[name][0] == "class":
        print("   bases", o[name][1], "->", n[name][1])
        for m in sorted(set(o[name][2]) | set(n[name][2])):
            if o[name][2].get(m) != n[name][2].get(m):
                print("   member", m, o[name][2].get(m), "->", n[name][2].get(m))

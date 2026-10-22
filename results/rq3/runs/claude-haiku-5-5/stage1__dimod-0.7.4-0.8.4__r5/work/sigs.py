# Prints one line per public function/method: "module.qualname(signature)" with defaults, from source via ast.
import ast, os, sys
root = sys.argv[1]
def sig(fn):
    a = fn.args
    out = []
    pos = a.posonlyargs + a.args
    defs = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for arg, d in zip(pos, defs):
        s = arg.arg
        if d is not None:
            s += '=' + ast.unparse(d)
        out.append(s)
    if a.vararg: out.append('*' + a.vararg.arg)
    elif a.kwonlyargs: out.append('*')
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        out.append(arg.arg + ('=' + ast.unparse(d) if d is not None else ''))
    if a.kwarg: out.append('**' + a.kwarg.arg)
    return '(' + ', '.join(out) + ')'
for dp, dn, fn in sorted(os.walk(os.path.join(root, 'dimod'))):
    for f in sorted(fn):
        if not f.endswith('.py'): continue
        path = os.path.join(dp, f)
        rel = os.path.relpath(path, root)[:-3].replace(os.sep, '.')
        if rel.endswith('.__init__'): rel = rel[:-9]
        try: tree = ast.parse(open(path, encoding='utf-8').read())
        except Exception as e: print(f'{rel}: PARSE ERROR'); continue
        def walk(body, prefix):
            for node in body:
                if isinstance(node, ast.FunctionDef) and not node.name.startswith('_') or (isinstance(node, ast.FunctionDef) and node.name == '__init__'):
                    print(f'{rel}:{prefix}{node.name}{sig(node)}')
                elif isinstance(node, ast.ClassDef) and not node.name.startswith('_'):
                    print(f'{rel}:{prefix}{node.name}[class]')
                    walk(node.body, prefix + node.name + '.')
        walk(tree.body, '')

# Lists public top-level names and public class members per module, from source only (ast).
import ast, os, sys
root = sys.argv[1]
for dp, dn, fn in sorted(os.walk(os.path.join(root, 'dimod'))):
    for f in sorted(fn):
        if not f.endswith('.py'):
            continue
        path = os.path.join(dp, f)
        rel = os.path.relpath(path, root)[:-3].replace(os.sep, '.')
        if rel.endswith('.__init__'):
            rel = rel[:-9]
        try:
            tree = ast.parse(open(path, encoding='utf-8').read())
        except Exception as e:
            print(f'{rel}: PARSE ERROR {e}')
            continue
        names = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                names.append(node.name)
                if isinstance(node, ast.ClassDef):
                    for m in node.body:
                        if isinstance(m, (ast.FunctionDef,)):
                            names.append(f'{node.name}.{m.name}')
                        elif isinstance(m, ast.Assign):
                            for t in m.targets:
                                if isinstance(t, ast.Name):
                                    names.append(f'{node.name}.{t.id}')
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        names.append(t.id)
        print(f'{rel}: ' + ', '.join(n for n in names if not n.startswith('__') or n in ('__init__',)))

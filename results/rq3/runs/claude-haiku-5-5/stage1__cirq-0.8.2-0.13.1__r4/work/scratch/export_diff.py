import ast, sys

def exported(path):
    tree = ast.parse(open(path, encoding='utf-8').read())
    names = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name != '*':
                    names.add(a.asname or a.name)
    return names

old = exported(sys.argv[1])
new = exported(sys.argv[2])
print('old', len(old), 'new', len(new))
print('REMOVED:', ' '.join(sorted(old - new)))
print('ADDED:', ' '.join(sorted(new - old)))

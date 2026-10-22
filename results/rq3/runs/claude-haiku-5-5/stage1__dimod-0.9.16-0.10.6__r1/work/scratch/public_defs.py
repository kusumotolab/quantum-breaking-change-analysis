"""Diff public top-level defs and class members between two git tags of dimod."""
import ast
import subprocess
import sys

repo, old, new = sys.argv[1:4]


def git(*args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True, check=True).stdout


def py_files(tag):
    return [p for p in git('ls-tree', '-r', '--name-only', tag, 'dimod').split() if p.endswith('.py')]


def defs(tag):
    """Map 'module.Name' and 'module.Class#member' to the file that defines it."""
    found = {}
    for path in py_files(tag):
        try:
            tree = ast.parse(git('show', f'{tag}:{path}'))
        except SyntaxError:
            continue
        mod = path[:-3].replace('/', '.')
        if mod.endswith('.__init__'):
            mod = mod[: -len('.__init__')]
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith('_'):
                found[f'{mod}.{node.name}'] = path
                if isinstance(node, ast.ClassDef):
                    for member in node.body:
                        if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and not member.name.startswith('_'):
                            found[f'{mod}.{node.name}#{member.name}'] = path
    return found


old_defs, new_defs = defs(old), defs(new)
new_leaves = {k.split('#')[0].rsplit('.', 1)[-1] for k in new_defs if '#' not in k}
new_members = {k.split('#')[0].rsplit('.', 1)[-1] + '#' + k.split('#')[1] for k in new_defs if '#' in k}

print('## old public names with no same-named definition anywhere in new')
for key in sorted(old_defs):
    if '#' not in key and key.rsplit('.', 1)[-1] not in new_leaves:
        print(' ', key, old_defs[key])

print('## old public class members whose class name survives but the member is gone (by class leaf name)')
for key in sorted(old_defs):
    if '#' in key:
        cls_leaf = key.split('#')[0].rsplit('.', 1)[-1]
        if cls_leaf + '#' + key.split('#')[1] not in new_members and cls_leaf in new_leaves:
            print(' ', key, old_defs[key])

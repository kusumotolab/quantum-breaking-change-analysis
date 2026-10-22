"""Approximate top-level `dimod` namespace (old vs new) from star imports and explicit imports.

Usage: python -I star_exports.py OLD_ROOT NEW_ROOT
A star import exports the module's __all__ when it defines one, otherwise every public
name bound at its top level (imports included). Only names in the dimod top-level
__init__ are considered; the result is an approximation from static analysis.
"""
import ast
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api_ast import snapshot  # noqa: E402


def top_names(root):
    snap = snapshot(root)
    init = ast.parse(open(os.path.join(root, '__init__.py'), encoding='utf-8').read())
    names = {}
    for node in init.body:
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith('dimod'):
            mod = node.module
            for al in node.names:
                if al.name == '*':
                    ns = snap.get(mod[len("dimod."):] if mod != "dimod" else "", {})
                    all_ = ns.get('__all__')
                    if all_ is not None:
                        import re
                        exported = re.findall(r"'([^']+)'", all_['value'])
                        exported = [e for e in exported if e in ns]
                    else:
                        exported = [k for k in ns if not k.startswith('_')]
                    for e in exported:
                        names[e] = mod
                else:
                    names[al.asname or al.name] = mod
        elif isinstance(node, ast.ImportFrom):
            for al in node.names:
                names[al.asname or al.name] = node.module
    return names


old, new = top_names(sys.argv[1]), top_names(sys.argv[2])
print('REMOVED from dimod top-level:')
for k in sorted(set(old) - set(new)):
    print(f'  {k}  (was from {old[k]})')
print('ADDED to dimod top-level:', ', '.join(sorted(set(new) - set(old))))

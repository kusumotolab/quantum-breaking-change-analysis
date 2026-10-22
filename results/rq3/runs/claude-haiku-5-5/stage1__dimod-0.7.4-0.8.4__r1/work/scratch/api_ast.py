"""Static, AST-only public API snapshot of a package tree, and a diff of two snapshots.

Usage: python -I api_ast.py SNAPSHOT_ROOT_OLD SNAPSHOT_ROOT_NEW
Prints module-level names removed/added, function/method signature changes,
class base changes and property/attribute removals. No code is imported or run.
"""
import ast
import os
import sys


def sig(fn):
    a = fn.args
    out = []
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for i, (arg, d) in enumerate(zip(pos, defaults)):
        out.append((arg.arg, 'def' if d is not None else 'req'))
    if a.vararg:
        out.append(('*' + a.vararg.arg, 'var'))
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        out.append((arg.arg, 'kwdef' if d is not None else 'kwreq'))
    if a.kwarg:
        out.append(('**' + a.kwarg.arg, 'kwvar'))
    return out


def dec_names(node):
    names = []
    for d in node.decorator_list:
        if isinstance(d, ast.Name):
            names.append(d.id)
        elif isinstance(d, ast.Attribute):
            names.append(d.attr)
        elif isinstance(d, ast.Call):
            f = d.func
            names.append(f.id if isinstance(f, ast.Name) else getattr(f, 'attr', '?'))
    return names


def snapshot(root):
    mods = {}
    for dp, _, fns in os.walk(root):
        for fn in fns:
            if not fn.endswith('.py'):
                continue
            path = os.path.join(dp, fn)
            rel = os.path.relpath(path, root)
            mod = rel[:-3].replace(os.sep, '.')
            if mod.endswith('.__init__'):
                mod = mod[: -len('.__init__')]
            try:
                tree = ast.parse(open(path, encoding='utf-8').read(), path)
            except SyntaxError as e:
                mods[mod] = {'__syntax_error__': str(e)}
                continue
            names = {}
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    names[node.name] = {'kind': 'func', 'sig': sig(node), 'dec': dec_names(node)}
                elif isinstance(node, ast.ClassDef):
                    members = {}
                    for b in node.body:
                        if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            members[b.name] = {'kind': 'method', 'sig': sig(b), 'dec': dec_names(b)}
                        elif isinstance(b, ast.Assign):
                            for t in b.targets:
                                if isinstance(t, ast.Name):
                                    members[t.id] = {'kind': 'attr'}
                    names[node.name] = {
                        'kind': 'class',
                        'bases': [ast.unparse(b) for b in node.bases],
                        'members': members,
                    }
                elif isinstance(node, ast.Assign):
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            names[t.id] = {'kind': 'assign', 'value': ast.unparse(node.value)[:120]}
                elif isinstance(node, ast.ImportFrom):
                    for al in node.names:
                        names[al.asname or al.name] = {'kind': 'import', 'from': (node.module or '') + ('.' * node.level) + ':' + al.name}
                elif isinstance(node, ast.Import):
                    for al in node.names:
                        names[al.asname or al.name.split('.')[0]] = {'kind': 'import', 'from': al.name}
                elif isinstance(node, (ast.If, ast.Try)):
                    # conditional definitions (e.g. try/except imports): record names only
                    for sub in ast.walk(node):
                        if isinstance(sub, (ast.FunctionDef, ast.ClassDef)) and sub in node.body:
                            names.setdefault(sub.name, {'kind': 'conditional'})
            mods[mod] = names
    return mods


def main(old_root, new_root):
    old, new = snapshot(old_root), snapshot(new_root)
    for m in sorted(set(old) | set(new)):
        if m not in new:
            print(f'MODULE REMOVED {m}')
            continue
        if m not in old:
            print(f'MODULE ADDED   {m}')
            continue
        o, n = old[m], new[m]
        if '__syntax_error__' in o or '__syntax_error__' in n:
            print(f'SYNTAX {m}: old={o.get("__syntax_error__")} new={n.get("__syntax_error__")}')
            continue
        for name in sorted(set(o) - set(n)):
            print(f'NAME REMOVED   {m}:{name} ({o[name]["kind"]})')
        for name in sorted(set(n) - set(o)):
            print(f'NAME ADDED     {m}:{name} ({n[name]["kind"]})')
        for name in sorted(set(o) & set(n)):
            a, b = o[name], n[name]
            if a['kind'] != b['kind']:
                print(f'KIND CHANGED   {m}:{name} {a["kind"]} -> {b["kind"]}')
            if a['kind'] in ('func',) and b['kind'] == 'func' and a['sig'] != b['sig']:
                print(f'SIG CHANGED    {m}:{name}\n     old {a["sig"]}\n     new {b["sig"]}')
            if a['kind'] == 'class' and b['kind'] == 'class':
                if a['bases'] != b['bases']:
                    print(f'BASES CHANGED  {m}:{name} {a["bases"]} -> {b["bases"]}')
                for mem in sorted(set(a['members']) - set(b['members'])):
                    print(f'MEMBER REMOVED {m}:{name}.{mem} ({a["members"][mem]["kind"]})')
                for mem in sorted(set(b['members']) - set(a['members'])):
                    print(f'MEMBER ADDED   {m}:{name}.{mem} ({b["members"][mem]["kind"]})')
                for mem in sorted(set(a['members']) & set(b['members'])):
                    am, bm = a['members'][mem], b['members'][mem]
                    if am['kind'] == 'method' and bm['kind'] == 'method' and am['sig'] != bm['sig']:
                        print(f'SIG CHANGED    {m}:{name}.{mem}\n     old {am["sig"]}\n     new {bm["sig"]}')
                    if am.get('dec') != bm.get('dec'):
                        print(f'DECORATOR CHG  {m}:{name}.{mem} {am.get("dec")} -> {bm.get("dec")}')
            if a['kind'] == 'assign' and b['kind'] == 'assign' and a['value'] != b['value']:
                print(f'ASSIGN CHANGED {m}:{name}\n     old {a["value"]}\n     new {b["value"]}')
            if a['kind'] == 'import' and b['kind'] == 'import' and a['from'] != b['from']:
                print(f'IMPORT CHANGED {m}:{name} {a["from"]} -> {b["from"]}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

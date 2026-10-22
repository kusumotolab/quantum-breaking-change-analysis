"""Public method names the old BinaryQuadraticModel exposed (own + AdjDictBQM + ShapeableBQM) that the new tree never defines."""
import ast
import re
import subprocess
import sys
import warnings

warnings.simplefilter('ignore')
repo = sys.argv[1]


def git(*args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True, check=True).stdout


def class_public_defs(tag, path, cls):
    tree = ast.parse(git('show', f'{tag}:{path}'))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == cls:
            return {m.name for m in node.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.name.startswith('_')}
    raise SystemExit(f'{cls} not in {path}@{tag}')


old = set()
old |= class_public_defs('0.9.16', 'dimod/binary_quadratic_model.py', 'BinaryQuadraticModel')
old |= class_public_defs('0.9.16', 'dimod/bqm/adjdictbqm.py', 'AdjDictBQM')
shape = git('show', '0.9.16:dimod/bqm/shapeablebqm.pyx.src')
old |= set(re.findall(r'^\s*(?:cpdef|def)\s+(\w+)\s*\(', shape, re.M)) - {'__init__'}

# every def/cpdef/property name anywhere in the new package, any language
new_text = git('grep', '-h', '-E', r'(def|cpdef)\s+\w+', '0.10.6', '--', 'dimod')
new_names = set(re.findall(r'(?:def|cpdef)\s+(\w+)', new_text))
new_names |= set(re.findall(r'\b(\w+)\s*=\s*property', new_text))
missing = sorted(n for n in old if not n.startswith('_') and n not in new_names)
print('old BQM-reachable public names with no definition anywhere in 0.10.6:', missing)

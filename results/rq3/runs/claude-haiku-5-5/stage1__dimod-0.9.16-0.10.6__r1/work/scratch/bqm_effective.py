"""Compare public methods reachable on the old vs new BinaryQuadraticModel class (own body plus same-file/known bases)."""
import ast
import re
import subprocess
import sys
import warnings

warnings.simplefilter('ignore')
repo = sys.argv[1]


def git(*args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True, check=True).stdout


def methods(tag, path, cls):
    tree = ast.parse(git('show', f'{tag}:{path}'))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == cls:
            bases = [b.id for b in node.bases if isinstance(b, ast.Name)]
            own = {m.name for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
            return own, bases
    return set(), []


old_own, old_bases = methods('0.9.16', 'dimod/binary_quadratic_model.py', 'BinaryQuadraticModel')
adj_own, _ = methods('0.9.16', 'dimod/bqm/adjdictbqm.py', 'AdjDictBQM')
shape = git('show', '0.9.16:dimod/bqm/shapeablebqm.pyx.src')
shape_names = set(re.findall(r'^\s*(?:cpdef|def)\s+(\w+)\s*\(', shape, re.M))
old_all = old_own | adj_own | shape_names
new_own, new_bases = methods('0.10.6', 'dimod/binary/binary_quadratic_model.py', 'BinaryQuadraticModel')
mix_own, _ = methods('0.10.6', 'dimod/views/quadratic.py', 'QuadraticViewsMixin')
new_all = new_own | mix_own
print('old bases:', old_bases, '| new bases:', new_bases)
print('public old-only (not reachable on new BQM class):',
      sorted(n for n in old_all - new_all if not n.startswith('_')))

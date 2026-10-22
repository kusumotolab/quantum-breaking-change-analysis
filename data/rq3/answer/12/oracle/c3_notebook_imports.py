"""C3 (S5): the guide notebook docs/guides/03_tracking_qubo.ipynb imports QAOA, SamplingVQE and
COBYLA from qiskit_algorithms, and nothing from qiskit.algorithms.

Static: the notebook cannot run in the new environment (its lock has neither qiskit-algorithms
nor qiskit-optimization), so its code cells are parsed (magics and shell lines dropped) and their
imports read. Submodules count as the package (qiskit_algorithms.minimum_eigensolvers is
qiskit_algorithms).
"""
import ast
import json

nb = json.load(open("/w/docs/guides/03_tracking_qubo.ipynb", encoding="utf-8"))
froms = []
for cell in nb["cells"]:
    if cell.get("cell_type") != "code":
        continue
    src = "".join(cell.get("source", ""))
    src = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith(("%", "!")))
    try:
        tree = ast.parse(src)
    except SyntaxError:
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            froms += [(node.module, a.name) for a in node.names]
        elif isinstance(node, ast.Import):
            froms += [(a.name, "") for a in node.names]


def top(module, root):
    return module == root or module.startswith(root + ".")


observe("names imported from qiskit_algorithms",
        lambda: sorted({n for m, n in froms if top(m, "qiskit_algorithms") and n}))
observe("imports from qiskit.algorithms", lambda: sorted({m for m, _ in froms if top(m, "qiskit.algorithms")}))

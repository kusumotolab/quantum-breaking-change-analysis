"""Exact-string edits on raw notebook JSON, keeping the file format intact.

Each replacement states how many times its old text must occur, so a drifted
notebook fails loudly instead of being edited in the wrong place.
"""
import json
import sys

# Lines inside a notebook's "source" list end with a literal backslash-n, then a
# closing quote and comma; NL below is the real newline between two list items.
NL = "\n"
DRAW_OLD = '    "circ.draw(\'mpl\')"'
DRAW_NEW = '    "circ.draw(\'mpl\', idle_wires=True)"'

EDITS = {
    "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb": [
        (DRAW_OLD, DRAW_NEW, 1),
        (
            '    "    initial_layout=qubits_layout,\\n",' + NL + '    "    seed_transpiler=10\\n",',
            '    "    initial_layout=qubits_layout,\\n",' + NL + '    "    optimization_level=1,\\n",' + NL + '    "    seed_transpiler=10\\n",',
            1,
        ),
    ],
    "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb": [
        (DRAW_OLD, DRAW_NEW, 2),
        (
            '    "    initial_layout=linear_qubit_layout,\\n",' + NL + '    "    seed_transpiler=10,\\n",',
            '    "    initial_layout=linear_qubit_layout,\\n",' + NL + '    "    optimization_level=1,\\n",' + NL + '    "    seed_transpiler=10,\\n",',
            2,
        ),
        (
            '    "    initial_layout=non_linear_qubit_layout,\\n",' + NL + '    "    seed_transpiler=10,\\n",',
            '    "    initial_layout=non_linear_qubit_layout,\\n",' + NL + '    "    optimization_level=1,\\n",' + NL + '    "    seed_transpiler=10,\\n",',
            1,
        ),
        (
            '    "    initial_layout=non_linear_qubit_layout,\\n",' + NL + '    "    seed_transpiler=42,\\n",',
            '    "    initial_layout=non_linear_qubit_layout,\\n",' + NL + '    "    optimization_level=1,\\n",' + NL + '    "    seed_transpiler=42,\\n",',
            1,
        ),
    ],
}

root = sys.argv[1]
for rel, replacements in EDITS.items():
    path = f"{root}/{rel}"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    for old, new, expected in replacements:
        found = text.count(old)
        if found != expected:
            sys.exit(f"{rel}: expected {expected} occurrence(s), found {found}: {old!r}")
        text = text.replace(old, new)
    json.loads(text)  # the edited notebook must still be valid JSON
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"{rel}: {len(replacements)} edit(s) applied, JSON valid")

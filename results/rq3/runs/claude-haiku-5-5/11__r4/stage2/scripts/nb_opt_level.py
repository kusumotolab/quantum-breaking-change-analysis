# Insert optimization_level=1 into the transpile() calls of the notebooks (BC 28).
# Text-level edit: the rest of each notebook file is left byte-identical.
import json
import sys

WS = sys.argv[1]
EDITS = {
    "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb": [
        # (old, new, expected occurrences)
        ('    "    seed_transpiler=10,\\n",\n    "    scheduling_method=\'asap\'\\n",',
         '    "    optimization_level=1,\\n",\n    "    seed_transpiler=10,\\n",\n    "    scheduling_method=\'asap\'\\n",', 3),
        ('    "    seed_transpiler=42,\\n",',
         '    "    optimization_level=1,\\n",\n    "    seed_transpiler=42,\\n",', 1),
    ],
    "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb": [
        ('    "    seed_transpiler=10\\n",',
         '    "    optimization_level=1,\\n",\n    "    seed_transpiler=10\\n",', 1),
    ],
}

for rel, pairs in EDITS.items():
    path = f"{WS}/{rel}"
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    for old, new, expected in pairs:
        found = text.count(old)
        assert found == expected, (rel, found, expected, old)
        text = text.replace(old, new)
    json.loads(text)  # the result must still be valid notebook JSON
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    print("edited", rel)

"""Insert optimization_level=1 into the transpile() call of the given notebook cells (BC 41).

Only the cell source lists are touched; the rest of the JSON is written back byte-identically.
"""
import json
import sys

TARGETS = {
    "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb": [16],
    "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb": [10, 20, 29, 34],
}

root = sys.argv[1]
for rel, cells in TARGETS.items():
    path = f"{root}/{rel}"
    with open(path, "rb") as fh:
        raw = fh.read()
    nb = json.loads(raw)
    assert (json.dumps(nb, indent=1, ensure_ascii=False) + "\n").encode() == raw, rel
    for idx in cells:
        src = nb["cells"][idx]["source"]
        call = [i for i, line in enumerate(src) if "transpile(" in line]
        assert len(call) == 1, (rel, idx, call)
        seed = [i for i, line in enumerate(src)
                if i > call[0] and line.lstrip().startswith("seed_transpiler")]
        assert len(seed) == 1, (rel, idx, seed)
        line = src[seed[0]]
        indent = line[: len(line) - len(line.lstrip())]
        src.insert(seed[0], f"{indent}optimization_level=1,\n")
        print(rel, "cell", idx, "inserted before:", line.strip())
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")

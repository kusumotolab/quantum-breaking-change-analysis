"""Exact-string edits to notebook source lines (raw text, no JSON re-serialization).

Each edit must match exactly the expected number of times; the file is
validated as JSON afterwards.
"""
import json
import sys

WS = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/14__r2/workspace/examples/pennylane/"

EDITS = [
    (
        WS + "3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb",
        [('"groups, coeffs = qml.grouping.group_observables(h.ops, h.coeffs)\\n",',
          '"groups, coeffs = qml.pauli.group_observables(h.ops, h.coeffs)\\n",', 1)],
    ),
    (
        WS + "0_Getting_started/0_Getting_started.ipynb",
        [('"print(qml.draw(circuit)(params))"',
          '"print(qml.draw(circuit, show_matrices=False)(params))"', 1)],
    ),
    (
        WS + "4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane/"
        "4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane.ipynb",
        [('"ghz_1_drawer = qml.draw(ghz_1)\\n",', '"ghz_1_drawer = qml.draw(ghz_1, show_matrices=False)\\n",', 1),
         ('"ghz_2_drawer = qml.draw(ghz_2)\\n",', '"ghz_2_drawer = qml.draw(ghz_2, show_matrices=False)\\n",', 1),
         ('"ghz_drawer = qml.draw(ghz)\\n",', '"ghz_drawer = qml.draw(ghz, show_matrices=False)\\n",', 1)],
    ),
]


def main():
    ok = True
    for path, pairs in EDITS:
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        for old, new, want in pairs:
            got = text.count(old)
            if got != want:
                print(f"MISMATCH {path}: {old!r} found {got}, expected {want}", file=sys.stderr)
                ok = False
                continue
            text = text.replace(old, new)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        json.loads(text)  # the notebook must still be valid JSON
        print(f"ok {path.split('/')[-1]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

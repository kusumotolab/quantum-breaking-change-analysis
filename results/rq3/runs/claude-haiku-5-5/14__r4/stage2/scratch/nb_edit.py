import json, sys

EDITS = {
    "examples/pennylane/0_Getting_started/0_Getting_started.ipynb": [
        ('"print(qml.draw(circuit)(params))"',
         '"print(qml.draw(circuit, show_matrices=False)(params))"'),
    ],
    "examples/pennylane/4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane/4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane.ipynb": [
        ('"ghz_1_drawer = qml.draw(ghz_1)\\n",', '"ghz_1_drawer = qml.draw(ghz_1, show_matrices=False)\\n",'),
        ('"ghz_2_drawer = qml.draw(ghz_2)\\n",', '"ghz_2_drawer = qml.draw(ghz_2, show_matrices=False)\\n",'),
        ('"ghz_drawer = qml.draw(ghz)\\n",', '"ghz_drawer = qml.draw(ghz, show_matrices=False)\\n",'),
    ],
    "examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb": [
        ('"groups, coeffs = qml.grouping.group_observables(h.ops, h.coeffs)\\n",',
         '"groups, coeffs = qml.pauli.group_observables(h.ops, h.coeffs)\\n",'),
    ],
}

root = sys.argv[1]
for rel, pairs in EDITS.items():
    path = f"{root}/{rel}"
    with open(path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    for old, new in pairs:
        n = text.count(old)
        assert n == 1, (rel, old, n)
        text = text.replace(old, new)
    json.loads(text)  # notebook must remain valid JSON
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    print("edited", rel, len(pairs))

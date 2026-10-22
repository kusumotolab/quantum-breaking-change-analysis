import qiskit
print("qiskit", qiskit.__version__)
terms = [("IIZZ", 1.0), ("IXIX", 0.5), ("ZIII", -0.25)]
for lay in ([1, 3, 5, 6], [0, 1, 2, 3], [2, 0, 4, 1]):
    try:
        from qiskit.opflow import PauliSumOp
        p = PauliSumOp.from_list(terms).permute(lay)
        print(f"permute({lay}): {p.num_qubits} qubits {sorted((s, c.real) for s, c in p.primitive.to_list())}")
    except ImportError:
        from qiskit.quantum_info import SparsePauliOp
        op = SparsePauliOp.from_list(terms)
        for n in (7, max(lay) + 1):
            p = op.apply_layout(lay, n)
            print(f"apply_layout({lay}, {n}): {p.num_qubits} qubits {sorted((s, c.real) for s, c in p.to_list())}")

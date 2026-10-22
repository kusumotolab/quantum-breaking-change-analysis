import qiskit
print("qiskit", qiskit.__version__)
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector, SparsePauliOp
qc = QuantumCircuit(2); qc.h(0); qc.cx(0, 1); qc.ry(0.3, 1)
spo = SparsePauliOp(["ZI", "XX", "YZ"], [1.0, 0.5, 0.25]); op = Operator(spo)
print("exact (Statevector):", Statevector(qc).expectation_value(op).real)
try:
    from qiskit.primitives import Estimator
except ImportError as e:
    from qiskit.primitives import StatevectorEstimator
    for name, obs in (("SparsePauliOp.from_operator(Operator)", SparsePauliOp.from_operator(op)), ("Operator", op)):
        try:
            print(f"StatevectorEstimator with {name}:", StatevectorEstimator().run([(qc, obs)]).result()[0].data.evs)
        except Exception as e:
            print(f"StatevectorEstimator with {name}: {type(e).__name__}: {e}")
else:
    try:
        Estimator().run(qc, op, run_options={'nshots': 1000}).result()
    except Exception as e:
        print("V1 Estimator with an Operator (as in trailhead_III_B1.py):", type(e).__name__, e)
    vals = [Estimator().run(qc, spo, run_options={'nshots': 1000}).result() for _ in range(3)]
    print("V1 Estimator with a SparsePauliOp and run_options={'nshots': 1000}, 3 calls:", [v.values[0] for v in vals], vals[-1].metadata)
    r = Estimator().run(qc, spo, shots=1000).result()
    print("V1 Estimator with shots=1000:", r.values[0], r.metadata)

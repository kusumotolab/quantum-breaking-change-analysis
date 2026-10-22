import contextlib, io, os, runpy, sys
import qiskit
print("qiskit", qiskit.__version__)
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector, SparsePauliOp
qc = QuantumCircuit(2); qc.h(0); qc.cx(0, 1); qc.ry(0.3, 1)
op = Operator(SparsePauliOp(["ZI", "XX", "YZ"], [1.0, 0.5, 0.25]))
print("exact (Statevector):", Statevector(qc).expectation_value(op).real)
try:
    from qiskit.primitives import Estimator
    vals = []
    for _ in range(3):
        r = Estimator().run(qc, op, run_options={'nshots': 1000}).result()
        vals.append(r.values[0])
    print("V1 Estimator with run_options={'nshots': 1000}, 3 calls:", vals, "metadata:", r.metadata)
    r = Estimator().run(qc, op, shots=1000).result()
    print("V1 Estimator with shots=1000:", r.values[0], r.metadata)
except ImportError as e:
    print("V1 Estimator:", e)
    from qiskit.primitives import StatevectorEstimator
    print("StatevectorEstimator:", StatevectorEstimator().run([(qc, SparsePauliOp.from_operator(op))]).result()[0].data.evs)
if os.path.exists("/w/run/state_prep.py") and qiskit.__version__.startswith("2"):
    os.chdir("/w/run"); sys.path.insert(0, "/w/run"); sys.argv = ["state_prep.py"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        g = runpy.run_path("/w/run/state_prep.py", run_name="__main__")
    c = g["state_prep_circuit"]
    print("state_prep circuit: has _layout:", hasattr(c, "_layout"), "| _layout is None:", c._layout is None,
          "| idle wires 'auto' ->", hasattr(c, "_layout") and c._layout is None)

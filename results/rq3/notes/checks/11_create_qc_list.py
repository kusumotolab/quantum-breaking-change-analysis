import contextlib, hashlib, io
from qiskit import QuantumCircuit
from qiskit.providers.fake_provider import GenericBackendV2
from quantum_gates._utility.simulations_utility import create_qc_list

def gen(n):
    qc = QuantumCircuit(n, n); qc.h(0)
    for i in range(n - 1):
        qc.cx(i, i + 1)
    qc.ccx(0, 1, n - 1) if n >= 3 else None
    qc.measure(range(n), range(n))
    return qc

be = GenericBackendV2(6, seed=11)
try:
    with contextlib.redirect_stdout(io.StringIO()):
        out = create_qc_list(gen, [2, 3, 4], [0, 1, 2, 3, 4, 5], be)
    for n, qc in zip([2, 3, 4], out):
        ops = dict(sorted(qc.count_ops().items()))
        print(f"create_qc_list n={n}: ops {ops} depth {qc.depth()} hash {hashlib.sha1(str(qc).encode()).hexdigest()[:10]}")
except Exception as e:
    print(f"create_qc_list: {type(e).__name__}: {str(e)[:220]}")

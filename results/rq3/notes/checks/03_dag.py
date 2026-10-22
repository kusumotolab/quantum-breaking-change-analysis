import hashlib
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import ControlFlowOp
from qiskit.converters import circuit_to_dag, dag_to_circuit

def block_ops(circ):
    blk = [x for x in circ.data if x.operation.name == "if_else"]
    return [i.operation.name for i in blk[0].operation.blocks[0].data] if blk else None

# 1. the library: does assigning node.op on a node of dag.op_nodes() change the DAG?
qc = QuantumCircuit(2, 1); qc.measure(0, 0)
with qc.if_test((qc.clbits[0], 1)):
    qc.x(1)
dag = circuit_to_dag(qc)
for node in dag.op_nodes(ControlFlowOp):
    nbs = []
    for b in node.op.blocks:
        nb = b.copy_empty_like(); nb.z(0); nbs.append(nb)
    node.op = node.op.replace_blocks(nbs)
print("1. after `node.op = replace_blocks([z])`, the if block holds:", block_ops(dag_to_circuit(dag)))

# 2. the client's sk_synthesis (CustomUnitarySynthesis) on rz inside an if_test
from tests.local.processor_fixture import SimpleAllToAllProcessor
from qiskit_alice_bob_provider.local.backend import ProcessorSimulator
backend = ProcessorSimulator(SimpleAllToAllProcessor(), translation_stage_plugin="sk_synthesis")
c = QuantumCircuit(1, 1); c.measure(0, 0)
with c.if_test((c.clbits[0], 1)):
    c.rz(np.pi * 0.25, 0)
try:
    t = transpile(c, backend, seed_transpiler=1)
    print("2. rz(pi/4) inside an if_test, after transpile with sk_synthesis, the if block holds:", block_ops(t))
except Exception as e:
    print("2. transpile failed:", type(e).__name__, str(e)[:300])
c2 = QuantumCircuit(1); c2.rz(np.pi * 0.25, 0)
print("3. rz(pi/4) outside control flow:", dict(transpile(c2, backend, seed_transpiler=1).count_ops()))

# 4. the provider's local backends: transpiled and noisy circuits
from qiskit_alice_bob_provider import AliceBobLocalProvider
p = AliceBobLocalProvider()
for b in p.backends():
    n = min(2, b.num_qubits)
    c = QuantumCircuit(n, n)
    c.initialize("+", 0)
    if n > 1:
        c.cx(0, 1)
    c.measure_x(0, 0)
    if n > 1:
        c.measure(1, 1)
    try:
        t = transpile(c, b, seed_transpiler=3)
        job = b.run(t, shots=5, seed_simulator=1)
        noisy = job.noisy_circuits()[0] if hasattr(job, "noisy_circuits") else None
        h1 = hashlib.sha1(str(t).encode()).hexdigest()[:10]
        h2 = hashlib.sha1(str(noisy).encode()).hexdigest()[:10] if noisy is not None else "-"
        print(f"4. {b.name}: transpiled {h1} {dict(t.count_ops())}, noisy {h2}")
    except Exception as e:
        print(f"4. {b.name}: failed {type(e).__name__} {str(e)[:150]}")

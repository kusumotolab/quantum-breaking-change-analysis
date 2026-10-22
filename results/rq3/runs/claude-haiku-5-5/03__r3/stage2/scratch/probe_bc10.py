import qiskit_alice_bob_provider.plugins.state_preparation as sp
from qiskit import QuantumCircuit, transpile
from qiskit_alice_bob_provider.local.backend import ProcessorSimulator
from qiskit_alice_bob_provider.local.provider import *  # noqa
from qiskit.transpiler.passes import HighLevelSynthesis
import inspect
from tests.local.test_backend import SimpleProcessor  # noqa
orig = sp._get_high_level_synthesis
for flag in (True, False):
    def patched(config, flag=flag):
        hls = HighLevelSynthesis(hls_config=config.hls_config, coupling_map=config.coupling_map, target=config.target, use_qubit_indices=True, equivalence_library=sp.SessionEquivalenceLibrary, basis_gates=config.basis_gates, qubits_initially_zero=flag)
        return hls
    sp._get_high_level_synthesis = patched
    backend = ProcessorSimulator(SimpleProcessor(1))
    circ = QuantumCircuit(3)
    circ.initialize(2, [0, 1])
    circ.reset(2)
    t = transpile(circ, backend)
    print('flag', flag, [(n.operation.name, n.operation.params, [t.find_bit(q).index for q in n.qubits]) for n in t.data if n.operation.name=='initialize'])

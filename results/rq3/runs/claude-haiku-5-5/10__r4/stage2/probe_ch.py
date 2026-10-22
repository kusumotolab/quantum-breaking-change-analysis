import sys, warnings
sys.path.insert(0, '/w')
warnings.simplefilter('ignore')
from qiskit import QuantumCircuit, transpile
from qiskit_alice_bob_provider.local.backend import ProcessorSimulator
from tests.local.test_backend import SimpleAllToAllProcessor
c = QuantumCircuit(2)
c.ch(0, 1)
for plugin in ['sk_synthesis', 'state_preparation']:
    b = ProcessorSimulator(SimpleAllToAllProcessor(), translation_stage_plugin=plugin)
    try:
        t = transpile(c, b)
        print(plugin, 'ok', dict(t.count_ops()))
    except Exception as e:
        print(plugin, 'err', repr(e)[:160])
print('basis', sorted(map(str, b.target.operation_names)))

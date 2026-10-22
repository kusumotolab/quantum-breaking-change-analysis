import warnings; warnings.simplefilter('ignore')
import json, numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_alice_bob_provider.local.backend import ProcessorSimulator
from qiskit_alice_bob_provider.processor.interpolated_cat import InterpolatedCatProcessor
from qiskit_alice_bob_provider.processor.serialization.model import SerializedProcessor
from tests.local.processor_fixture import SimpleProcessor
ser = SerializedProcessor.model_validate_json(open('/w/tests/processor/serialization/data/all_types.json').read())
b = ProcessorSimulator(InterpolatedCatProcessor(ser, alpha=np.sqrt(5)))
t=b.target
print(t.instruction_supported('delay', qargs=(0,)), t.operation_names)
c = QuantumCircuit(2,2); c.initialize('0',0); c.measure(0,0)
transpile(c, ProcessorSimulator(SimpleProcessor()))
print(t.instruction_supported('delay', qargs=(0,)))
print(t.operation_from_name('delay'), t.qargs_for_operation_name('delay'))
import qiskit.transpiler.passes.basis.unroll_custom_definitions as u
c = QuantumCircuit(2, 2)
c.initialize('+', 0); c.initialize('0', 1); c.x(0); c.delay(800, 0, unit='s'); c.y(0); c.cx(0,1)
try: transpile(c,b,optimization_level=1); print("L1 ok"); transpile(c,b); print("L2 ok")
except Exception as e: print('ERR',e)

print(t.instruction_supported(operation_name='delay', qargs=(0,)), t.instruction_supported(operation_name='delay', qargs=(1,)))
print(t.instruction_supported('x', (0,)))

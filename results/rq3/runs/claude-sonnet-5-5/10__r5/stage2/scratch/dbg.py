import traceback
from qiskit import QuantumCircuit, transpile
from qiskit_alice_bob_provider import AliceBobLocalProvider
b=AliceBobLocalProvider().get_backend('EMU:40Q:LOGICAL_TARGET')
c=QuantumCircuit(2); c.ch(0,1)
try: transpile(c,b)
except Exception: traceback.print_exc()
print(b.target.operation_names)

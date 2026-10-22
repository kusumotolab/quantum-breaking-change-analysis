from qiskit.circuit import Clbit, ClassicalRegister
from qiskit.exceptions import QiskitError
from qdao.qiskit.instruction import Instruction
try:
    from qiskit.qasm2 import QASM2Error
except ImportError:
    from qiskit.qasm.exceptions import QasmError as QASM2Error
inst = Instruction("x", 1, 0, [])
inst.condition = (Clbit(), 1)
try:
    inst._qasmif("x q[0];")
    print("_qasmif on a single-bit condition: no exception")
except Exception as e:
    print(f"_qasmif on a single-bit condition: {type(e).__module__}.{type(e).__name__}: {e}"[:200])
    print(f"  caught by except QASM2Error (QasmError on the old side): {isinstance(e, QASM2Error)}; by except QiskitError: {isinstance(e, QiskitError)}")
inst.condition = (ClassicalRegister(1, "c"), 1)
print("_qasmif on a register condition:", inst._qasmif("x q[0];"))

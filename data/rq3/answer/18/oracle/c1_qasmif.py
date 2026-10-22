"""C1 (S1, S2): Instruction._qasmif still refuses a condition on a single bit (OpenQASM 2 can only
condition on a register) with an OpenQASM 2 error that `except QASM2Error` and `except QiskitError`
catch, and still writes the if statement for a register condition.

As results/rq3/notes/checks/18_qasmif_error.py. The class of the error is not compared (the ground
truth accepts QASM2Error and its subclass QASM2ExportError), only what catches it. Before the
migration QasmError was already the same class as QASM2Error.
"""
from qiskit.circuit import ClassicalRegister, Clbit
from qiskit.exceptions import QiskitError

from qdao.qiskit.instruction import Instruction

try:
    from qiskit.qasm2 import QASM2Error
except ImportError:
    from qiskit.qasm.exceptions import QasmError as QASM2Error


def single_bit():
    inst = Instruction("x", 1, 0, [])
    inst.condition = (Clbit(), 1)
    try:
        inst._qasmif("x q[0];")
    except Exception as e:
        return {"caught by except QASM2Error": isinstance(e, QASM2Error),
                "caught by except QiskitError": isinstance(e, QiskitError)}
    return "no exception"


def register():
    inst = Instruction("x", 1, 0, [])
    inst.condition = (ClassicalRegister(1, "c"), 1)
    return inst._qasmif("x q[0];")


observe("_qasmif on a single-bit condition", single_bit)
observe("_qasmif on a register condition", register)

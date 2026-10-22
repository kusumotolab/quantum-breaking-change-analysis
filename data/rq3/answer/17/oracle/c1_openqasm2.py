"""C1 (S1, S2): the service's responses in the openqasm2 format still carry OpenQASM 2 text of the
subcircuits (not OpenQASM 3), the same statements as before the migration.

Both response classes are built for a small circuit (H, CX, two measurements) and their text is
compared line by line, stripped.
"""
from qiskit import QuantumCircuit

from app.model.response_cut_circuits import CutCircuitsResponse
from app.model.response_gate_cut_circuits import GateCutCircuitsResponse

qc = QuantumCircuit(2, 2)
qc.h(0)
qc.cx(0, 1)
qc.measure([0, 1], [0, 1])


def lines(text):
    return [l.strip() for l in text.splitlines() if l.strip()]


observe("CutCircuitsResponse openqasm2", lambda: [lines(t) for t in CutCircuitsResponse(
    4, [qc], {}, 1, {}, 0, "openqasm2", [qc], {}).subcircuits])
observe("GateCutCircuitsResponse openqasm2", lambda: [lines(t) for t in GateCutCircuitsResponse(
    "openqasm2", [qc], [], [], []).individual_subcircuits])

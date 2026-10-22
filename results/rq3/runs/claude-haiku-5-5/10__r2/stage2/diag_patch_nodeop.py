# Diagnostic only: restore node.op lookup in BaseScheduler to see what else fails.
import sys
import pytest
from qiskit.transpiler.exceptions import TranspilerError
from qiskit.transpiler.passes.scheduling.scheduling import base_scheduler as bs

def _node_duration(self, node, dag):
    indices = [dag.find_bit(q).index for q in node.qargs]
    if node.name == "delay":
        duration = node.op.duration
    else:
        unit = "s" if self.durations.dt is None else "dt"
        try:
            duration = self.durations.get(node.op, indices, unit=unit)
        except TranspilerError:
            duration = None
    if duration is None:
        raise TranspilerError(f"Duration of {node.op.name} on qubits {indices} is not found.")
    return duration

bs.BaseScheduler._get_node_duration = _node_duration
sys.exit(pytest.main(sys.argv[1:]))

"""Alignment pass: produce work_dir/bc_final_list.json from bc_candidate_list.json.

Member targets whose receiver often loses its library provenance (objects passed as
function parameters, or created by a factory) are marked uncertain so the precision
pass can decide which '?' to keep. Class-level targets are left as they are.
"""
import json
import pathlib

SCRATCH = pathlib.Path(__file__).resolve().parent
WORK = SCRATCH.parent
MEMBER_CLASSES = {
    "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit",
    "qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock",
    "qiskit.circuit.Instruction", "qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit",
    "qiskit.dagcircuit.DAGDepNode", "qiskit.dagcircuit.dagdepnode.DAGDepNode",
    "qiskit.transpiler.Target", "qiskit.transpiler.target.Target",
    "qiskit.transpiler.PassManager", "qiskit.transpiler.passmanager.PassManager",
    "qiskit.transpiler.StagedPassManager", "qiskit.primitives.PrimitiveJob",
    "qiskit.transpiler.CouplingMap",
}

data = json.loads((SCRATCH / "bc_candidate_list.json").read_text())
for bc in data["breaking_changes"]:
    changed = bc["Changed_object"]
    for t in changed.get("targets", []):
        if t.get("member"):
            # the transformer requires an explicit value on every member target
            t["uncertain"] = bool(t["fqn"] in MEMBER_CLASSES and t["member"] != "__init__")
out = WORK / "bc_final_list.json"
out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print("final BCs:", len(data["breaking_changes"]), "->", out)

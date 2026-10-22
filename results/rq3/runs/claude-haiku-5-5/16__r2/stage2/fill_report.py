import json
from pathlib import Path

STAGE2 = Path("/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/16__r2/stage2")
REPORT = STAGE2 / "repair_report.json"
PREFLIGHT = STAGE2 / "preflight.json"

SCHEDULE = "src/cutqc2/cutqc/helper_functions/schedule.py"
TESTHWEA = "src/cutqc2/cutqc/qcg/utils/testhwea.py"
CUDAQ = "src/cutqc2/qiskit_to_cudaq.py"

report = json.loads(REPORT.read_text())
preflight = json.loads(PREFLIGHT.read_text())
entries = {e["bc_id"]: e for e in report["entries"]}


def set_entry(bc_id, status, changed=(), evidence=(), notes=""):
    e = entries[bc_id]
    e["status"] = status
    e["changed_files"] = list(changed)
    e["evidence"] = list(evidence)
    e["notes"] = notes


set_entry(
    10, "repaired", [SCHEDULE],
    evidence=[
        "py_locate: schedule.py:9 import qiskit.compiler.assemble (high); schedule.py:126 call assemble (high)",
        "sandbox seq 11: qiskit 2.1.1 qiskit.compiler exports only transpile",
        "sandbox seq 11: AerSimulator().run([qc], shots=5, memory=True).result().get_memory(0) returns the memory",
    ],
    notes=(
        "assemble was removed in 2.0. The Qobj step is dropped: both branches now call "
        "run(job_circuits, shots=schedule_item.shots, memory=True), per the Adaptation_method. "
        "schedule/sequence have no call sites in the client (the 'schedule' text hits in dynamic_definition.py are local variables). "
        "The real-device branch (device.run) is not exercised in the sandbox (no IBMQ access)."
    ),
)

set_entry(
    42, "repaired", [SCHEDULE, TESTHWEA],
    evidence=[
        "py_locate (filter=applied, omits optimization_level): schedule.py:115, 281, 287; testhwea.py:12",
    ],
    notes=(
        "optimization_level=1 added to the four transpile calls that omit it, per the Adaptation_method. "
        "Caveat from the BC note: level 2 does not reproduce level 1's trivial layout unless layout_method='trivial' "
        "or initial_layout is set. The Adaptation names only optimization_level=1, so no layout argument was added."
    ),
)

set_entry(
    53, "repaired", [CUDAQ],
    evidence=[
        "py_locate (resolver, medium): qiskit_to_cudaq.py:45 read CircuitInstruction.params",
        "sandbox seq 11: for qc.unitary(np.eye(2), [0]), inst.params is empty and inst.operation.params[0] is the ndarray matrix",
    ],
    notes=(
        "instr.params -> instr.operation.params, the replacement named in the Adaptation_method. "
        "For parametric gates the two are identical; for UnitaryGate the matrix is still passed as before. "
        "What the converter does with a matrix parameter is unchanged by this repair."
    ),
)

set_entry(
    14, "unaffected",
    evidence=["supplemental text scan: schedule.py:94,96; ibmq_functions.py:37-41,81-82 (configuration())"],
    notes=(
        "These are configuration() calls on IBMQ provider device objects (provider.get_backend), "
        "not qiskit's BasicSimulator, which the client does not reference. Same-name text hits only."
    ),
)

set_entry(
    16, "unaffected",
    evidence=[
        "py_locate: schedule.py:115, 281, 287 and testhwea.py:12 call transpile",
        "grep: none of the call sites passes inst_map, backend_properties, instruction_durations or timing_constraints",
    ],
    notes="The only keyword args passed are backend= (and optimization_level=1 added under BC 42).",
)

set_entry(
    43, "unaffected",
    evidence=[
        "sandbox seq 11: transpile's qubits_initially_zero defaults to True in 2.1.1",
        "grep: no initialize()/set_statevector() state preparation in src or tests",
    ],
    notes=(
        "The client's transpile calls keep the default. The Adaptation applies only when circuit qubits do not start in |0>; "
        "the ancilla matches in src are comments or qcg circuit builders that act on |0> qubits with ordinary gates."
    ),
)

set_entry(
    55, "unaffected",
    evidence=[
        "grep: no assignment to a DAGOpNode .op attribute in src or tests",
        "text hits cut_circuit.py:84,133,134,419 and non_ibmq_functions.py:102,103,118,119 are reads (op.name, op=vertex.op, operation=subcircuit_op.op)",
    ],
    notes="No DAGOpNode.op write exists in the client, so the 2.1.1 set_op semantics do not change behaviour here.",
)

set_entry(
    7, "not_found",
    evidence=["locator and supplemental scan: no 'import qiskit.qobj' in the client"],
    notes="The text hits were the local name 'qobj' in schedule.py, removed by the BC 10 edit.",
)

ENV_NOTES = {
    57: ("pyproject.toml:13 classifiers list Linux only; sandbox uname -m: x86_64 (seq 11)."),
    58: ("pyproject.toml:10 requires-python >=3.12; the sandbox runs Python 3.12.15 (version probe)."),
    59: ("requirements.txt:141 declares sympy==1.14.0 and the locked install provides it; no 'import sympy' in src or tests."),
    60: ("requirements.txt:140 declares symengine==0.13.0 and the locked install provides it; no qpy use in src or tests."),
    61: ("requirements.txt:118 declares python-dateutil==2.9.0.post0 and the locked install provides it; no dateutil import in src or tests."),
    62: ("The client targets Python 3.12 (pyproject.toml:10); the 3.9 deprecation does not apply."),
    63: ("No source build ran: the uv build cache in the sandbox has no build directories (seq 25). qiskit 2.1.1 came from the lock."),
}
for bc_id, note in ENV_NOTES.items():
    set_entry(bc_id, "environment_checked", notes=note)

explicit = set(entries[i]["bc_id"] for i in []) | {10, 14, 16, 42, 43, 53, 55, 7} | set(ENV_NOTES)
for bc_id in sorted(entries):
    if bc_id in explicit:
        continue
    set_entry(
        bc_id, "not_found",
        evidence=["py_locate (complete run, 0 hits) and supplemental text scan: no candidate for this entity"],
        notes="No client code references the entities named in this BC.",
    )

report["entries"] = [entries[i] for i in sorted(entries)]
report["extra_install_commands"] = []

validation_commands = preflight["validation_commands"]
seqs = [21, 22, 23, 24]  # sandbox exec seqs of the final, post-edit runs, in declared order
assert len(validation_commands) == len(seqs)
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": cmd, "status": "passed", "exec_seq": seq}
        for cmd, seq in zip(validation_commands, seqs)
    ],
}
REPORT.write_text(json.dumps(report, indent=2) + "\n")
print("entries:", len(report["entries"]))
from collections import Counter
print(Counter(e["status"] for e in report["entries"]))

"""Fill the Stage-2 repair ledger for the qiskit 1.2.4 -> 2.1.1 client repair."""
import json
from pathlib import Path

STAGE2 = Path(__file__).resolve().parent
RUN = STAGE2.parent
REPORT = STAGE2 / "repair_report.json"

report = json.loads(REPORT.read_text())
preflight = json.loads((STAGE2 / "preflight.json").read_text())

SCHEDULE = "src/cutqc2/cutqc/helper_functions/schedule.py"
CUT = "src/cutqc2/core/cut_circuit.py"
QGRID_S = "src/cutqc2/cutqc/qcg/Supremacy/Qgrid_Sycamore.py"
QGRID_O = "src/cutqc2/cutqc/qcg/Supremacy/Qgrid_original.py"

NO_USE = "no locator hit; grep of src/tests/examples for the named API found no use"

# bc_id -> (status, changed_files, evidence, notes)
D = {}


def set_(ids, status, notes, evidence=(), files=()):
    for i in ids:
        D[i] = (status, list(files), list(evidence), notes)


set_([0], "manual",
     "ibmq_functions.py calls device.configuration() and device.properties() (BackendV1 API) "
     "and imports IBMQ, which qiskit 2.1.1 does not provide; schedule.get_device_info depends on it. "
     "The notes give no Before->After for the IBMQ provider path, and the replacement "
     "(qiskit-ibm-runtime) is not in the environment or the BC evidence. Not edited; needs a decision.",
     evidence=["src/cutqc2/cutqc/helper_functions/ibmq_functions.py:1,39-46 (IBMQ import, configuration())",
               "sandbox exec seq 30: `from qiskit import IBMQ` -> ImportError in qiskit 2.1.1"])

set_([17], "repaired",
     "schedule.py: removed `assemble` import and the qobj=assemble(...) step; the transpiled "
     "job_circuits are passed to run() with shots= and memory=True (the BC's Adaptation_method). "
     "Verified in the sandbox: AerSimulator qasm_simulator .run(circuits, shots=, memory=True) works. "
     "The IBM device branch (device.run) is NOT verified: qiskit-ibm-runtime is not installed. "
     "schedule.py cannot be imported here (helper_functions is not on PYTHONPATH), so it is not covered by validation.",
     evidence=["skill/references BC 17 Adaptation_method",
               "sandbox exec seq 12: Aer run with circuits, shots, memory=True returns 64 memory entries per circuit"],
     files=[SCHEDULE])

set_([24], "unaffected",
     "The four transpile calls that the locator hit (schedule.py:115, 281, 287; testhwea.py:12) pass only "
     "backend (keyword or positional). None passes inst_map, backend_properties, instruction_durations or timing_constraints.",
     evidence=["schedule.py:115,281,287", "src/cutqc2/cutqc/qcg/utils/testhwea.py:12"])

set_([44], "repaired",
     "Node-identity fix in cut_circuit.get_dag_metadata: vertex_ids was keyed by id(node), but in 2.x each "
     "topological_op_nodes()/edges() call returns new copies, so the edge loop raised KeyError (6 tests failed). "
     "Keyed on the node object instead; DAGOpNode equality is by node id (probed: 4 distinct nodes, identical gates "
     "stay distinct). The locator did not hit this: no `.op` writes exist in the client (the BC's pattern), so the "
     "fix is for the same copy semantics, not the write pattern. The same file's import of DAGOpNode was moved to "
     "qiskit.dagcircuit (the module path qiskit.dagcircuit.dagcircuit no longer exports it); that import edit is not a BC.",
     evidence=["baseline pytest (seq 10 and 21): KeyError at cut_circuit.py:182 before the fix",
               "sandbox probe: id(node) differs between two topological_op_nodes() calls; node == node across calls",
               "final pytest exec seq 29: 30 passed"],
     files=[CUT])

set_([47], "unaffected",
     "No subclassing of Bit/Register/Qubit in the client. Qubit(...) at cut_circuit.py:404 constructs the concrete "
     "Qubit class, which 2.x still allows. Qubit values are used as dict keys, not compared with `is`.",
     evidence=["src/cutqc2/core/cut_circuit.py:404"])

set_([49], "repaired",
     "Pass idle_wires=True to every qiskit draw() call (BC's Adaptation_method), so the text output keeps the 1.x "
     "all-wires default. Calls: cut_circuit.__str__, and the Qgrid_Sycamore/Qgrid_original benchmark generators "
     "(draw to text, the latter to files). idle_wires exists in 2.1.1 QuantumCircuit.draw (checked in sandbox).",
     evidence=["sandbox: 'idle_wires' in inspect.signature(QuantumCircuit.draw) -> True",
               "final pytest exec seq 29: 30 passed"],
     files=[CUT, QGRID_S, QGRID_O])

set_([55], "unaffected",
     "No call in the client passes both coupling_map and basis_gates to transpile or generate_preset_pass_manager. "
     "The basis_gates/coupling_map strings in schedule.py:84-85 are field names in a device-info lookup, not transpile arguments.",
     evidence=["schedule.py:84-85", "schedule.py:115,281,287", "testhwea.py:12"])

set_([56], "unaffected",
     "All transpile inputs start in |0>: circuits come from QuantumCircuit construction (cut subcircuits, gen_hwea) and "
     "the client has no state preparation (grep: no initialize, StatePreparation, prepare_state). "
     "Ancilla assumptions therefore hold; qubits_initially_zero=True is correct for these calls.",
     evidence=["grep over src/tests: no initialize/StatePreparation/prepare_state",
               "schedule.py:115,281,287; testhwea.py:12"])

set_([6], "unaffected",
     "Only StatevectorSampler (a V2 primitive, tests/test_qiskit_to_cudaq.py) is used; the removed V1 Sampler/Estimator are not.",
     evidence=["tests/test_qiskit_to_cudaq.py:3,77"])

set_([23], "unaffected",
     "WireCutGate calls super().__init__(data=..., num_qubits=1, label=...) and passes neither duration nor unit.",
     evidence=["src/cutqc2/core/cut_circuit.py:22-27"])

set_([54], "unaffected",
     "The four transpile calls use default routing. The client does not compare routed circuits to fixed outputs; "
     "schedule.py consumes sampled counts. Validation passes with the 2.1.1 heuristics.",
     evidence=["schedule.py:115,281,287; testhwea.py:12", "final pytest exec seq 29"])

set_([64], "environment_checked",
     "The sandbox is x86_64 Linux (uname -m). qiskit 2.1.1 installed and imported.",
     evidence=["sandbox: uname -m -> x86_64", "sandbox version probe: qiskit 2.1.1"])

set_([65], "environment_checked",
     "The sandbox runs Python 3.12.15, which is above the 3.9 minimum.",
     evidence=["sandbox version probe: python 3.12.15"])

set_([66], "environment_checked",
     "qiskit was installed from a prebuilt wheel (locks/new.txt, wheelhouse), so no Rust source build was needed.",
     evidence=["install command 2 output: qiskit==2.1.1 installed"])

set_([67], "environment_checked",
     "No client code imports dateutil (grep). requirements.txt already pins python-dateutil==2.9.0.post0, so the "
     "environment does not depend on qiskit pulling it in.",
     evidence=["grep over src/tests: no dateutil import", "requirements.txt:118"])

set_([68], "environment_checked",
     "No client code uses sympy-dependent qiskit calls (grep for sympify/sympy: none). sympy==1.14.0 stays pinned in requirements.txt and is installed.",
     evidence=["grep over src/tests: no sympy use", "requirements.txt:141"])

set_([69], "environment_checked",
     "No client code uses QPY (grep: none). symengine==0.13.0 stays pinned in requirements.txt and is installed.",
     evidence=["grep over src/tests: no qpy use", "requirements.txt:140"])

# BCs with no client usage found: not_found
for i in range(70):
    if i not in D:
        D[i] = ("not_found", [], [], NO_USE)

entries = []
for i in range(70):
    status, files, evidence, notes = D[i]
    entries.append({"bc_id": i, "status": status,
                    "hit_count": next(e["hit_count"] for e in report["entries"] if e["bc_id"] == i),
                    "changed_files": files, "evidence": evidence, "notes": notes})
report["entries"] = entries

# Stage-1 coverage gap, not a BC: recorded in the report notes of the entry it touches most.
report["extra_install_commands"] = []

# validation: every declared command, the latest run, in declared order
latest = {
    preflight["validation_commands"][0]: 26,
    preflight["validation_commands"][1]: 27,
    preflight["validation_commands"][2]: 28,
    preflight["validation_commands"][3]: 29,
}
report["validation"] = {
    "overall": "passed",
    "commands": [{"command": c, "exec_seq": latest[c], "status": "passed"}
                 for c in preflight["validation_commands"]],
}

REPORT.write_text(json.dumps(report, indent=2) + "\n")
print("entries:", len(entries), "statuses:",
      {s: sum(1 for e in entries if e["status"] == s) for s in sorted({e["status"] for e in entries})})

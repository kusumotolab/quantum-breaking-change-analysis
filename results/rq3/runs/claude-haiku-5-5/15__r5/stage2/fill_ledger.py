import json
import sys

report_path = sys.argv[1]
report = json.load(open(report_path))
entries = {e["bc_id"]: e for e in report["entries"]}

TP = "qvtsim/transpiler_passes.py"

decided = {
    2: dict(
        status="repaired",
        changed_files=[TP],
        evidence=[
            "terra 0.21 dagcircuit.py:540 apply_operation_back(self, op, qargs=(), cargs=()) and :576 apply_operation_front take no condition argument; the condition is read from op.condition",
            "DAGOpNode (dagnode.py:94, __slots__ op, qargs, cargs, sort_key) has no condition attribute, so the old block[0].condition and nd.condition reads also fail",
            "transpiler_passes.py: removed the 4th argument at the two 4-argument call sites (old lines 176-179 and 232-237); the 2-argument calls (217-220) were already valid",
            "the condition stays on op.condition, so no c_if is needed for nodes taken from the source DAG",
            "exercised in the sandbox: single 1q node path (h(0)) and force_consolidate=True path both ran in probes",
        ],
        notes="Adaptation differs from the BC text on purpose: BC says op.c_if(c, value), but for nodes from the source DAG the condition is already on op, so dropping the argument is the equivalent call. Locator hits: 3 (one 2-argument call at line 217 was already valid).",
    ),
    3: dict(
        status="repaired",
        changed_files=[TP],
        evidence=[
            "baseline validation (sandbox seq 6, exit 1): transpiler_passes.py:146 AttributeError: 'DAGOpNode' object has no attribute 'type'",
            "replaced nd.type == 'op' with isinstance(nd, DAGOpNode) (BC adaptation); added the import at transpiler_passes.py:26 from qiskit.dagcircuit (DAGOpNode exported by dagcircuit/__init__.py:43)",
            "other DAG-node reads in the file (nd.op, nd.qargs, nd.cargs, block[0].name) are on op nodes, where DAGOpNode still defines them",
            "the AST locator reported 0 hits for this BC: nd is untyped, so the locator did not attribute nd.type; found by running validation and reviewing the whole file",
        ],
        notes="Recall gap in the locator for untyped DAG-node variables; the whole-file review covered it.",
    ),
    24: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "transpiler_passes.py:118, 209 use self.mirror, a boolean attribute of the ApproxBlocks pass, not Instruction.mirror()",
            "grep of the client for '.mirror(' finds no call",
        ],
        notes="Locator hits (2) were on self.mirror, which the untraced receiver matched at low confidence.",
    ),
    32: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "transpiler_passes.py:215-216 reads qc.data by index (inst[0], inst[1]) and iterates the qubits; nothing mutates qargs or cargs as lists",
            "terra 0.21 quantumcircuitdata.py:115-121: CircuitInstruction supports __getitem__ and __iter__, so index access keeps working",
            "the non-force ApproxBlocks path that runs this loop executed in the sandbox probes (identity and flipped-block cases)",
        ],
        notes="Only the one qc.data read in the client; RequireInfo says it breaks only on list-only operations, none present.",
    ),
    37: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "numerical_class.py:110 (statevector_simulator, no shots): only get_statevector() is consumed. Sandbox probe: default shots 1 vs explicit 1024 gave identical statevectors (3-qubit probe circuit, no measurements)",
            "numerical_class.py:166 (qasm_simulator, no shots): effective shots is 1024 both before and after (probe; Aer qasm options.shots = 1024), so the value is unchanged",
            "notebook cell 5 (statevector, no shots) is the same case as numerical_class.py:110; cell 7 passes shots=nshots explicitly",
        ],
        notes="The statevector default changed from 1024 to 1 and the result did not change; the check used one 3-qubit probe circuit, not the QV circuits.",
    ),
    49: dict(
        status="unaffected",
        changed_files=[],
        evidence=[
            "locate-run.json: star_import_files is empty and the run is complete",
            "grep of the client for 'import *' finds nothing in .py or .ipynb",
            "all qiskit names the client imports are explicit (e.g. from qiskit import Aer, execute, QuantumCircuit), which __all__ does not affect",
        ],
        notes="The 35 locator hits are explicit imports, which this BC does not affect.",
    ),
}

ENV = {
    50: "setup.py:42 python_requires >=3.8; the sandbox runs Python 3.9.25 (pybd-py:3.9); the install and validation ran on it",
    51: "requirements.txt floors (numpy>=1.20.1, scipy>=1.6.1, matplotlib>=3.5.1, pandas>=1.2.3) are met by the lock's pins (numpy 1.20.1, scipy 1.6.1, matplotlib 3.5.1, pandas 1.2.3); the environment installed from /locks/new.txt",
    52: "the client does not build qiskit from source; the environment installs from the lock with --no-deps; the client's own code needs no Rust toolchain",
    53: "grep of the client for 'qpy' finds nothing; the client does not write or read QPY files",
    54: "grep of the client for 'QISKIT_PARALLEL' finds nothing; the client does not set it",
}

for bc_id, e in entries.items():
    if bc_id in decided:
        e.update(decided[bc_id])
    elif bc_id in ENV:
        e.update(status="environment_checked", changed_files=[], evidence=[ENV[bc_id]], notes="environment BC; recorded, not locatable")
    else:
        assert e["hit_count"] == 0, (bc_id, e["hit_count"])
        e.update(
            status="not_found",
            changed_files=[],
            evidence=["AST locator complete run: 0 hits for this BC's patterns (locate-run.json)",
                      "broad grep of the client for the API families in the breaking-change list (pulse, Optimizer, Backend/Job/Provider, Pauli, VQE, transpile, Gate params, etc.) finds no use"],
            notes="",
        )

preflight = json.load(open(report["preflight"]))
runs = [json.loads(line) for line in open(report["state_dir"] + "/exec_log.main.jsonl") if '"command"' in line]
commands = []
for command in preflight["validation_commands"]:
    mine = [x for x in runs if x["command"].strip() == command.strip()]
    latest = mine[-1]
    assert latest["exit_code"] == 0, latest
    commands.append({"command": command, "exec_seq": latest["seq"], "status": "passed"})
report["extra_install_commands"] = []
report["validation"] = {"overall": "passed", "commands": commands}
json.dump(report, open(report_path, "w"), indent=2)
print("updated", report_path, "entries:", len(report["entries"]))

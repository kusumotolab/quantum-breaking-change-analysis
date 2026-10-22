"""Fill the Stage-2 repair ledger with dispositions (scratch script, not part of the client)."""
import json
import sys
from pathlib import Path

STAGE2 = Path(sys.argv[1])
report_path = STAGE2 / "repair_report.json"
report = json.loads(report_path.read_text())

NOT_FOUND_NOTE = ("Locator: no hit for this BC's patterns. Repo-wide name search: the client "
                  "does not use the removed/changed name.")

repaired = {
    8: {
        "changed_files": ["zxpass/zxpass.py", "test/test_zxpass.py"],
        "evidence": [
            "2.3.1 probe (sandbox): Instruction has no .condition; conditional ops are if_else "
            "IfElseOp nodes with .condition (ClassicalRegister, value) and one block.",
            "BC adaptation: `qc.x(0).c_if(0, 1)` -> `with qc.if_test((qc.clbits[0], True)): qc.x(0)`.",
        ],
        "notes": "zxpass.py: measure/reset detection no longer reads gate.condition; conditional "
                 "gates are detected by name 'if_else' and the single gate is read from its block. "
                 "Grep-verified: no remaining Instruction.condition reads in the client.",
    },
    9: {
        "changed_files": ["zxpass/zxpass.py", "test/test_zxpass.py"],
        "evidence": [
            "Locator hits (low confidence, untraced receivers): test/test_zxpass.py x11 and "
            "zxpass/zxpass.py:321 (`.c_if`). All sites verified by reading.",
            "2.3.1 probe: Instruction has no c_if attribute.",
            "pytest after repair: 18/19 pass; the conditional tests (round trip, z, x, s, "
            "unsupported, hybrid) pass with the if_test form.",
        ],
        "notes": "zxpass.py: _recover_conditional_gate builds IfElseOp((creg, value), body) "
                 "instead of c_if. Tests: `qc.<g>(q).c_if(c, v)` -> `with qc.if_test((c, v)): "
                 "qc.<g>(q)`; DAG assertions read op.name == 'if_else' and the block's gate. "
                 "Not a BC-list break but found by validation: DAGCircuit.cregs/qregs are no "
                 "longer assignable (fixed with add_creg/add_qreg in _recover_dag). "
                 "OPEN: test_conditional_gate_passthrough still fails: its _run_zxpass helper "
                 "compares Statevectors, and 2.3.1 Statevector.from_instruction refuses "
                 "circuits with control-flow ops (verified in sandbox). No BC covers this.",
    },
    57: {
        "changed_files": ["zx_transpiler_pass_demo.ipynb"],
        "evidence": [
            "Locator hit: zx_transpiler_pass_demo.ipynb cell 1 `qc.draw(...)` (QuantumCircuit.draw, "
            "idle_wires omitted).",
            "Same-typed receivers the locator does not trace: cell 4 `zx_qc` (PassManager.run "
            "result) and cell 5 `opt_qc` (transpile result), both QuantumCircuit.",
        ],
        "notes": "Added idle_wires=True to the three draw calls to keep the pre-2.0 display; "
                 "display-only, not exercised by the validation commands; the notebook is "
                 "valid JSON after the edit (checked with json.loads).",
    },
}

unaffected = {
    30: ("Locator: 4 transpile hits (benchmarking/run_benchmarks.py:41,43; zx_transpiler_pass_demo.ipynb "
         "cell 5). None passes inst_map, backend_properties, instruction_durations or "
         "timing_constraints: they pass basis_gates, optimization_level and optimization_method only."),
    32: ("Locator: transpile hits at benchmarking/run_benchmarks.py:41,43. The circuits come from "
         "QASM files or are built from freshly allocated |0> qubits, so the 2.x "
         "qubits_initially_zero=True assumption holds; no qubits_initially_zero=False is needed."),
    62: ("Locator: transpile hits, all with optimization_level=3. The BC changes routing only at "
         "level 0, so these calls keep their output."),
    64: ("Locator: zxpass/plugin.py:26 subclasses PassManagerStagePlugin. ZXPlugin is registered "
         "under the qiskit.transpiler.optimization entry point (pyproject.toml), and BC 64 is about "
         "translation-stage plugins, so it is outside the BC. 2.3.1 pass_manager signature matches "
         "ZXPlugin's (probed). Runtime direction of optimization_method='zxpass' output not tested."),
}

env_checked = {
    68: "Client requires-python >=3.10 (pyproject.toml), which matches 2.3.1's floor; sandbox runs Python 3.12.15.",
    69: "Client does not import sympy, symengine or dateutil (repo-wide search); none are declared in requirements.txt.",
    70: "requirements.txt declares numpy>=1.24.0 (admits the 1.21 floor); the client does not pin rustworkx.",
    71: "No 32-bit target is declared by the client; qiskit 2.3.1 installed in the sandbox from the wheelhouse.",
    72: "Informational: no macOS x86-64 CI or platform change was made by this repair; not tested on macOS.",
    73: "Client does not use qpy (repo-wide search), so QPY 10-12 loading is not reached.",
}

for entry in report["entries"]:
    bc = entry["bc_id"]
    if bc in repaired:
        entry["status"] = "repaired"
        entry.update(repaired[bc])
    elif bc in unaffected:
        entry["status"] = "unaffected"
        entry["evidence"] = [unaffected[bc]]
        entry["notes"] = "Judged unaffected on source evidence."
    elif bc in env_checked:
        entry["status"] = "environment_checked"
        entry["evidence"] = [env_checked[bc]]
        entry["notes"] = ""
    else:
        entry["status"] = "not_found"
        entry["evidence"] = []
        entry["notes"] = NOT_FOUND_NOTE
        if bc == 31:
            entry["notes"] = ("Locator: 0 hits. Every transpile call in the client passes "
                              "optimization_level explicitly, so the changed default is never used.")

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [{
        "command": "cd /w && python -m pytest -q -p no:cacheprovider",
        "exec_seq": 10,
        "status": "failed",
    }],
}
report_path.write_text(json.dumps(report, indent=2) + "\n")
counts = {}
for entry in report["entries"]:
    counts[entry["status"]] = counts.get(entry["status"], 0) + 1
print(len(report["entries"]), counts)

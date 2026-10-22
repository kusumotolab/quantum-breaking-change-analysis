import json
import sys

REPORT = sys.argv[1]
BC_LIST = sys.argv[2]

report = json.load(open(REPORT))
bcs = {b["Id"]: b for b in json.load(open(BC_LIST))["breaking_changes"]}
hits = {}
for e in report["entries"]:
    hits[e["bc_id"]] = e["hit_count"]

ENV = {
    0: "Environment BC: in-place upgrade from terra 0.25/0.44 is unsupported. Built a fresh venv (`uv venv --clear /venv`) and installed the lock; qiskit 1.0.1 probed in the sandbox (`sandbox.py version --dist qiskit --module qiskit` -> 1.0.1). No qiskit-terra present.",
    1: "Environment BC: the lock installs symengine 0.11.0, rustworkx 0.14.1, numpy 1.23.4 (<2) (install seq 2). The client declares none of symengine/rustworkx/qiskit (requirements.txt and pyproject.toml declare numpy==1.23.4, qiskit-aer==0.13.0 only); policy is `none`, manifests unchanged.",
    2: "Environment BC: build/platform floors. The environment installs qiskit from the wheelhouse (`--no-deps`, install seq 2); no source build of qiskit. Not verified on macOS or 32-bit platforms, which this sandbox does not run.",
    3: "Environment BC: optional extras. grep of the client for `toqm` and `bip-mapper` found no use; manifests declare no qiskit extras.",
    4: "Environment BC: graphviz plotting. grep of the client for plot_gate_map / plot_coupling_map / plot_error_map / plot_circuit_layout found no use.",
}

NOT_FOUND_NOTE = "Complete AST locator run (locate-run.json, complete=True, no supplemental scan required) found no hit for this BC."
READ_WRITE_NOTE = " A grep of the client for the named attributes also found no use."

UNAFFECTED = {
    18: {
        "files": [],
        "evidence": ["qdao/qiskit/gate.py:80,84 - `decomposition` comes from scipy.linalg.schur(Operator(self).data); `decomposition.diagonal()` is numpy.ndarray.diagonal, not QuantumCircuit.diagonal."],
        "notes": "The one hit (gate.py:84, low confidence, untraced receiver) is a same-named unrelated API. Receiver origin checked; no edit.",
    },
    19: {
        "files": [],
        "evidence": [
            "example.py:23 and tests/qdao/engine_test.py:184,234,264,294,354,449,534 - each `.qasm()` receiver is a QuantumCircuit (transpile() or random_circuit() output), so the hit is BC 20, not Instruction.qasm.",
            "grep of the client: no `.qasm()` call on a qiskit Instruction. qdao/qiskit/instruction.py defines its own Instruction.qasm, which the client implements itself.",
        ],
        "notes": "All 8 hits are false positives for Instruction.qasm; the real break at the same sites is recorded under BC 20. No edit for BC 19.",
    },
}

REPAIRED = {
    17: {
        "files": ["qdao/qiskit/gate.py"],
        "evidence": [
            "Sandbox: `import qiskit.extensions` no longer resolves (importlib.util.find_spec('qiskit.extensions') is None in qiskit 1.0.1).",
            "Sandbox: `from qiskit.circuit.library import UnitaryGate` resolves to qiskit.circuit.library.generalized_gates.unitary.UnitaryGate.",
            "qdao/qiskit/gate.py:71-73 import changed from qiskit.extensions.unitary to qiskit.circuit.library; the parenthesized shape and pylint comment are kept.",
        ],
        "notes": "Only the import is a code break. Docstring references to qiskit.extensions remain in gate.py:66, initializer.py, state_preparation.py and utils.py; they are documentation and were not edited.",
    },
    20: {
        "files": ["example.py", "tests/qdao/engine_test.py"],
        "evidence": [
            "Sandbox: qiskit 1.0.1 has no QuantumCircuit.qasm (hasattr False); `qiskit.qasm2.dumps` is the replacement, per the BC adaptation.",
            "example.py:23 and engine_test.py:184,234,264,294,354,449,534: `circ` is the output of transpile() or random_circuit(), so the receiver is a QuantumCircuit.",
            "Edits: `circ.qasm()` -> `qasm2.dumps(circ)` at all 8 live sites; `from qiskit import qasm2` added next to the existing qiskit imports in both files. The commented-out `# ... circ.qasm()` lines are unchanged.",
        ],
        "notes": "engine_test.py lines 184 and 449 sit in skipped/diff tests and 234-534 in quafu tests outside the declared validation set; the edits are the same API migration, not weakened tests.",
    },
    83: {
        "files": ["qdao/qiskit/instruction.py"],
        "evidence": [
            "Baseline (unmodified HEAD, sandbox seq 7-9): `ModuleNotFoundError: No module named 'qiskit.qasm.exceptions'` at qdao/qiskit/instruction.py:45; this broke collection of circuit_test, manager_test and util_test.",
            "Sandbox: qiskit 1.0.1 qiskit/qasm2/export.py:254 raises QASM2ExportError with the message \"OpenQASM 2 can only condition on registers, but got ...\", the same condition the client's _qasmif raised as QasmError in 0.44.",
            "Edits: instruction.py:45 `from qiskit.qasm2 import QASM2ExportError`; instruction.py:479 `raise QASM2ExportError(...)`.",
        ],
        "notes": "The BC adaptation does not cover the exception class; the replacement was taken from the new version's source, not from memory. QASM2ExportError is a QiskitError subclass, so callers catching QiskitError still catch it.",
    },
}

MANUAL = {
    55: "Behaviour-only change: preset pass managers keep initial resets. 12 located transpile() call sites, all in tests/qdao/engine_test.py; qdao/ itself never calls transpile. Also example.py:14 calls transpile via `from qiskit import transpile`, which the locator did not resolve to qiskit.compiler.transpile (recall gap, not a located hit). No signature change to match on. Whether a result depends on the gate list (a leading reset on |0> does not change the statevector) is runtime-dependent and was not verified by a before/after comparison against 0.44. Left unedited and marked manual; the decision needs the owner.",
    56: "Behaviour-only change: preset pass managers no longer insert barriers before final measurements. Same 12 located sites as BC 55, plus the same example.py:14 gap. Whether downstream results depend on the barriers is not confirmed; a barrier does not change simulated statevectors, but no before/after check was run. Left unedited; marked manual; the decision needs the owner.",
}

entries = []
for e in report["entries"]:
    bid = e["bc_id"]
    b = bcs[bid]
    rec = {"bc_id": bid, "hit_count": e["hit_count"], "changed_files": [], "evidence": [], "notes": "", "status": None}
    if bid in REPAIRED:
        rec.update(status="repaired", changed_files=REPAIRED[bid]["files"], evidence=REPAIRED[bid]["evidence"], notes=REPAIRED[bid]["notes"])
    elif bid in UNAFFECTED:
        rec.update(status="unaffected", evidence=UNAFFECTED[bid]["evidence"], notes=UNAFFECTED[bid]["notes"])
    elif bid in MANUAL:
        rec.update(status="manual", notes=MANUAL[bid])
    elif bid in ENV:
        rec.update(status="environment_checked", evidence=["Install commands seq 1-4 and the qiskit version probe in stage2/sandbox log."], notes=ENV[bid])
    elif b["Changed_object"]["type"] == "environment":
        raise SystemExit(f"unhandled environment BC {bid}")
    elif e["hit_count"] == 0:
        note = NOT_FOUND_NOTE
        if b["Changed_object"]["type"] == "read" or b["Changed_object"]["type"] == "write":
            note += READ_WRITE_NOTE
        rec.update(status="not_found", notes=note)
    else:
        raise SystemExit(f"unhandled BC {bid} with {e['hit_count']} hits")
    entries.append(rec)

report["entries"] = entries
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": 'cd /w && python -c "import qdao.qiskit.gate"', "status": "passed", "exec_seq": 11},
        {"command": 'cd /w && python -c "import qdao.qiskit.instruction"', "status": "passed", "exec_seq": 12},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/qdao/circuit_test.py tests/qdao/manager_test.py tests/qdao/util_test.py", "status": "passed", "exec_seq": 13},
    ],
}

json.dump(report, open(REPORT, "w"), indent=2)
print("entries:", len(entries))

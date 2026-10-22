import json
import sys

REPORT = sys.argv[1]
report = json.load(open(REPORT))
bcs = json.load(open(sys.argv[2]))["breaking_changes"]
hits = {int(k): v for k, v in json.load(open(sys.argv[3]))["hits_per_bc"].items()}
names = {b["Id"]: sorted({(t.get("member") or t["fqn"].split(".")[-1]) for t in b["Changed_object"].get("targets", [])}) for b in bcs}

VALIDATION_SEQ = "exec_seq 12-14"
PROBE = "sandbox version probe: qiskit 1.0.1 at /venv/lib/python3.11/site-packages/qiskit"

repaired = {
    0: (
        ["qdao/qiskit/gate.py"],
        ["qdao/qiskit/gate.py:71-73: `from qiskit.extensions.unitary import (UnitaryGate,)` -> `from qiskit.circuit.library import (UnitaryGate,)`; the call at :93 is unchanged.",
         "Sandbox probe: `qiskit.circuit.library` exports UnitaryGate and `qiskit.extensions` is absent at 1.0.1 (the old import failed in the baseline run).",
         f"Validation {VALIDATION_SEQ}: `import qdao.qiskit.gate` passes."],
        "Adaptation from the BC applied. The docstring at gate.py:66 still names qiskit.extensions.UnitaryGate; left as is (text, not code).",
    ),
    4: (
        ["example.py", "tests/qdao/engine_test.py"],
        ["Sandbox probe: `QuantumCircuit.qasm` absent at 1.0.1; `qiskit.qasm2.dumps` present.",
         "example.py: `circ.qasm()` -> `qasm2.dumps(circ)` (new `from qiskit import qasm2`); circ is the transpile() output of a qiskit circuit.",
         "tests/qdao/engine_test.py: 7 non-comment call sites (`from_openqasm(circ.qasm())` x5, `f.write(circ.qasm())` x2) -> `qasm2.dumps(circ)`; each circ is a qiskit circuit from random_circuit/get_qiskit_circ + transpile, or the `circ` argument documented as a Qiskit circuit (engine_test.py:354 caller not traced). Commented-out lines left unchanged.",
         f"Validation {VALIDATION_SEQ}: the declared tests do not import example.py or engine_test.py; they do not exercise these edits."],
        "Unaffected-looking but changed: README.md:62 has the same `circ.qasm()` example; it is documentation, not in the locator's scope, and was not edited.",
    ),
    41: (
        ["qdao/qiskit/instruction.py"],
        ["qdao/qiskit/instruction.py:45: `from qiskit.qasm.exceptions import QasmError` -> `from qiskit.qasm2 import QASM2ExportError`.",
         "qdao/qiskit/instruction.py:479: `raise QasmError(` -> `raise QASM2ExportError(`; the message is unchanged.",
         "Source evidence: qiskit 1.0.1 qiskit/qasm2/export.py:253-254 raises `QASM2ExportError` with the same message 'OpenQASM 2 can only condition on registers'. The BC's adaptation names qiskit.qasm2 but not the exception class, so this mapping comes from that source line.",
         f"Validation {VALIDATION_SEQ}: `import qdao.qiskit.instruction` passes (the baseline failed on this import)."],
        "QasmError has no 1.0.1 equivalent; QASM2ExportError is its counterpart for this raise. No other QasmError uses in the client.",
    ),
}

unaffected = {
    76: (
        [],
        ["Locator: 0 hits for the strict `QuantumCircuit#draw` / `circuit_drawer` patterns (receivers untraced).",
         "Text grep finds `.draw()` calls only in qdao/qiskit/initializer.py:141,164,185, qdao/qiskit/state_preparation.py:473,496,517, qdao/qiskit/utils.py:67 and qdao/tools/example_circ.py:19-33; they render figures for display and compare no output."],
        "The 1.0 default style change only changes colours of rendered drawings; no client code depends on that output. No edit.",
    ),
}

env_checked = {
    82: ("qiskit-terra appears in no client manifest (text grep); the sandbox installs qiskit 1.0.1 and imports it with no ImportError.", PROBE),
    83: ("Packaging prerequisites are in the environment: Python 3.11 (sandbox image); symengine==0.11.0 and rustworkx==0.14.1 installed from the lock (new.txt) by the install commands.", "install log, seq 2"),
    84: ("No use of num_processes / QISKIT_NUM_PROCS, toqm or bip-mapper extras, or the graphviz plot_* functions in the client (text grep). psutil==5.9.8 is in the lock.", "text grep; install log"),
    85: ("No Clifford use in the client (text grep); subscript Clifford[i] cannot be matched by name.", "text grep"),
    86: ("No namespace-extension code in the client (no pkgutil/pkg_resources namespace hooks, no modules added under qiskit).", "text grep"),
    87: ("Behaviour-only release-note changes (barriers, singletons, serialization, etc.): no API name to match. Only the validation commands check them; they pass. Individual items were not checked in source.", f"{VALIDATION_SEQ}"),
    88: ("Gate-definition change (Gate.control, UGate): the client does not call .control() or read gate definitions (text grep). Validation passes.", f"{VALIDATION_SEQ}"),
}

entries = []
for i in range(len(bcs)):
    bid = bcs[i]["Id"]
    n = hits.get(bid, 0)
    if bid in repaired:
        files, ev, note = repaired[bid]
        status = "repaired"
    elif bid in unaffected:
        files, ev, note = unaffected[bid]
        status = "unaffected"
    elif bid in env_checked:
        status = "environment_checked"
        files = []
        detail, src = env_checked[bid]
        ev = [detail, src]
        note = "Environment/behaviour BC (not locatable). Checked as stated in evidence. No manifest changes (policy none)."
    else:
        status = "not_found"
        files = []
        nm = ", ".join(names[bid]) or "(none)"
        ev = [f"AST locator complete run: 0 hits for this BC's patterns (names: {nm})."]
        note = f"Text grep of the client for {nm} finds no qiskit use of this API (only client-owned identifiers or docstrings where names are generic)."
    entries.append({
        "bc_id": bid,
        "status": status,
        "hit_count": n,
        "changed_files": files,
        "evidence": ev,
        "notes": note,
    })

report["entries"] = entries
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": 'cd /w && python -c "import qdao.qiskit.gate"', "status": "passed", "exec_seq": 12},
        {"command": 'cd /w && python -c "import qdao.qiskit.instruction"', "status": "passed", "exec_seq": 13},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/qdao/circuit_test.py tests/qdao/manager_test.py tests/qdao/util_test.py", "status": "passed", "exec_seq": 14},
    ],
}
json.dump(report, open(REPORT, "w"), indent=2)
print(len(entries), "entries written")

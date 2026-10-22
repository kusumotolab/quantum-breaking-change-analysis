"""Fill the Stage-2 repair ledger with per-BC dispositions (scratch script, not client code)."""
import json
import sys

REPORT = sys.argv[1]
LOCATIONS = json.load(open(sys.argv[2]))  # AST locator hits (locations.json)
N_BCS = 95  # BC ids 0..94

report = json.load(open(REPORT))
hits = {}
for loc in LOCATIONS:
    hits[loc["pattern_id"]] = hits.get(loc["pattern_id"], 0) + 1

NOT_FOUND_NOTE = ("Locator complete run: zero hits for this BC's patterns; supplemental text scan "
                  "(scope all) had no candidate for it.")

entries = {}

def put(bc_id, status, changed_files=(), evidence=(), notes=""):
    entries[bc_id] = {
        "bc_id": bc_id,
        "status": status,
        "hit_count": hits.get(bc_id, 0),
        "changed_files": list(changed_files),
        "evidence": list(evidence),
        "notes": notes,
    }

# --- Repaired -------------------------------------------------------------
put(23, "repaired", ["src/pqca/backend.py"],
    ["stage2/locations.json: src/pqca/backend.py:22 call qiskit.execute (high)",
     "sandbox seq 6-9 (pre-repair): import of pqca.backend failed at backend.py:8 before line 22 was reached",
     "sandbox check: hasattr(qiskit, 'execute') == False at 1.3.2",
     "BC evidence: Adaptation_method (transpile + backend.run) per 0.45 note"],
    "execute() replaced with backend.run(qskt.transpile(circuit, backend), shots=1), the migration "
    "form given in the BC. Result-handling unchanged. Covered by test_aer_backend (seq 30).")

put(64, "repaired", ["src/pqca/backend.py"],
    ["stage2/locations.json: src/pqca/backend.py:8 ref qiskit.Aer (high) - default argument evaluated at import",
     "sandbox seq 6-9 (pre-repair): AttributeError: module 'qiskit' has no attribute 'Aer' at backend.py:8",
     "sandbox check: hasattr(qiskit, 'Aer') and hasattr(qiskit, 'IBMQ') == False at 1.3.2",
     "sandbox seq 28: import pqca.backend passes after repair"],
    "qiskit.Aer replaced with `from qiskit_aer import Aer` (qiskit-aer 0.15.1 installed as an extra "
    "install, see extra_install_commands). IBMQ has no client hit (grep: none). Docstring default "
    "updated to qiskit_aer.Aer. The BC's RequireInfo (IBMQ mapping) does not apply to this client.")

put(75, "repaired", ["src/pqca/update_frame.py"],
    ["stage2/supplemental-locations.json: src/pqca/update_frame.py:61 pattern 75 (Qubit.index) - "
     "AST locator missed it: q is bound by iterating circuit.data, which the locator does not trace",
     "sandbox seq 24 (pre-repair pytest): 4 failed, AttributeError: 'Qubit' object has no attribute 'index'",
     "BC evidence: Adaptation_method circuit.find_bit(qubit) per the 1.0 note",
     "sandbox seq 30 (post-repair pytest): 19 passed"],
    "q.index replaced with circuit.find_bit(q).index. This matches the BC's replacement and equals the "
    "old register index for the single-register circuits this client builds (it reads circuit.qregs[0]). "
    "A multi-register circuit would give a circuit-wide index instead; the client does not build one.")

put(57, "repaired", ["setup.cfg"],
    ["stage2/locations.json: no code hits (environment type)",
     "setup.cfg: python_requires was >=3.8; qiskit 1.3.2 requires Python >=3.9 (BC text)"],
    "python_requires raised to >=3.9 so 3.8 is no longer admitted. The 'Programming Language :: Python :: 3.8' "
    "classifier was left unchanged; it is now stale and needs a decision by the maintainer.")

# --- Environment checks (recorded, nothing to edit) ----------------------
put(56, "environment_checked", [],
    ["sandbox: /venv python 3.10.22 (image pybd-py:3.10)", "setup.cfg python_requires >=3.9 after repair"],
    "Client never declared Python 3.7 support (python_requires was >=3.8). Nothing to change.")

put(58, "environment_checked", [],
    ["sandbox: symengine==0.13.0 installed (lock); BC requires >=0.11,<0.14"],
    "Requirement satisfied in the built environment. The client does not declare symengine.")

put(59, "environment_checked", [],
    ["sandbox: rustworkx==0.16.0 installed (lock); BC requires >=0.15.0"],
    "Requirement satisfied. The client does not pin rustworkx.")

put(60, "environment_checked", [],
    ["grep (client source, tests, setup.cfg): no psutil import; only docs/requirements.txt:42 psutil==5.8.0 (docs freeze)",
     "sandbox: psutil==6.1.1 now installed as a dependency of qiskit-aer (extra install)"],
    "The client does not import psutil, so it does not need to declare it. docs/requirements.txt still pins "
    "psutil==5.8.0 in the docs build freeze; that file was not built or checked here.")

put(61, "environment_checked", [],
    ["grep / setup.cfg: no toqm or bip-mapper extras used or declared"],
    "Client uses no optional extras. Nothing to change.")

put(62, "environment_checked", [],
    ["grep (client): no plot_gate_map, plot_coupling_map, plot_error_map or plot_circuit_layout"],
    "Client does not call these functions, so Graphviz is not needed. Nothing to change.")

put(93, "environment_checked", [],
    ["sandbox: /venv created with --clear from /locks/new.txt; qiskit==1.3.2 present; no qiskit-terra in the environment",
     "setup.cfg install_requires: qiskit==1.3.2 (was qiskit==0.42)",
     "docs/requirements.txt: qiskit==1.3.2 (was qiskit==0.30.1)"],
    "The dependency declarations were updated under the update policy (setup.cfg and docs/requirements.txt). "
    "Open item: docs/requirements.txt is a docs-build freeze that still lists qiskit-terra==0.18.3, "
    "qiskit-aer==0.9.0, qiskit-aqua, qiskit-ignis and other 0.x packages; those conflict with qiskit 1.3.2. "
    "They were not changed here (outside the policy's scope) and the docs build was not run.")

put(94, "environment_checked", [],
    ["grep (client): no qiskit.* namespace package defined by the client"],
    "Client defines no namespace extension under qiskit. Nothing to change.")

# --- Unaffected (hits or text candidates reviewed, no impact) -----------
put(34, "unaffected", [],
    ["repaired backend.py:22 new call qskt.transpile(circuit, backend): no translation_method argument"],
    "The only transpile call passes no translation_method. Locator: zero hits.")

put(48, "unaffected", [],
    ["repaired backend.py:22 new call qskt.transpile(circuit, backend): no list argument"],
    "No list passed to transpile; the call applies to one circuit.")

put(87, "unaffected", [],
    ["stage2/supplemental-locations.json: backend.py:23 (transpile text hit, reviewed)",
     "tests compare measured counts/states, not transpiled circuits"],
    "Preset pass manager output changes do not affect any compared value in the client's tests.")

put(88, "unaffected", [],
    ["stage2/supplemental-locations.json: backend.py:23 (transpile text hit, reviewed)"],
    "The only transpile call applies to circuits starting in |0> with no high-level synthesis or ancillas; "
    "qubits_initially_zero default is not relevant here.")

put(2, "unaffected", [],
    ["stage2/supplemental-locations.json: docs/source/conf.py:34 'extensions' (Sphinx config list)"],
    "Text hit is Sphinx's own extensions setting, not the qiskit.extensions package.")

put(10, "unaffected", [],
    ["stage2/supplemental-locations.json: tessellation.py:14 'validation' in a docstring"],
    "Text-only hit in a docstring; no qiskit.utils import.")

put(53, "unaffected", [],
    ["stage2/supplemental-locations.json: cx/x calls on QuantumCircuit (automaton.py:93, tests), not pulse builder"],
    "Text hits are QuantumCircuit gate methods, not qiskit.pulse.builder functions.")

put(83, "unaffected", [],
    ["stage2/supplemental-locations.json: automaton.py:47 QuantumCircuit.append; update_frame.py:62 list.append"],
    "Not PassManager.append.")

put(84, "unaffected", [],
    ["stage2/supplemental-locations.json: automaton.py:47, update_frame.py:62 (see BC 83)"],
    "Not PassManager.passes.")

put(85, "unaffected", [],
    ["stage2/supplemental-locations.json: backend.py:23 backend.run(...) (Backend.run, not primitives Estimator)"],
    "Backend.run is not Estimator.run.")

# --- Not found: everything else ----------------------------------------
for bc_id in range(N_BCS):
    if bc_id not in entries:
        put(bc_id, "not_found", [], [], NOT_FOUND_NOTE)

report["entries"] = [entries[i] for i in range(N_BCS)]
report["extra_install_commands"] = [
    'uv pip install --no-deps --exclude-newer 2025-02-06T15:16:41+00:00 "qiskit-aer==0.15.1" "psutil==6.1.1"'
]
json.dump(report, open(REPORT, "w"), indent=2)
print("entries:", len(report["entries"]))

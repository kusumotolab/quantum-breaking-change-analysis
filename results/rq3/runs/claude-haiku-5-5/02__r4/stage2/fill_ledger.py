import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))

REPAIRED_QVAR = {
    "status": "repaired",
    "changed_files": ["qvar.py"],
    "evidence": [
        "stage1/bc_final_list.json Id 28 Adaptation_method: Sampler -> StatevectorSampler (names exported from qiskit.primitives at 2.1.2)",
        "sandbox: `from qiskit.primitives import Sampler` -> ImportError before the edit (test.py and import qvar both failed); after the edit both pass (seq 13, 14)",
    ],
}

UNAFFECTED_CALL = [
    "workspace/qvar.py:95,143 transpile(qc, backend) passes only the circuit and backend: no removed argument, no coupling_map with backend",
    "workspace/qvar_old_vs_new.py:92,99,148,155 and test_real.py / qvar_old_vs_new_old.py / prova.py transpile(qc, backend) calls: same form",
]

entries = {}


def put(bc_ids, status, notes, evidence=None, changed=None):
    for bc in bc_ids:
        entries[bc] = {
            "status": status,
            "changed_files": list(changed or []),
            "evidence": list(evidence or []),
            "notes": notes,
        }


# BC 28: V1 primitives. Affected only in qvar.py; the AE/FAE sampler and its import.
put(
    [28],
    "repaired",
    "qvar.py: import and the AE and FAE sampler constructions now use StatevectorSampler; the set_options(backend=...) calls are removed because StatevectorSampler has no such option. "
    "The STATEVECTOR/SHOTS paths and the QVAR signature are unchanged. Not changed: test_real.py and qvar_old_vs_new_old.py use qiskit_ibm_runtime.Sampler (which resolves to SamplerV2 in the sandbox), not qiskit.primitives, so BC 28 does not apply to them. "
    "Caveat: the V1 reference Sampler computed exact probabilities; StatevectorSampler defaults to shot sampling (default_shots), so FAE/AE values may carry sampling noise that the old path did not. Validation runs but does not measure this.",
    evidence=REPAIRED_QVAR["evidence"],
    changed=["qvar.py"],
)

# BC 7: GenericBackendV2 pulse args. Affected in test_old_vs_new.py (4 calls).
put(
    [7],
    "repaired",
    "test_old_vs_new.py:206,208,210,212: calibrate_instructions=None removed from four GenericBackendV2(...) calls. The 1.2.4 default was None, so dropping it keeps the pre-upgrade behaviour. "
    "The pulse_channels argument is not used anywhere in the client. prova.py and qvar_old_vs_new_old.py GenericBackendV2 calls pass no pulse argument: unaffected. "
    "test_old_vs_new.py is not in the declared validation commands: it was parse-checked in the sandbox (seq 15) and GenericBackendV2 import confirmed (seq 16), but not executed.",
    evidence=[
        "stage1/bc_final_list.json Id 7: drop calibrate_instructions and pulse_channels keyword arguments",
        "sandbox seq 15: ast.parse of test_old_vs_new.py ok; seq 16: GenericBackendV2 imports from qiskit.providers.fake_provider at 2.1.2",
    ],
    changed=["test_old_vs_new.py"],
)

# Transpile-argument BCs: hits are real calls, none uses a removed argument.
put(
    [8, 11, 57],
    "unaffected",
    "All transpile calls are transpile(circuit, backend) with no backend_properties, instruction_durations, timing_constraints, inst_map or basis_gates/coupling_map combinations. "
    "Sites: qvar.py:95,143; qvar_old_vs_new.py:92,99,148,155; test_real.py and qvar_old_vs_new_old.py transpile(qc, backend) sites; prova.py:36.",
    evidence=UNAFFECTED_CALL,
)

put(
    [44],
    "unaffected",
    "The new qubits_initially_zero=True default assumes the circuit inputs start in |0>. Every circuit the client transpiles is built on |0>-initialized registers and prepares its state with a StatePreparation gate, so the default matches the client's assumption. "
    "Sites: qvar.py:95,143 and the StatePreparation constructions at qvar.py:67, prova.py:73,132, qvar_old_vs_new.py:58,122, test_real.py:60,202, qvar_old_vs_new_old.py:81,227.",
    evidence=UNAFFECTED_CALL,
)

# Star-import hits: the wildcard import reaches the name but the client never references it.
STAR_UNAFFECTED = (
    "Hit comes only from a wildcard import (from qiskit import *, from qiskit.circuit import *, from qiskit.providers.fake_provider import *, or from qiskit.primitives/...); "
    "grep over every .py file in the client finds no reference to the removed name, so no code path is affected."
)
put(
    [0, 1, 2, 3, 4, 14, 15, 16, 17, 18, 19, 20, 25, 26, 29, 31, 32, 33, 35, 53],
    "unaffected",
    STAR_UNAFFECTED
    + " BC 4: fake_provider star imports in test.py, test_old_vs_new.py, test_real.py, qvar_old_vs_new_old.py and prova.py; GenericBackendV2 (still exported at 2.1.2) is the only fake used. "
    + "BC 53: BackendSamplerV2 is not referenced.",
    evidence=["ast_context and grep over workspace/*.py: no reference to the removed name"],
)

# Zero hits in the complete locator run and the supplemental grep.
NOT_FOUND = [5, 6, 9, 10, 12, 13, 21, 22, 23, 24, 27, 30, 34, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47, 48, 49, 50, 51, 52, 54, 55, 56]
put(
    NOT_FOUND,
    "not_found",
    "The AST locator and the supplemental grep both returned no candidate for this BC's patterns in the client (complete run; the supplemental scan covered the star-import files).",
    evidence=["stage2/locate-run.json hits_per_bc = 0", "stage2/supplemental-run.json: no candidate for this BC"],
)

# Environment / config BCs.
put(
    [58],
    "environment_checked",
    "Qiskit 2.1.2 requires Python >= 3.9. The sandbox runs Python 3.12.15, so the environment meets it.",
    evidence=["sandbox version probe: python 3.12.15, qiskit 2.1.2"],
)
put(
    [59],
    "environment_checked",
    "32-bit platform support is not relevant: the sandbox runs a 64-bit Linux container and the new environment installed qiskit 2.1.2 from the locked set without a build step.",
    evidence=["sandbox version probe: python 3.12.15, qiskit 2.1.2"],
)
put(
    [60],
    "environment_checked",
    "The client does not import sympy and requirements.txt does not declare it, so removing the hard requirement changes nothing for this client.",
    evidence=["grep over workspace/*.py: no sympy import"],
)
put(
    [61],
    "environment_checked",
    "The client does not import dateutil directly. pandas still brings python-dateutil into the environment (2.9.0.post0), so the client's pandas import is unaffected.",
    evidence=["grep over workspace/*.py: no dateutil import", "sandbox: python-dateutil 2.9.0.post0 installed"],
)
put(
    [62],
    "environment_checked",
    "The client does not import symengine and requirements.txt does not declare it, so removing the dependency changes nothing for this client.",
    evidence=["grep over workspace/*.py: no symengine import"],
)

missing = [e["bc_id"] for e in r["entries"] if e["bc_id"] not in entries]
if missing:
    raise SystemExit(f"no disposition for BCs {missing}")

for e in r["entries"]:
    d = entries[e["bc_id"]]
    e["status"] = d["status"]
    e["changed_files"] = d["changed_files"]
    e["evidence"] = d["evidence"]
    e["notes"] = d["notes"]

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python /w/test.py", "status": "passed", "exec_seq": 13},
        {"command": 'cd /w && python -c "import qvar"', "status": "passed", "exec_seq": 14},
    ],
}

json.dump(r, open(REPORT, "w"), indent=2)
print("entries:", len(r["entries"]))
from collections import Counter
print(Counter(e["status"] for e in r["entries"]))

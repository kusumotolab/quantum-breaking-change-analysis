import json
import sys

report_path = sys.argv[1]
rep = json.load(open(report_path))

SCRATCH = ["prova.py", "qvar_old_vs_new.py", "qvar_old_vs_new_old.py", "test_real.py"]

star_only = {
    0: "BackendV1 / BackendV2Converter: only low-confidence star-import lines (qvar.py `from qiskit import *`-style imports); no client file references either name.",
    1: "qiskit.providers.models: only low-confidence star-import lines; no client file references the package.",
    2: "Provider / ProviderV1: only low-confidence star-import lines; no client file references them.",
    3: "convert_to_target: only low-confidence star-import lines; not referenced in the client.",
    4: "Fake backends: test.py and prova.py star-import qiskit.providers.fake_provider, but no Fake* name from it is used (test.py) or the one Fake* name used (prova.py:259 FakeManilaV2) comes from qiskit_ibm_runtime.fake_provider, a separate package.",
    6: "BaseEstimator / BaseSampler: no client file imports these aliases (only qvar.py imports from qiskit.primitives, and it imports StatevectorSampler after repair).",
    7: "init_circuit / init_observable / final_measurement_mapping: only low-confidence star-import lines; not referenced.",
    8: "StochasticSwap: only low-confidence star-import lines; not referenced.",
    10: "CXCancellation: only low-confidence star-import lines; not referenced.",
    11: "ASAPSchedule and related scheduling passes: only low-confidence star-import lines; not referenced.",
    12: "ConvertConditionsToIfOps: only low-confidence star-import lines; not referenced.",
    13: "Pulse calibration passes: only low-confidence star-import lines; not referenced.",
    14: "qiskit.pulse: only low-confidence star-import lines; no pulse use in the client.",
    15: "compiler.schedule / sequence: only low-confidence star-import lines; not referenced.",
    36: "qiskit.qobj: only low-confidence star-import lines; not referenced.",
    39: "deprecate_function / deprecate_arguments: only low-confidence star-import lines; not referenced.",
    41: "qiskit.circuit.add_control: only low-confidence star-import lines (qvar.py:3 `from qiskit.circuit import *`); add_control not used.",
    42: "qiskit.circuit.classicalfunction: only low-confidence star-import lines; not used.",
    44: "qiskit.result.mitigation: only low-confidence star-import lines; not used.",
    56: "PauliEvolutionGate / library names: only low-confidence star-import lines (`from qiskit.circuit.library import *`); not used.",
    57: "HalfAdderGate: only low-confidence star-import lines; not used.",
    58: "excitation_preserving: only low-confidence star-import lines; not used.",
    62: "SabreSwap: only low-confidence star-import lines; not used in the client.",
}

unaffected_custom = {
    9: "routing_method=\"stochastic\" is the BC's trigger. The 24 supplemental hits are text matches on transpile( lines with the filter not evaluated; none of the client's transpile calls passes routing_method.",
    21: "No client transpile call passes inst_map, backend_properties, instruction_durations or timing_constraints. Calls take the backend as the second positional argument, which is before the position that shifts.",
    28: "Every circuit transpiled in the client is built from fresh QuantumRegisters and begins with StatePreparation, so all qubits start in |0> and the new default (qubits_initially_zero=True) matches the real state. Not a break; no edit. Checked by reading qvar.py, prova.py, test_real.py and qvar_old_vs_new_old.py construction code.",
    50: "Supplemental hits are text matches on transpile( lines; none of the client's transpile calls passes basis_gates.",
    51: "Client transpile calls pass backend and never coupling_map or basis_gates, so the new warning and ValueError conditions are not met.",
}

env_notes = {
    63: "Environment: client runs in the sandbox image pybd-py:3.12 on linux; no i686 or 32-bit Windows target is declared (requirements.txt header says osx-arm64). Nothing to change.",
    64: "Environment: the declared install commands completed in the sandbox with no source build reported, so the Rust minimum does not bite here. Nothing to change.",
    65: "Environment: the sandbox interpreter is Python 3.12.15 and the install succeeded. The client declares no python_requires.",
    66: "Environment: the client has no direct import of dateutil (no matches in the client). pandas still brings python-dateutil into the new env. No change.",
    67: "Environment: the client does not import symengine and the new environment does not install it. No change.",
    68: "Environment: the client does not use ParameterExpression.sympify or import sympy, and sympy is not in the new environment. No change.",
    69: "Environment: the client does not use qpy, so the qpy-compat extra is not needed. No change.",
}

not_found_ids = [16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 29, 30, 31, 32, 33, 34, 35, 37, 38, 40, 43,
                 45, 46, 47, 48, 49, 52, 53, 54, 55, 59, 60, 61]

ledger = {}
for i in star_only:
    ledger[i] = ("unaffected", [], [
        "AST locator (complete run): low-confidence hits only, all on star-import lines." ],
        star_only[i])
for i, note in unaffected_custom.items():
    ledger[i] = ("unaffected", [], [], note)

ledger[5] = (
    "repaired",
    ["qvar.py"],
    [
        "releasenotes/notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml: Sampler -> StatevectorSampler",
        "2.1.2 qiskit.primitives exports StatevectorSampler(*, default_shots, seed); it has no set_options() and no backend argument",
        "qiskit-algorithms 0.4.0 AmplitudeEstimation / FasterAmplitudeEstimation accept sampler: BaseSamplerV2",
    ],
    "Repaired at the three affected sites in qvar.py: the import (line 15), the AE branch (line 103) and the FAE branch (line 122). "
    "Each Sampler() became StatevectorSampler() and the set_options(backend=backend) line was removed, since the V2 sampler has no such call. "
    "Behaviour: the 1.2.4 reference Sampler computed exact probabilities; StatevectorSampler samples shots (default_shots=1024), so AE/FAE estimates are noisier. "
    "The test drivers print MSE and have no tolerance assertion, so this is not hidden by validation. "
    "The backend argument is no longer used in the AE/FAE branches; the 1.2.4 reference Sampler ignored the backend option too (not re-checked against the 1.2.4 source in this run). "
    "Other Sampler hits are different classes: qvar_old_vs_new_old.py, test_real.py and prova.py import Sampler/SamplerV2 from qiskit_ibm_runtime (text hits, not qiskit.primitives), so they are not this BC. "
    "The qiskit pin in requirements.txt was moved to 2.1.2 under the update policy."
)

ledger[27] = (
    "repaired",
    ["qvar.py", "prova.py", "qvar_old_vs_new.py", "qvar_old_vs_new_old.py", "test_real.py"],
    [
        "releasenotes/notes/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml",
        "2.1.2 qiskit/compiler/transpiler.py: config.get('transpile_optimization_level', 2)",
    ],
    "Every transpile(qc, backend) call in the client now passes optimization_level=1, which keeps the 1.2.4 default. "
    "Counts-only sites (qvar.py SHOTS branch, qvar_old_vs_new_old.py and test_real.py qc_t counts sites) got optimization_level=1 only, since counts come from measured clbits and do not depend on layout. "
    "Sites that read a statevector or density matrix by qubit index (qvar.py STATEVECTOR branch, prova.py, qvar_old_vs_new.py, qvar_old_vs_new_old.py and test_real.py save_* sites) also got layout_method=\"trivial\", because the code reads qubit order from the transpiled circuit. "
    "Commented-out transpile calls were left as they were. The trivial-layout assumption for the 1.2.4 level-1 path is taken from the BC's note and was not re-checked against the 1.2.4 source."
)

ledger[28] = None  # set by unaffected_custom above

for i in not_found_ids:
    ledger[i] = ("not_found", [], [], "AST locator (complete run) found no candidates for this BC's pattern(s), and the supplemental grep found none. The client does not use the named API.")

for i in range(63, 70):
    ledger[i] = ("environment_checked", [], [], env_notes[i])

# BC 28 needs its entry from unaffected_custom
ledger[28] = ("unaffected", [], [], unaffected_custom[28])

seen = set()
for e in rep["entries"]:
    i = e["bc_id"]
    status, files, evidence, notes = ledger[i]
    e["status"] = status
    e["changed_files"] = files
    e["evidence"] = evidence
    e["notes"] = notes
    seen.add(i)
missing = [e["bc_id"] for e in rep["entries"] if e["bc_id"] not in seen]
assert not missing, missing
assert len(seen) == 70

rep["extra_install_commands"] = []
rep["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python /w/test.py", "status": "passed", "exec_seq": 16},
        {"command": "cd /w && python -c \"import qvar\"", "status": "passed", "exec_seq": 17},
    ],
}

json.dump(rep, open(report_path, "w"), indent=2)
print("ledger written:", report_path)

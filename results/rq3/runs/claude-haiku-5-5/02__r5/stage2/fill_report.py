import json, sys

path = sys.argv[1]
r = json.load(open(path))

NOSTAR = ("Star-import hit only: no name from this BC is referenced in any client file "
          "(grep over all *.py in the workspace).")
ABSENT = "Locator hit count 0 and grep finds no reference to these names in any client file."

D = {}
def put(ids, status, notes, evidence=(), changed=()):
    for i in ids:
        D[i] = (status, list(changed), list(evidence), notes)

# --- repaired -------------------------------------------------------------
put([20], "repaired",
    "qvar.py: `from qiskit.primitives import Sampler` and the two `Sampler()` + "
    "`set_options(backend=backend)` pairs (AE and FAE) now use `StatevectorSampler()`. "
    "BackendSamplerV2(backend=...) was tried first and rejected: qiskit-algorithms 0.4.0 "
    "and BackendSamplerV2 do not transpile, so the StatePreparation circuit reached Aer untranspiled "
    "(AerError 'unknown instruction: state_preparation', seq 8). "
    "ASSUMPTION NOT VERIFIED HERE: the original V1 reference Sampler ignored `set_options(backend=...)` "
    "and simulated exactly; StatevectorSampler matches that. I could not check the 1.2.4 source in this "
    "environment, so if the 1.2.4 Sampler did use the backend, the AE/FAE path differs. "
    "test_real.py and qvar_old_vs_new_old.py use `Sampler` from qiskit_ibm_runtime, not qiskit.primitives: "
    "unaffected by this BC and left unchanged.",
    evidence=["sandbox seq 5: ImportError cannot import name 'Sampler' from 'qiskit.primitives' (qvar.py:15)",
              "sandbox seq 8: AerError unknown instruction state_preparation after BackendSamplerV2 change",
              "qiskit-algorithms 0.4.0 FasterAmplitudeEstimation/AmplitudeEstimation take sampler: BaseSamplerV2 "
              "and transpile only if transpiler is given (fae.py:180)",
              "sandbox seq 24 and 25: validation passed on final tree"],
    changed=["qvar.py"])

put([8], "repaired",
    "test_old_vs_new.py:206-212: removed `calibrate_instructions = None` from four live "
    "GenericBackendV2(...) calls (lines 199-204 are a string literal and are unchanged). GenericBackendV2 in "
    "2.1.2 has no calibrate_instructions parameter (signature checked in the sandbox). The removed argument "
    "was None, the 1.2.4 default, so the call is equivalent. NOT EXECUTED: test_old_vs_new.py is outside the "
    "declared validation commands; only ast.parse was run on it.",
    evidence=["sandbox probe: GenericBackendV2.__init__ has no calibrate_instructions (2.1.2)",
              "sandbox parse check of test_old_vs_new.py: parse ok (seq 23)"],
    changed=["test_old_vs_new.py"])

# --- environment ----------------------------------------------------------
put([72], "environment_checked",
    "Python requirement >=3.9 at 2.1.2. Sandbox runs Python 3.12.15.",
    evidence=["sandbox.py version: python 3.12.15"])
put([73], "environment_checked",
    "No 32-bit platform is involved: the sandbox image is x86_64.",
    evidence=["sandbox exec 'uname -m': x86_64"])
put([74], "environment_checked",
    "Rust >= 1.79 matters only when building from source. The install used the prebuilt wheel: "
    "the installed qiskit ships _accelerate.abi3.so. The client has no build step.",
    evidence=["sandbox exec: /venv .../qiskit/_accelerate.abi3.so present"])
put([75], "environment_checked",
    "sympy is absent from the new environment, and no client file imports sympy or symengine (grep).",
    evidence=["sandbox exec: sympy not installed", "grep: no sympy/symengine references in client"])

# --- unaffected: no reference in client, or star-import-only hits ----------
put([0, 3, 4, 5, 6, 9, 10, 11, 13, 14, 18, 21, 22, 23, 24, 25, 26, 27, 28, 43, 44, 45, 46, 53, 54, 68, 77, 78],
    "unaffected", NOSTAR + " Validated files and test_real/prova import lines resolve (BC 76).")
put([15],
    "unaffected",
    "The V1 fake classes (FakeBackend, FakeQasmBackend, ...) are not referenced. prova.py uses FakeManilaV2 "
    "and FakeMelbourneV2, which do not resolve from qiskit.providers.fake_provider in 2.1.2 but do resolve through "
    "the qiskit_ibm_runtime.fake_provider star import that prova.py also has (checked in the sandbox). "
    "That is not one of the 79 BCs; see the final report.",
    evidence=["sandbox: FakeManilaV2 not in qiskit.providers.fake_provider; resolves via qiskit_ibm_runtime.fake_provider"])
put([19],
    "unaffected",
    "Every backend passed to transpile is BackendV2: AerSimulator(), AerSimulator.from_backend(GenericBackendV2 ...), "
    "and IBM runtime backends in the non-validated scripts. No V1 object is passed.")
put([29, 30, 31, 32, 33, 70, 71],
    "unaffected",
    "No client call passes routing_method, inst_map, backend_properties, instruction_durations, timing_constraints, "
    "coupling_map or basis_gates to transpile. Every call is transpile(qc, backend).",
    evidence=["grep for these keyword names over all *.py: no matches"])
put([40],
    "unaffected",
    "transpile(qc, backend) in qvar.py (lines 95 and 143) acts on circuits built from fresh registers, so the qubits "
    "start in |0>. The new default qubits_initially_zero=True is correct for them. No change needed.")
put([55],
    "unaffected",
    "Client uses the method form U.mcry(...) (test.py:70, test.py validated). The removed module-level "
    "function form is not used.",
    evidence=["sandbox seq 24: test.py passes, including U.mcry"])
put([67],
    "not_found",
    "No property_set keyword is passed to any run() call (grep). The locator's text hit is an unrelated 'run(' match.")
put([76],
    "unaffected",
    "Every qiskit / qiskit_algorithms / qiskit_aer / qiskit_ibm_runtime import line in the client was executed "
    "in the sandbox and resolves in 2.1.2 (except the FakeManilaV2 case in BC 15, which resolves through the IBM "
    "star import). The locator's text hits are matches on those import lines.",
    evidence=["sandbox import check: 25 of 26 statements OK; FakeManilaV2 line is the one failure, resolved via ibm star import"])

# --- not_found: API absent from the client ------------------------------
put([1, 2, 7, 12, 16, 17, 34, 35, 36, 37, 38, 39, 41, 42, 47, 48, 49, 50, 51, 52, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 69],
    "not_found", ABSENT)

missing = sorted(set(range(79)) - set(D))
assert not missing, f"undispositioned BCs: {missing}"

for e in r["entries"]:
    status, changed, evidence, notes = D[e["bc_id"]]
    e["status"] = status
    e["changed_files"] = changed
    e["evidence"] = evidence
    e["notes"] = notes

r["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python /w/test.py", "status": "passed", "exec_seq": 24},
        {"command": "cd /w && python -c \"import qvar\"", "status": "passed", "exec_seq": 25},
    ],
}
json.dump(r, open(path, "w"), indent=2)
from collections import Counter
print(Counter(e["status"] for e in r["entries"]), len(r["entries"]))

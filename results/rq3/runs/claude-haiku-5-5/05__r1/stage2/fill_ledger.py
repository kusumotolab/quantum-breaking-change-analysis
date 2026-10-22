import json
import sys

report_path = sys.argv[1]
r = json.load(open(report_path))

VQE = "src/algorithms/VQE/VQE.py"
FACT = "src/problems/factorization.py"
MANIFESTS = ["pyproject.toml", "requirements.txt", "requirements-core.txt", "requirements-lock.txt"]
TRANSPILE_SITES = "all transpile() calls in .py and .ipynb (locator + supplemental scan)"

NOT_FOUND = "grep of src (.py and notebooks) and supplemental scan over every file: no reference"

D = {}


def put(bc, status, files=(), evidence=(), notes=""):
    D[bc] = dict(status=status, changed_files=list(files), evidence=list(evidence), notes=notes)


put(0, "not_found", evidence=[NOT_FOUND], notes="No qiskit.pulse, pulse_drawer or pulse calibration use in the client.")
put(1, "not_found", evidence=[NOT_FOUND],
    notes="BackendV1 / qiskit.providers.models not used. The supplemental text hit in src/sat_to_qubo.py:3 is a URL path segment (.../sat/models/...), not an import.")
put(2, "manual", evidence=["src/tests/tests.py:751-754 (test_def): qobj = assemble(...); qobj.to_dict()"],
    notes="Qobj is removed in 2.x with no replacement in the BC. test_def is the only use and is not in the declared validation commands. "
          "It fails under 2.5.0 at the assemble import (ImportError, confirmed in sandbox). Not rewritten: a rewrite that drops the Qobj step would weaken the test. Needs a decision on what the test should check.")
put(3, "manual", evidence=["src/tests/tests.py:741 'from qiskit import assemble' and :751 'assemble(transpiled_qc, backend)'",
                           "sandbox: 'from qiskit import assemble' -> ImportError on qiskit 2.5.0"],
    notes="Same site as BC 2. The locator missed it because the BC target list has qiskit.compiler.assemble but not the top-level qiskit.assemble alias; the supplemental text scan found it. No migration in the BC; left for a decision, not edited.")
put(4, "not_found", evidence=[NOT_FOUND],
    notes="qiskit.compiler.schedule / sequence not used; the text hits are the word 'sequence' in src/problems/tsp.py and a notebook output.")
put(5, "not_found", evidence=[NOT_FOUND],
    notes="qiskit.result.mitigation and its mitigators are not used. The only 'mitigation' hit is a comment in recommender_engine.py:1050.")
put(6, "manual", files=[VQE, FACT],
    evidence=[
        "locator: src/algorithms/VQE/VQE.py:3 import, :25 default arg Estimator()",
        "locator: src/problems/factorization.py:16 import (name never used in the file)",
        "locator: src/algorithms/GAS/Grover_Adaptive_Search.ipynb cell 0 line 7 import, cell 5 line 118 GroverOptimizer(..., sampler=Sampler())",
        "sandbox before repair: 'import VQE' -> ImportError: cannot import name 'Estimator' from 'qiskit.primitives'",
        "qiskit 2.5.0 source: StatevectorEstimator.run(pubs, *, precision=None); precision is the stddev of the sampled value (rng.normal(ev, precision))",
    ],
    notes="Repaired: VQE.py imports StatevectorEstimator and cost_func_vqe runs a V2 pub [(circuit, hamiltonian, theta)] with precision=1/sqrt(1000) and reads .data.evs. "
          "The shots->precision mapping is my derivation (standard error of a sampled expectation), not an upstream migration note; review it. "
          "factorization.py imports StatevectorSampler instead (the BC's mapping; the name is unused in the file). "
          "Verified in sandbox: import VQE passes; cost_func_vqe returns a value near 1.0 at theta=0 on TwoLocal with ZZ (precision noise included); factorization imports. "
          "NOT repaired: the GAS notebook GroverOptimizer(sampler=Sampler()). qiskit_optimization is not installed in the environment and GitHub access is refused in Stage 2, so whether it accepts a V2 sampler could not be verified. Left as manual.")
put(7, "not_found", evidence=[NOT_FOUND], notes="qiskit.primitives.utils init_circuit / init_observable / final_measurement_mapping not used.")
put(8, "not_found", evidence=[NOT_FOUND], notes="qiskit.circuit.add_control not used.")
put(9, "not_found", evidence=[NOT_FOUND], notes="qiskit.circuit.classicalfunction / classical_function / BooleanExpression not used.")
put(10, "unaffected", evidence=["src/circuits_library.py:8 and src/problems/factorization.py:13 import PhaseOracle; no PhaseOracle( call and no synthesizer= or expression= use in the client"],
    notes="Import-only; the changed constructor is never called, so no call site is affected.")
put(11, "unaffected", evidence=[TRANSPILE_SITES,
                                "grep: inst_map, backend_properties, instruction_durations, timing_constraints appear nowhere in client code (only in notebook output text)",
                                "every transpile call takes at most 2 positionals (circuit, backend) plus seed_transpiler / layout_method / routing_method='sabre' / optimization_level / backend="],
    notes="The locator hits (QAOA, VQE, grover, problems, recommender, tests, c2q-dataset, notebooks) all pass only supported arguments. Nothing to change.")
put(12, "not_found", evidence=[NOT_FOUND], notes="generate_preset_pass_manager is not called with the removed arguments; the only transpile-related call is transpile().")
put(13, "not_found", evidence=[NOT_FOUND], notes="generate_routing_passmanager not used.")
put(14, "not_found", evidence=[NOT_FOUND], notes="generate_routing_passmanager not used.")
put(15, "not_found", evidence=[NOT_FOUND], notes="DenseLayout, VF2Layout, VF2PostLayout and UnitarySynthesis are not used.")
put(16, "not_found", evidence=[NOT_FOUND], notes="Target.from_configuration not used.")
put(17, "not_found", evidence=[NOT_FOUND], notes="Target calibration APIs (has_calibration, get_calibration, instruction_schedule_map) not used.")
put(18, "not_found", evidence=[NOT_FOUND], notes="QuantumCircuit.calibrations / has_calibration_for not used.")
put(19, "not_found", evidence=[NOT_FOUND], notes="QuantumCircuit internal helpers (cast, qbit_argument_conversion, ...) not used.")
put(20, "not_found", evidence=[NOT_FOUND], notes="Instruction.c_if not used.")
put(21, "not_found", evidence=[NOT_FOUND], notes="Instruction.condition_bits and Instruction.assemble not used; 'assemble' appears only in tests.py test_def (BC 3).")
put(22, "unaffected", evidence=["src/recommender/recommender_engine.py:391 and :405: .duration read on sxlist/ecrlist items, which come from ibm_device.target['sx'|'ecr'].items() (InstructionProperties, not circuit Instruction)"],
    notes="The BC removes Instruction.duration on circuit instructions. Target InstructionProperties.duration is unaffected.")
put(23, "not_found", evidence=[NOT_FOUND], notes="DAGNode.sort_key not used.")
put(24, "unaffected", evidence=["src/recommender/recommender_engine.py:474 ibm_device.configuration(); ibm_device comes from ibm_service.backend(device), not BasicSimulator"],
    notes="BasicSimulator.configuration / run_experiment are not used; the IBM device object is outside this BC.")
put(25, "not_found", evidence=[NOT_FOUND], notes="BackendV2 pulse-channel members (drive_channel, measure_channel, ...) not used.")
put(26, "not_found", evidence=[NOT_FOUND],
    notes="qiskit.providers.Provider / ProviderV1 not imported. 'Provider' hits are comments and IonQProvider; GenericBackendV2 (kept in 2.5.0) is imported from qiskit.providers.fake_provider.")
put(27, "not_found", evidence=[NOT_FOUND],
    notes="The removed V1 fake backends (FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q) are not used. GenericBackendV2 is still present and is imported in recommender_engine.py and the unit test.")
put(28, "not_found", evidence=[NOT_FOUND], notes="qiskit.result.Result is not constructed in the client.")
put(29, "not_found", evidence=[NOT_FOUND], notes="No class in the client subclasses Bit or Register.")
put(30, "not_found", evidence=[NOT_FOUND], notes="measure_active not used.")
put(31, "not_found", evidence=[NOT_FOUND], notes="PadDelay and PadDynamicalDecoupling not used.")
put(32, "not_found", evidence=[NOT_FOUND], notes="ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures not used.")
put(33, "not_found", evidence=[NOT_FOUND], notes="StochasticSwap not used.")
put(34, "unaffected", evidence=[TRANSPILE_SITES, "every routing_method value in the client is 'sabre' or absent; no 'stochastic' anywhere"],
    notes="Same call sites as BC 11. Nothing to change.")
put(35, "not_found", evidence=[NOT_FOUND], notes="CXCancellation not used.")
put(36, "not_found", evidence=[NOT_FOUND], notes="Pulse-related transpiler passes and ConvertConditionsToIfOps not used.")
put(37, "not_found", evidence=[NOT_FOUND], notes="No Gate.control(...) calls in the client.")
put(38, "not_found", evidence=[NOT_FOUND], notes="UnitaryGate not used.")
put(39, "not_found", evidence=[NOT_FOUND], notes="qs_decomposition not used.")
put(40, "not_found", evidence=[NOT_FOUND], notes="VF2Layout / VF2PostLayout not used.")
put(41, "not_found", evidence=[NOT_FOUND],
    notes="qiskit.qpy not used. The 'dump' hits are json.dump / pickle.dump.")
put(42, "not_found", evidence=[NOT_FOUND], notes="HalfAdderGate and ModularAdderGate not used.")
put(43, "not_found", evidence=[NOT_FOUND], notes="No PassManagerStagePlugin subclass.")
put(44, "environment_checked", evidence=["pyproject.toml:10 requires-python = \">=3.12,<3.14\"", "sandbox python 3.12.15"],
    notes="The client already excludes Python 3.9. Nothing to change.")
put(45, "environment_checked", files=["pyproject.toml", "requirements.txt", "requirements-core.txt", "requirements-lock.txt"],
    evidence=["sandbox: numpy 2.4.6 (>= 2.0) installed from /locks/new.txt"],
    notes="Dependency declarations: the policy-required change is qiskit==1.4.3 -> qiskit==2.5.0 in the 4 declarations preflight found. "
          "NOT changed (outside the qiskit declaration the policy requires): pyproject.toml:16 and requirements.txt:127 / requirements-core.txt:1 / requirements-lock.txt:127 pin numpy==1.26.4 for Python < 3.13. "
          "That pin cannot coexist with qiskit 2.5.0 (numpy >= 2.0) on Python 3.12. Decision needed from the user. "
          "requirements-lock.txt is a hand-kept pinned list, not a tool-generated lock; only the qiskit line was changed, the other pins there (qiskit-aer==0.16.0, etc.) were not regenerated.")
put(46, "environment_checked", evidence=["grep: no symengine use in the client", "sandbox sympy 1.14.0 and python-dateutil installed"],
    notes="sympy, symengine and python-dateutil are no longer hard requirements. The client imports none of symengine; nothing to change.")
put(47, "environment_checked", evidence=["sandbox: 64-bit x86_64 (struct 64, platform x86_64)"],
    notes="32-bit platforms no longer supported. The validated environment is 64-bit x86_64; nothing to change for it.")
put(48, "environment_checked", evidence=["not exercised here: validation runs in a Linux x86_64 container"],
    notes="macOS x86_64 tier downgrade concerns the upstream support tier only; no client change, and it is not checked in this sandbox.")
put(49, "environment_checked", evidence=["sandbox: ldd (Debian GLIBC 2.36)", "qiskit 2.5.0 wheels installed without a source build"],
    notes="glibc >= 2.28 is satisfied by the sandbox image. Machines with older glibc would need checking.")
put(50, "environment_checked", evidence=["install commands use prebuilt wheels (/locks/new.txt, /tools/wheelhouse); c2q-framework built from /w with setuptools"],
    notes="No Rust toolchain is needed because qiskit is not built from source here. Nothing to change.")

assert set(D) == {e["bc_id"] for e in r["entries"]}, "BC id mismatch"
for e in r["entries"]:
    e.update(D[e["bc_id"]])

r["extra_install_commands"] = []
r["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w/src/algorithms/VQE && python -c \"import VQE\"", "status": "passed", "exec_seq": 20},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= src/tests/unit/test_optional_dependency_fallbacks.py src/tests/unit/test_recommender_metadata_fallback.py",
         "status": "passed", "exec_seq": 21},
    ],
}
json.dump(r, open(report_path, "w"), indent=2)
print("entries:", len(r["entries"]))

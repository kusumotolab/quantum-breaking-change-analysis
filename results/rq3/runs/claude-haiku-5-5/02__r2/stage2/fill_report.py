import json
import sys

report_path = sys.argv[1]
report = json.load(open(report_path))

NOT_USED = "Removed name not used in client code: grep -rn over the workspace finds no reference; the locator and grep hits are star-import or import-level matches only."
NOT_FOUND = "No AST locator hit and no supplemental text candidate in any client file."

repaired = {
    4: {
        "changed_files": ["qvar.py"],
        "evidence": [
            "stage1/bc_final_list.json BC 4 (class_removal, Sampler V1 removed; V2 replacement StatevectorSampler bound at 2.1.2)",
            "qvar.py:15 'from qiskit.primitives import Sampler' (AST high-confidence import hit) -> failed at import in the new env",
            "sandbox: qiskit 2.1.2 has no qiskit.primitives.Sampler; qiskit.primitives.StatevectorSampler present",
            "sandbox: qiskit_algorithms 0.4.0 FasterAmplitudeEstimation/AmplitudeEstimation take sampler: BaseSamplerV2",
            "sandbox: BackendSamplerV2 variant tried first and rejected: it does not transpile (AerError 'state_preparation'), and FAE's Grover operator 'Q' also needs a transpiler; not pursued (see notes)",
            "validation seq 19 (test.py) and seq 20 (import qvar) passed after the edit",
        ],
        "notes": (
            "qvar.py: import changed to StatevectorSampler; the AE and FAE branches construct StatevectorSampler() and no longer call set_options(backend=...) (no V2 equivalent). "
            "Behaviour change, not verified against 1.2.4 source (not available offline): the 'backend' argument no longer selects where AE/FAE sampling runs; "
            "StatevectorSampler simulates the state directly, and its sampling is shot-based (default_shots) rather than the old reference-sampler results. "
            "The SHOTS and STATEVECTOR paths still use 'backend' as before. "
            "Test-file hits for 'Sampler' in test_real.py and qvar_old_vs_new_old.py are 'from qiskit_ibm_runtime import Sampler' (a different API), so they are unaffected and were not edited."
        ),
    },
    66: {
        "changed_files": ["test_old_vs_new.py"],
        "evidence": [
            "stage1 BC 66: GenericBackendV2 lost calibrate_instructions and pulse_channels",
            "sandbox: GenericBackendV2.__init__(num_qubits, basis_gates, *, coupling_map, control_flow, dtm, dt, seed, noise_info) at 2.1.2 (no calibrate_instructions)",
            "test_old_vs_new.py:206,208,210,212 passed calibrate_instructions = None (its default value)",
        ],
        "notes": "Removed the four 'calibrate_instructions = None' keyword arguments; the value was the default, so behaviour is unchanged. Other GenericBackendV2 calls (prova.py, qvar_old_vs_new_old.py, test_old_vs_new.py) use noise_info and seed only, which still exist; unaffected. test_old_vs_new.py is not in the declared validation commands, so it was not executed in the sandbox.",
    },
}

unaffected_hits = {
    0: "Only star-import hits from 'from qiskit import *' and the fake_provider star imports; no BackendV1 use.",
    1: "Only star-import hits; no Provider / ProviderV1 use.",
    2: "Only star-import hits; no BackendV2Converter or BackendConfigurationError / BackendPropertyError use.",
    3: "Only star-import hits; no convert_to_target or target_to_backend_properties use.",
    5: "Only star-import hits; no BaseEstimator / BaseSampler alias use.",
    6: "Only star-import hits; no init_circuit or init_observable use.",
    7: "Only star-import hits; no final_measurement_mapping use.",
    8: "prova.py uses FakeManilaV2 and FakeMelbourneV2 (V2 fakes, not removed); no Fake1Q, FakeOpenPulse, Fake5QV1 or other removed fake is used.",
    9: "Only star-import hits; no assemble, schedule or sequence call.",
    10: "No qobj, assembler or scheduler import in client code.",
    11: "No qiskit.pulse import or use.",
    12: "No pulse_drawer use.",
    25: "Client imports QuantumRegister and ClassicalRegister from qiskit / qiskit.circuit (names still exported at 2.1.2); no import of the removed submodules.",
    26: "No add_control use.",
    27: "No random_circuit or random_clifford_circuit use.",
    28: "Client calls the method form U.mcry(...) (QuantumCircuit.mcry exists at 2.1.2); test.py test_ffqram path exercises it and passed in seq 19.",
    29: "No BooleanExpression or classical_function use.",
    31: "transpile calls pass only (circuit, backend); no instruction_durations or timing_constraints keyword. Passed in seq 19.",
    32: "transpile calls pass no backend_properties keyword.",
    33: "transpile calls pass no inst_map keyword.",
    35: "transpile calls pass only two positional arguments; the reordering does not affect them.",
    36: "qvar.py transpiles circuits built on |0> registers (StatePreparation assumes |0>), so the qubits_initially_zero=True default matches the client's assumption. STATEVECTOR path passed in seq 19.",
    51: "Only star-import hits; no ASAPSchedule / ALAPSchedule / DynamicalDecoupling / AlignMeasures use.",
    52: "No CXCancellation use.",
    53: "No ConvertConditionsToIfOps use.",
    54: "No StochasticSwap use.",
    55: "transpile calls pass no routing_method='stochastic'.",
    56: "No pulse calibration pass use.",
    57: "No deprecate_function or deprecate_arguments use.",
    58: "No LocalReadoutMitigator use.",
    62: "No property_set keyword in client code; the supplemental hits are '.run(' calls on backends, not BasePassManager.run.",
    64: "transpile calls pass no basis_gates; no custom gate names.",
    65: "transpile calls pass no coupling_map together with a backend; no 3+-qubit gate with a custom coupling map.",
}

env_checked = {
    23: "UnitaryGate is imported in qvar.py, qvar_old_vs_new.py, test_real.py and qvar_old_vs_new_old.py, but its params are never read; no change needed.",
    24: "No subclassing of Bit or Register and no direct instantiation of base Bit or Register in client code.",
    48: "Transpilation uses default settings; the RemoveIdentityEquivalent threshold change could alter near-identity gate removal in transpile output. No client code changes proposed; not measured.",
    49: "QuantumVolume is not used in client code.",
    60: "BasicSimulator is not used in client code.",
    67: "Client does not call any of the sympy-backed functions named in the BC (array_to_latex, Operator.draw, ParameterExpression.sympify, TemplateOptimization, SparsePauliOp); sympy is not in the installed environment and the validation passed.",
    68: "Client does not import dateutil directly; pandas declares its own dependency.",
    69: "Environment is 64-bit (pybd-py:3.12 container).",
    70: "Python 3.12.15 in the sandbox (>= 3.9).",
    71: "Qiskit installed from wheels; no source build.",
    72: "Client does not load or dump QPY payloads.",
}

not_found_bcs = {
    13: "Instruction.assemble not used.",
    14: "No Instruction or Gate duration / unit / condition attribute access.",
    15: "No c_if or condition_bits use.",
    16: "No calibrations property use.",
    17: "No add_calibration or has_calibration_for use.",
    18: "No cast or argument-conversion helper use.",
    19: "No DAGNode.sort_key use.",
    20: "No DAGNode construction with dag= keyword.",
    21: "No DAGOpNode.op assignment.",
    22: "No control_flow_op_nodes use.",
    30: "No PhaseOracle use.",
    34: "No DenseLayout, VF2Layout, VF2PostLayout, UnitarySynthesis or generate_translation_passmanager use.",
    37: "No generate_routing_passmanager use.",
    38: "No SolovayKitaev use.",
    39: "No qpy.dump use.",
    40: "No qpy.dump use.",
    41: "No qpy.dump use.",
    42: "No QuantumCircuit.draw call.",
    43: "No measure_active use.",
    44: "No Result(...) construction.",
    45: "No ProductFormula or atomic_evolution use.",
    46: "No excitation_preserving use.",
    47: "No HalfAdderGate use.",
    50: "No generate_basic_approximations use.",
    59: "No BasicSimulator.configuration or run_experiment use.",
    61: "No PassManagerStagePlugin subclass.",
    63: "No copy_empty_like use.",
}

decisions = {}
for k, v in repaired.items():
    decisions[k] = ("repaired", v["changed_files"], v["evidence"], v["notes"])
for k, note in unaffected_hits.items():
    decisions[k] = ("unaffected", [], ["stage1 BC record", "grep -rn over workspace (*.py)"], note)
for k, note in env_checked.items():
    decisions[k] = ("environment_checked", [], ["stage1 BC record", "grep -rn over workspace (*.py); sandbox python/version probe"], note)
for k, note in not_found_bcs.items():
    decisions[k] = ("not_found", [], ["AST locator: 0 hits", "supplemental grep: 0 candidates", note], NOT_FOUND + " " + note)

ids = [e["bc_id"] for e in report["entries"]]
missing = [i for i in ids if i not in decisions]
assert not missing, f"no decision for BC ids {missing}"
extra = [k for k in decisions if k not in ids]
assert not extra, f"decision for unknown BC ids {extra}"

for e in report["entries"]:
    status, changed, evidence, notes = decisions[e["bc_id"]]
    e["status"] = status
    e["changed_files"] = changed
    e["evidence"] = evidence
    e["notes"] = notes

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": "cd /w && python /w/test.py", "status": "passed", "exec_seq": 19},
        {"command": "cd /w && python -c \"import qvar\"", "status": "passed", "exec_seq": 20},
    ],
}

json.dump(report, open(report_path, "w"), indent=2)
counts = {}
for e in report["entries"]:
    counts[e["status"]] = counts.get(e["status"], 0) + 1
print(counts)

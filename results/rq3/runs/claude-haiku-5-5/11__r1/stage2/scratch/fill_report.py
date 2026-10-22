import json
from collections import Counter

STATE = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/11__r1/stage2"
report_path = f"{STATE}/repair_report.json"
report = json.load(open(report_path))
locate = json.load(open(f"{STATE}/locate-run.json"))
hits = {int(k): v for k, v in locate["hits_per_bc"].items()}

CODE_NF = {
    0: "No qiskit.pulse import; pulse modules in the client are its own (src/quantum_gates/_gates/pulse.py).",
    1: "No qiskit.visualization pulse drawing; the only qiskit.visualization import is plot_histogram (docs).",
    2: "No QuantumCircuit.calibrations / DAG calibration use.",
    3: "No has_calibration_for / add_calibration use.",
    4: "No InstructionProperties.calibration use.",
    5: "No Target calibration methods used.",
    6: "No InstructionProperties(calibration=...) call.",
    7: "No target_to_backend_properties use.",
    8: "No BackendV2 pulse-channel method use (drive_channel, instruction_schedule_map, ...).",
    9: "GenericBackendV2 not used by the client.",
    10: "No qiskit.compiler.schedule / sequence / assemble use.",
    11: "No qiskit.assembler import.",
    12: "No qiskit.qobj import; the only qobj mention is the qobj_id keyword (BC 36).",
    13: "No qiskit.scheduler import.",
    14: "No pulse-based transpiler pass used.",
    15: "No rzx_templates use.",
    16: "No write_schedule_block / QPY use.",
    17: "No ASAPSchedule / ALAPSchedule / DynamicalDecoupling pass use.",
    18: "No AlignMeasures use.",
    19: "No PadDelay use.",
    20: "No PadDynamicalDecoupling use.",
    21: "No CXCancellation use.",
    22: "No ConvertConditionsToIfOps use.",
    23: "No StochasticSwap / 'stochastic' routing use.",
    25: "No BackendV2Converter / convert_to_target / BackendPropertyError use.",
    26: "No qiskit.providers.models import. The qiskit_ibm_runtime.models import in device_parameters.py is a different package (import works in the sandbox).",
    28: "Client uses FakeBackendV2 from qiskit_ibm_runtime.fake_provider, not qiskit.providers.fake_provider; no V1 fake backend.",
    29: "No BasicSimulator use. The untyped backend.configuration() call in _legacy/simulator.py:147 is dispositioned under BC 24.",
    30: "No Estimator / Sampler primitive use.",
    31: "No BaseEstimator / BaseSampler alias use.",
    32: "No init_circuit / init_observable use.",
    33: "No final_measurement_mapping use.",
    34: "No qiskit.result.mitigation use.",
    35: "No MeasLevel / MeasReturnType use.",
    37: "No qpy use in the client (grep).",
    38: "No qpy use in the client (grep).",
    42: "No c_if / condition_bits / InstructionSet.c_if use.",
    43: "No Instruction/Gate construction with duration= or unit=.",
    44: "No use of the removed QuantumCircuit helper methods.",
    46: "No mcrx / mcry / mcrz use.",
    47: "No classicalfunction / ClassicalFunction use.",
    48: "No PhaseOracle use.",
    49: "No add_control use.",
    50: "No QuantumVolume use (random_circuit only).",
    51: "No measure_active use.",
    52: "No copy_empty_like use.",
    53: "No DAGOpNode.op assignment.",
    54: "No DAGOpNode construction.",
    55: "No DAGOpNode.sort_key use.",
    60: "No Target.from_configuration / PassManagerConfig use (Target is only used as the type of the client's own target property).",
    61: "No generate_routing_passmanager use.",
    62: "No generate_routing_passmanager use.",
    63: "No generate_translation_passmanager use.",
    64: "No layout or synthesis pass with backend-properties arguments.",
    65: "No timeline drawer use.",
    66: "No ProductFormula atomic_evolution use.",
    69: "No deprecate_function / deprecate_arguments use.",
}

DISP = {}
for bc in range(70):
    if bc in CODE_NF:
        DISP[bc] = ("not_found", [], [], CODE_NF[bc])

DISP[24] = ("manual", [], [
    "locate-run.json: 0 hits (BackendV1 class not referenced by name)",
    "src/quantum_gates/_legacy/simulator.py:59 backend.properties()",
    "src/quantum_gates/_legacy/simulator.py:147 backend.configuration().dt",
    "sandbox: BackendV2.dt=True, BackendV2.num_qubits=True, BackendV2.configuration=False, BackendV2.properties=False"],
    "Legacy simulator (LegacyMrAndersonSimulator) reads its backend only through the BackendV1 API: backend.properties() at line 59 and backend.configuration().dt at line 147. Neither exists on a BackendV2 backend in qiskit 2.0.0, and the BackendV1 inputs this class was written for are no longer accepted. The V2 replacements exist (backend.dt, backend.num_qubits, backend.target), but the class's T1/T2/readout reads go through the V1 properties object, so porting it is a design change, not a mechanical edit. Not edited. It is outside the validation commands, which pass. Decision needed: port LegacyMrAndersonSimulator to BackendV2 or drop it. Note: device_parameters.py:139 has the same V1-style backend.configuration()/properties() calls in its BackendV2 branch; that branch also fails on BackendV2 in 1.2 (pre-existing, not caused by this upgrade) and was left unchanged.")

DISP[27] = ("repaired", ["src/quantum_gates/_qiskit_provider/ng_provider.py"], [
    "locate: ng_provider.py:1 import ProviderV1, :8 class NoisyGatesProvider(ProviderV1)",
    "sandbox seq 20/21 before repair: ImportError: cannot import name 'ProviderV1' from 'qiskit.providers'",
    "sandbox seq 23 after repair: quantum_gates._qiskit_provider.ng_provider imports"],
    "Removed the ProviderV1 import and base class. The class keeps its own public methods (backends, ibm_backends, get_ibm_backend) and its existing __init__ (super().__init__() now resolves to object). The BC's optional get_backend(name=None, **kwargs) compatibility shim was NOT added: no client code calls provider.get_backend, the class's backends() returns None (so a ProviderV1-style shim would fail), and the shim would be new behaviour rather than a port. environment.yml was also updated (qiskit==1.2 -> qiskit==2.0.0) under the update policy; see the dependency notes in the final report.")

DISP[36] = ("unaffected", [], [
    "src/quantum_gates/_qiskit_provider/ng_backend.py:244-253 Result(...) call uses keyword arguments only",
    "BC 36 note: qobj_id keyword still lands in metadata"],
    "Result is already called with keyword arguments only, so the keyword-only change does not affect it. qobj_id= is still accepted (goes to metadata). Not exercised by the validation commands; judged by reading.")

DISP[39] = ("environment_checked", [], [
    "sandbox install (env/locks/new.txt, --exclude-newer 2025-05-23): symengine==0.13.0, sympy==1.14.0 installed in /venv",
    "client does not use qpy (grep), so QPY v10-12 payloads are not read or written"],
    "symengine 0.13.0 satisfies the <0.14 cap; sympy present. No change needed.")

DISP[40] = ("environment_checked", [], [
    "sandbox: /venv python 3.9.25 on x86_64 (host uname -m = x86_64); qiskit 2.0.0 and qiskit-aer 0.17.0 installed from wheels (no source build, no Rust needed)",
    "setup.cfg python_requires = >=3.9"],
    "Python 3.9 meets Qiskit 2.0's >=3.9 requirement; the platform is 64-bit x86_64; no source build was needed.")

DISP[41] = ("unaffected", [], [
    "src/quantum_gates/_simulation/simulator.py:419 and :475: data[j].operation.duration read only inside `if ... name == 'delay'`",
    "src/quantum_gates/_legacy/simulator.py:146: data[j][0].duration read only inside `if ... name == 'delay'`",
    "sandbox: Delay(10,'dt').duration == 10 in qiskit 2.0.0 (Delay keeps its own duration; the removed attribute is on the generic Instruction)",
    "client never sets duration/unit/condition on a gate (grep)"],
    "The removed attribute is Instruction/Gate.duration, unit and condition. The only reads are on Delay instructions, which still expose duration. No gate-level duration is set anywhere in the client.")

DISP[45] = ("unaffected", [], [
    "src/quantum_gates/_utility/simulations_utility.py:11: from qiskit.circuit.random import random_circuit",
    "tests/qiskit_provider/test_ng_provider.py:9: from qiskit.circuit.random import random_circuit"],
    "Both imports already use the qiskit.circuit.random module that the BC's Adaptation prescribes.")

DISP[56] = ("unaffected", [], [
    "locate-run.json: 12 hits, all transpile calls in src/, tests/ and docs/",
    "none of the 12 calls passes instruction_durations, timing_constraints, backend_properties or inst_map"],
    "The removed deprecated keyword arguments are not passed at any located call site.")

DISP[57] = ("unaffected", [], [
    "locate-run.json: 12 hits, all transpile calls",
    "every call passes only the circuit and backend positionally (positions 1-2, unchanged in 2.0); all other arguments are keywords"],
    "The reordering affects positional arguments after backend; none are used.")

DISP[58] = ("repaired", [
        "src/quantum_gates/_qiskit_provider/ng_backend.py",
        "src/quantum_gates/_utility/simulations_utility.py",
        "tests/qiskit_provider/test_ng_provider.py",
        "docs/tutorials/simulation_demo.py",
        "docs/tutorials/notebooks/tutorial_quantum_gates.ipynb",
        "docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb"], [
    "locate-run.json: 12 hits, all transpile calls without optimization_level",
    "BC Adaptation: pass optimization_level=1 to keep the old default"],
    "Every qiskit transpile call that relied on the default now passes optimization_level=1, the pre-upgrade default: src ng_transpile (ng_backend.py), transpile_qiskit_circuit and the two transpile calls in the benchmark loop (simulations_utility.py), the reference transpile in both tests in test_ng_provider.py (so the NG-vs-IBM comparison keeps the same level on both sides; no assertion changed), simulation_demo.py, and the transpile call in the two tutorial notebooks (cell source only, JSON round-trip checked). The client's own ng_transpile(...) method in the NoisyGatesProvider notebook was not changed.")

DISP[59] = ("unaffected", [], [
    "locate-run.json: 12 hits, all transpile calls on fresh QuantumCircuit objects",
    "client code never prepares a non-|0> state (no initialize/reset in src/tests/docs, grep)",
    "BC Adaptation applies only to inputs that are not zero-initialised"],
    "The client builds its own circuits from |0>. The only non-client input is the user's circuit passed to ng_transpile/transpile_qiskit_circuit; whether it is zero-initialised cannot be decided statically. Not edited: the client does not construct non-zero-initialised inputs, and the BC's adaptation applies only to them.")

DISP[67] = ("unaffected", [], [
    "locate-run.json: 12 hits, none of them passes basis_gates",
    "grep: basis_gates appears only as config.basis_gates reads in device_parameters.py:162 (not a transpile argument)"],
    "No transpile call passes basis_gates, so no custom gate name is passed.")

DISP[68] = ("unaffected", [], [
    "locate-run.json: 4 hits, all QuantumCircuit.draw('mpl') on circuits built with QuantumCircuit(...) and never reassigned to transpiled output (simulation_demo.py:50-56; notebooks: circ = QuantumCircuit(...) before draw)",
    "the draws of transpiled circuits already pass idle_wires=False"],
    "idle_wires='auto' hides idle wires only for circuits with a layout. The drawn circuits have no layout (transpile output is held in t_circ / t_circ_2, not circ), so the display is unchanged.")

for bc in range(70):
    if bc not in DISP:
        DISP[bc] = ("not_found", [], [], "No reference in client code (grep over src/, tests/, docs/; locator: 0 hits).")

for entry in report["entries"]:
    bc = entry["bc_id"]
    status, changed, evidence, notes = DISP[bc]
    entry["status"] = status
    entry["hit_count"] = hits.get(bc, 0)
    entry["changed_files"] = changed
    entry["evidence"] = evidence
    entry["notes"] = notes

with open(report_path, "w") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(Counter(e["status"] for e in report["entries"]))

import json
import sys

STAGE2 = sys.argv[1]
REPORT = f'{STAGE2}/repair_report.json'

report = json.load(open(REPORT, encoding='utf-8'))
locate = json.load(open(f'{STAGE2}/locate-run.json', encoding='utf-8'))
preflight = json.load(open(f'{STAGE2}/preflight.json', encoding='utf-8'))
hits = {int(k): v for k, v in locate['hits_per_bc'].items()}

grep_nf = 'grep of client source and tests: 0 matches'

# bc_id -> (status, changed_files, evidence, notes)
D = {}

def put(ids, status, changed, evidence, notes):
    for i in ids:
        D[i] = (status, changed, evidence, notes)

# ---- repaired -------------------------------------------------------------
put([3], 'repaired',
    ['qiskit_alice_bob_provider/remote/job.py'],
    ['qiskit.result.models.QobjExperimentHeader is gone in 2.5.2',
     'remote/job.py now passes header as a dict with the same keys'],
    'Qobj classes were removed in 2.0. QobjExperimentHeader was imported from '
    'qiskit.result.models (a re-export of a qobj class), so the locator, which '
    'matches qiskit.qobj, did not flag it. Found by reading the import errors.')

put([7], 'repaired',
    ['tests/remote/test_backend.py'],
    ['qiskit.pulse import fails in 2.5.2',
     'remote run() accepts only QuantumCircuit and raises NotImplementedError otherwise'],
    'The import of qiskit.pulse.schedule.Schedule is removed. Two Schedule() '
    'values used as non-circuit inputs are replaced by object(); the assertion '
    '(NotImplementedError) is unchanged. The source has no pulse use.')

put([15], 'repaired',
    ['qiskit_alice_bob_provider/local/quantum_errors.py'],
    ['XGate().condition raises AttributeError in 2.5.2',
     'quantum_errors.py now uses getattr(instruction, "condition", None)'],
    'Instruction.condition is removed. The getattr keeps the 1.3.1 result: None '
    'for plain ops, and the condition for control-flow ops. The duration/unit '
    'reads (quantum_errors.py:298, instruction_durations.py:92-97) are on Delay '
    'only (the pass is dispatched by op class; the other read is isinstance-'
    'guarded), so they are not changed.')

put([16], 'repaired',
    ['tests/local/test_simulation.py'],
    ['c_if removed in 2.0',
     'test_simulation.py: circ.x(1).c_if(0, 0) -> with circ.if_test((circ.clbits[0], 0))'],
    'Both c_if sites in test_simulation.py are migrated to if_test. The two '
    'tests fail in the scheduling path (initialize durations, see BC 47), so '
    'this repair is NOT verified by a passing run.')

put([26], 'repaired',
    ['qiskit_alice_bob_provider/local/provider.py',
     'qiskit_alice_bob_provider/remote/provider.py'],
    ['ProviderV1 and Provider are not importable in 2.5.2',
     'remote get_backend() now looks up backends(name) itself'],
    'Both providers no longer inherit ProviderV1. The local provider already '
    'implemented backends() and get_backend(). The remote get_backend() called '
    'super().get_backend(name); it now raises QiskitBackendNotFoundError for zero '
    'or several matches. The two messages are reconstructed from memory of the '
    '1.x ProviderV1 code; the 1.3.1 source is not available in the sandbox, so the '
    'exact text is unverified. The remote provider tests pass.')

put([35], 'repaired',
    ['qiskit_alice_bob_provider/plugins/ab_asap.py',
     'qiskit_alice_bob_provider/plugins/state_preparation.py'],
    ['PassManagerConfig has no inst_map/backend_properties in 2.5.2 (signature checked)',
     'generate_scheduling(2.5.2) has no inst_map parameter'],
    'inst_map= is removed from the generate_scheduling call (ab_asap.py) and '
    'backend_props=config.backend_properties from the UnitarySynthesis build '
    '(state_preparation.py). The locator reports 0 hits for this BC; the sites '
    'were found by grep.')

put([40], 'repaired',
    ['qiskit_alice_bob_provider/plugins/state_preparation.py'],
    ['UnitarySynthesis.__init__ in 2.5.2 has no backend_props (signature checked)',
     'DefaultUnitarySynthesis moved to synthesis.default_unitary_synth_plugin'],
    'backend_props is removed from the CustomUnitarySynthesis construction. Same '
    'file: DefaultUnitarySynthesis moved module in 2.5.2 and the import is updated. '
    'The module move is not named in the BC list (uncatalogued). The locator '
    'reports 0 hits for this BC.')

put([49], 'repaired',
    ['qiskit_alice_bob_provider/plugins/sk_synthesis.py'],
    ['gate_sequence module does not exist in 2.5.2; GateSequence is exported by discrete_basis.generate_basis_approximations',
     'generate_basic_approximations moved from solovay_kitaev to generate_basis_approximations'],
    'Import paths only. The file-format break does not apply: the client never '
    'saves or loads approximation files (the call passes no filename). 2.5.2 '
    'emits a DeprecationWarning for generate_basic_approximations (a warning, not '
    'a failure). The SK plugin conflict that remains is recorded under BC 48.')

put([69], 'repaired',
    ['qiskit_alice_bob_provider/plugins/state_preparation.py'],
    ['2.x preset pass managers no longer add GateDirection',
     'StatePreparationPlugin appends GateDirection(coupling_map, target) at the end'],
    'SKSynthesisPlugin delegates to StatePreparationPlugin.pass_manager, so it is '
    'covered too. AliceBobASAPSchedulingPlugin is a scheduling plugin, not a '
    'translation plugin, so the BC does not apply to it. The client maps are '
    'bidirected, so the pass should not change their output; this is not tested '
    'separately. test_state_preparation passes.')

put([70], 'repaired',
    ['pyproject.toml', 'uv.lock'],
    ['uv lock (sandbox) resolves qiskit 2.5.2 with requires-python >=3.10',
     'the fork pin is raised to ==0.6.1, the version in /locks/new.txt'],
    'requires-python raised from >=3.9 to >=3.10 and the 3.9 classifier removed. '
    'The 3.9 split failed in uv lock because qiskit-qir-alice-bob-fork 0.6.1 needs '
    '>=3.10. The same edit also set the qiskit pin to >=2.5.2,<3.0 and the fork pin '
    'to 0.6.1 (0.5.0 requires qiskit<2.0). uv.lock was regenerated by uv inside the '
    'sandbox (not hand-edited).')

# ---- unaffected -----------------------------------------------------------
put([17], 'unaffected', [],
    ['TimeUnitConversion in 2.5.2 has no _update_inst_durations (checked)',
     'the override that reads dag.calibrations is never called'],
    'ab_asap.py CustomTimeUnitConversion._update_inst_durations reads dag.calibrations, '
    'but 2.5.2 never calls that method, so the read never runs. The override is now '
    'dead code and is left for follow-up. The client creates no calibrations.')

put([32], 'unaffected', [],
    ['Result(...) in remote/job.py is called with keyword arguments only',
     'qobj_id passed as a keyword lands in metadata (checked in 2.5.2)'],
    'No positional arguments. qobj_id is still accepted as a keyword (stored in '
    'metadata). Behaviour change only in where the value is stored.')

put([33], 'unaffected', [],
    ['transpile() calls in client and tests pass none of the removed arguments'],
    'The locator hits are plain transpile(circ, backend, ...) calls. Durations go to '
    'generate_scheduling, which still accepts them.')

put([34], 'unaffected', [],
    ['no client code catches TranspilerError around transpile()',
     'the one remote test expecting TranspilerError passes'],
    'The ValueError-for-3+-qubit-gates path (custom coupling map) is not exercised '
    'by the client tests; recorded as unaffected because the client does not depend '
    'on the exception type of transpile().')

put([54], 'unaffected', [],
    ['DAGInNode/DAGOpNode appear only in isinstance checks (state_preparation.py:112,117)'],
    'No constructor call with dag= exists in the client.')

# ---- manual ----------------------------------------------------------------
put([47], 'manual', ['qiskit_alice_bob_provider/plugins/ab_asap.py'],
    ['tests: TypeError int + None in base_padding.py:146 (PadDelay get_duration)',
     'tests: ValueError initialize durations (ProcessorInstructionDurations)'],
    'NOT RESOLVED. 2.5.2 scheduling looks durations up by node name in three places: '
    'ASAP (base_scheduler.py:72), TimeUnitConversion, and PadDelay.get_duration '
    '(base_padding.py:77-98, via target.get(node.name)). The client durations need '
    'the operation parameters (e.g. Initialize), and PadDelay returns None for them. '
    'ab_asap.py now replaces the ASAP pass with CustomASAPScheduleAnalysis (node.op '
    'lookup, the rest is BaseScheduler._get_node_duration) and fixes the task '
    'replacement index (pm.replace indexes the top-level list). The padding lookup '
    'is still open. Needs a design decision on how processor durations are exposed '
    'to the 2.x scheduler. Not named in the BC list.')

put([48], 'manual', [],
    ['tests: "Either basic_approximations or basis_gates + depth can be specified, not both." (21 tests)',
     'solovay_kitaev.py:82 (2.5.2)'],
    'NOT RESOLVED. The client precomputes 1q SK approximations and passes them as '
    'basic_approximations. 2.5.2 rejects that together with basis_gates, and '
    'UnitarySynthesis always passes its basis_gates (the client sets _basis_gates to '
    'the discrete basis, sk_synthesis.py). Removing basis_gates from the plugin config '
    'does nothing (the plugin reads basis_gates from the options, not the config), so '
    'that edit was reverted. Options: drop the precomputed approximations and let 2.5.2 '
    'build them (changes the 1q basis; needs a decision), or subclass the SK plugin. '
    'BC 48 default changes (recursion_degree, depth) also apply to this plugin path and '
    'are not addressed. Not named in the BC list in this form.')

# ---- environment_checked ----------------------------------------------------
put([71], 'environment_checked', [],
    ['uname -m in pybd-py:3.12 sandbox: x86_64'],
    'The sandbox is 64-bit; no 32-bit target.')
put([72], 'environment_checked', [],
    ['ldd --version in sandbox: glibc 2.36 (>= 2.28)'],
    'The image meets the glibc floor.')
put([73], 'environment_checked', [],
    ['numpy 2.5.3 and scipy 1.18.1 importable in the sandbox'],
    'Installed versions meet numpy>=2.0 and scipy>=1.14. The manifest declares neither.')
put([74], 'environment_checked', [],
    ['sympy not installed in the sandbox (ModuleNotFoundError)',
     'grep sympy in client: 0 matches; MissingOptionalLibraryError in test output: 0'],
    'No client code calls the SymPy-dependent functions listed in the BC.')
put([75], 'environment_checked', [],
    ['symengine not installed in the sandbox', 'grep qpy in client: 0 matches'],
    'The client never loads QPY payloads.')
put([76], 'environment_checked', [],
    ['python-dateutil 2.9.0.post0 importable in the sandbox', 'grep dateutil in client: 0 matches'],
    'The client does not import dateutil directly.')

# ---- not_found --------------------------------------------------------------
NF_NAMES = {
    0: 'qiskit.circuit.bit/register/quantumregister/classicalregister imports',
    1: 'add_control', 2: 'mcrx/mcry/mcrz', 4: '.assemble(', 5: 'Instruction.assemble',
    6: 'qiskit.schedule / compiler.schedule / schedule_circuit / sequence',
    8: 'pulse_drawer', 9: 'primitives.utils init_circuit/init_observable',
    10: 'readout mitigators', 11: 'ClassicalFunction / BooleanExpression',
    12: 'deprecate_arguments / deprecate_function',
    18: 'add_calibration / has_calibration_for',
    19: 'Target calibration methods', 21: 'RZX / pulse gate calibration builders',
    22: 'rzx_templates', 23: 'GenericBackendV2', 24: 'BackendV2 channel methods',
    25: 'BackendV1 / BackendV2Converter', 27: 'Fake* backends', 28: 'BasicSimulator',
    29: 'BasicSimulator control flow', 30: 'Estimator / Sampler',
    31: 'BaseEstimator / BaseSampler', 36: 'Target.from_configuration',
    37: 'generate_routing_passmanager', 38: 'generate_routing_passmanager',
    41: 'ASAPSchedule / ALAPSchedule', 42: 'DynamicalDecoupling',
    43: 'AlignMeasures', 44: 'StochasticSwap', 45: 'CXCancellation',
    46: 'ConvertConditionsToIfOps', 50: 'qs_decomposition', 51: 'Trotter product formulas',
    52: 'PhaseOracle', 53: 'CSPLayout', 55: 'control_flow_op_nodes',
    56: 'BlueprintCircuit / copy_empty_like', 57: 'measure_active',
    58: 'gate.control(annotated=...)', 59: 'UnitaryGate / .unitary()',
    60: 'SparsePauliOp / assign_parameters', 61: 'Bit() / Register() instantiation',
    62: 'circuit .draw() / circuit_drawer', 63: 'timeline draw',
    64: 'plot_circuit_layout / plot_error_map / plot_gate_map',
    65: 'qpy.dump', 66: 'qpy.dump', 67: 'qpy.dump / dumps',
    68: 'QuantumCircuit internal argument conversion helpers',
}
NF_NOTES = {
    13: 'No Instruction/Gate constructor is called with duration= or unit=. The matches '
        'are delay(..., unit=...) calls (still valid) and processor-level duration= keywords.',
    14: 'Same as BC 13.',
    20: 'No InstructionProperties(calibration=...) call (grep calibration=: 0 matches).',
    39: 'Only a comment (state_preparation.py:339) names generate_translation_passmanager.',
}
for i, name in NF_NAMES.items():
    note = NF_NOTES.get(i, '')
    put([i], 'not_found', [], [f'grep for {name}: 0 matches in client source and tests'], note)
put([13], 'not_found', [], ['grep for duration=/unit= in gate constructors: no matches'], NF_NOTES[13])
put([14], 'not_found', [], ['grep for unit= in gate constructors: no matches'], NF_NOTES[14])
put([20], 'not_found', [], ['grep for calibration=: 0 matches'], NF_NOTES[20])
put([39], 'not_found', [], ['grep for generate_translation_passmanager: comment only'], NF_NOTES[39])

assert sorted(D) == list(range(77)), sorted(set(range(77)) - set(D))

entries = []
for e in report['entries']:
    i = e['bc_id']
    status, changed, evidence, notes = D[i]
    e['status'] = status
    e['hit_count'] = hits.get(i, 0)
    e['changed_files'] = changed
    e['evidence'] = evidence
    e['notes'] = notes
    entries.append(e)
report['entries'] = entries

# Validation: commands exactly as declared in the signed preflight
declared = preflight.get('validation_commands') or [
    c for k, v in preflight.items() if 'validation' in k and isinstance(v, list) for c in v
]
exec_seq = {
    0: 71,  # quantum_errors
    1: 72,  # local.provider
    2: 73,  # plugins.ab_asap
    3: 74,  # plugins.sk_synthesis
    4: 75,  # pytest
}
statuses = ['passed', 'passed', 'passed', 'passed', 'failed']
assert len(declared) == 5, len(declared)
report['validation'] = {
    'overall': 'failed',
    'commands': [
        {'command': declared[k], 'status': statuses[k], 'exec_seq': exec_seq[k]}
        for k in range(5)
    ],
}
report['extra_install_commands'] = []

json.dump(report, open(REPORT, 'w', encoding='utf-8'), indent=2)
from collections import Counter
print(Counter(e['status'] for e in entries))
print('declared commands:', len(declared))

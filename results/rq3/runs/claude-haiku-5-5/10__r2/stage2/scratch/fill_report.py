import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))
bc = json.load(open('/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/10__r2/stage1/bc_final_list.json'))['breaking_changes']
hits = {e['bc_id']: e['hit_count'] for e in r['entries']}

NOT_FOUND_EVID = 'locate run is complete: 0 hits for this BC'
U = 'qiskit_alice_bob_provider/'

spec = {
    0: ('blocked', [],
        ['tests/remote/test_backend.py:25 `from qiskit.pulse.schedule import Schedule` fails: No module named qiskit.pulse',
         'tests/remote/test_backend.py test_input_not_quantum_circuit builds Schedule() objects for backend.run'],
        'Owner decision (BC RequireInfo): delete the pulse-based inputs in tests/remote/test_backend.py or keep the client on a 1.x release. Not edited. This is the collection error that stops the declared pytest command. The other tests in that module were not run in the declared command.'),
    1: ('not_found', [], [NOT_FOUND_EVID], ''),
    2: ('not_found', [], [NOT_FOUND_EVID], ''),
    3: ('not_found', [], [NOT_FOUND_EVID], ''),
    4: ('not_found', [], [NOT_FOUND_EVID], ''),
    5: ('not_found', [], [NOT_FOUND_EVID], ''),
    6: ('not_found', [], [NOT_FOUND_EVID], ''),
    7: ('not_found', [], [NOT_FOUND_EVID], ''),
    8: ('not_found', [], [NOT_FOUND_EVID], ''),
    9: ('repaired', [U + 'remote/job.py'],
        ['2.5.2 qiskit/result/models.py has no QobjExperimentHeader (import failed in the sandbox)',
         '2.5.2 qiskit/result/models.py:148 documents ExperimentResult.header as a free-form dict'],
        'Locator gap: the removed class is qiskit.result.models.QobjExperimentHeader, which is not under qiskit.qobj, so the BC 9 patterns matched nothing. Found by the failing import. Replaced by a dict with the same three keys; nothing in the client reads header attributes. The RequireInfo question (what the client does with Qobj) is answered by that single use.'),
    10: ('not_found', [], [NOT_FOUND_EVID], ''),
    11: ('not_found', [], [NOT_FOUND_EVID], ''),
    12: ('not_found', [], [NOT_FOUND_EVID], ''),
    13: ('repaired', [U + 'local/provider.py', U + 'remote/provider.py'],
        ['2.5.2 qiskit/providers/__init__.py exports no ProviderV1 (import failed in the sandbox)',
         'BC 13 adaptation: drop the base class, keep get_backend'],
        'Dropped the ProviderV1 base from AliceBobLocalProvider and AliceBobRemoteProvider. The remote get_backend no longer calls super(): it resolves backends with self.backends(name) and raises QiskitBackendNotFoundError on zero or several matches, as in the BC adaptation. The local provider already defines get_backend.'),
    14: ('not_found', [], [NOT_FOUND_EVID], ''),
    15: ('not_found', [], [NOT_FOUND_EVID], ''),
    16: ('not_found', [], [NOT_FOUND_EVID], ''),
    17: ('not_found', [], [NOT_FOUND_EVID], ''),
    18: ('not_found', [], [NOT_FOUND_EVID], ''),
    19: ('not_found', [], [NOT_FOUND_EVID], ''),
    20: ('not_found', [], [NOT_FOUND_EVID], ''),
    21: ('not_found', [], [NOT_FOUND_EVID], ''),
    22: ('not_found', [], [NOT_FOUND_EVID], ''),
    23: ('repaired', ['tests/local/test_simulation.py'],
        ['2.5.2 Instruction has no c_if (hasattr check)',
         'tests/local/test_simulation.py test_conditional_instruction: c_if(0, 0) on x(1) (2 calls)'],
        'Both calls rewritten as `with circ.if_test((circ.clbits[0], 0)): circ.x(1)`, the same condition (clbit 0 == 0). The test is among the `initialize` duration failures, so this edit is not yet verified by a passing run.'),
    24: ('repaired', [U + 'local/quantum_errors.py'],
        ['2.5.2 Instruction has no condition, duration or unit (hasattr check); Delay keeps duration and unit',
         '2.5.2 control-flow ops are if_else nodes; the noise pass only sees gate nodes, so `instruction.condition is None` was always true',
         'tests/local/test_quantum_errors.py and tests/local/test_noise_model.py pass'],
        'Removed the instruction.condition check and its comment; annotated the delay handler as Delay, which keeps duration and unit. Verified by the passing quantum-error tests and the quantum_errors module check.'),
    25: ('not_found', [], [NOT_FOUND_EVID], ''),
    26: ('not_found', [], [NOT_FOUND_EVID], ''),
    27: ('not_found', [], [NOT_FOUND_EVID], ''),
    28: ('not_found', [], [NOT_FOUND_EVID], ''),
    29: ('not_found', [], [NOT_FOUND_EVID], ''),
    30: ('not_found', [], [NOT_FOUND_EVID], ''),
    31: ('repaired', [U + 'plugins/ab_asap.py'],
        ['2.5.2 PassManagerConfig.__init__ has no inst_map',
         '2.5.2 generate_scheduling(instruction_durations, scheduling_method, timing_constraints, target=None) has no inst_map'],
        'Removed the inst_map pass-through to generate_scheduling. The client never builds an inst_map (grep: no other use), so only the forwarding of an always-empty attribute is removed. The RequireInfo point (what the client put in the map) is answered by that: nothing.'),
    32: ('repaired', [U + 'plugins/state_preparation.py'],
        ['2.5.2 UnitarySynthesis.__init__ has no backend_props; PassManagerConfig has no backend_properties (AttributeError in the sandbox)',
         'BC 32 adaptation: the Target carries the instruction properties; the client already passes target='],
        'Removed backend_props=config.backend_properties from _get_unitary_synthesis. Also in this file, not covered by any BC: DefaultUnitarySynthesis moved to qiskit.transpiler.passes.synthesis.default_unitary_synth_plugin (import path updated; used only as an annotation).'),
    33: ('blocked', [],
        ['2.5.2 passes/scheduling/scheduling/base_scheduler.py: __init__ uses target.durations() when a target is given',
         '2.5.2 base_scheduler.py _get_node_duration calls durations.get(node.name, indices, unit=unit), with no parameters',
         'failure: "The processor does not support instruction \\"initialize\\" on qubits [0] with params \\"[]\\"" (local/instruction_durations.py:164); 46 tests in the diagnostic run'],
        'Not the removed argument: no client call passes instruction_durations= to transpile or generate_preset_pass_manager. It is the Target-durations route that BC 33 points to. 2.x schedulers ask for durations by name only, so the client parameter-dependent ProcessorInstructionDurations cannot resolve parameterised instructions (initialize, and rz by the same path). This is not in the BC list. Fixing it needs an owner decision: override BaseScheduler._get_node_duration to pass node.op (a private API), or change the duration model. Not edited.'),
    34: ('unaffected', [],
        ['grep: no call passes timing_constraints= to transpile or generate_preset_pass_manager',
         '2.5.2 PassManagerConfig.__init__ still has timing_constraints, read by plugins/ab_asap.py'],
        'The client only reads PassManagerConfig.timing_constraints, which 2.5.2 keeps.'),
    35: ('unaffected', [],
        ['grep: the only literal basis_gates= in tests is tests/test_custom_instructions.py:29 = [h, measure, rz, sx, x, cx], all standard',
         'other basis_gates uses are config values (state_preparation.py, sk_synthesis.py) or absent (local/backend.py:55 transpile(circ, backend))'],
        'The 34 locator hits are transpile calls that pass no basis_gates, or only standard names. No call builds a custom-name basis_gates.'),
    36: ('not_found', [], [NOT_FOUND_EVID], ''),
    37: ('not_found', [], [NOT_FOUND_EVID], ''),
    38: ('not_found', [], [NOT_FOUND_EVID], ''),
    39: ('not_found', [], [NOT_FOUND_EVID], ''),
    40: ('not_found', [], [NOT_FOUND_EVID], ''),
    41: ('not_found', [], [NOT_FOUND_EVID], ''),
    42: ('not_found', [], [NOT_FOUND_EVID], ''),
    43: ('not_found', [], [NOT_FOUND_EVID], ''),
    44: ('not_found', [], [NOT_FOUND_EVID], ''),
    45: ('not_found', [], [NOT_FOUND_EVID], ''),
    46: ('not_found', [], [NOT_FOUND_EVID], ''),
    47: ('not_found', [], [NOT_FOUND_EVID], ''),
    48: ('not_found', [], [NOT_FOUND_EVID], ''),
    49: ('blocked', [U + 'plugins/sk_synthesis.py'],
        ['2.5.2 solovay_kitaev_synthesis.py:323 recursion_degree = config.get("recursion_degree", 5)',
         'applied: unitary_synthesis_plugin_config gets recursion_degree=3',
         'failure: "Either basic_approximations or basis_gates + depth can be specified, not both." (solovay_kitaev.py:82, via solovay_kitaev_synthesis.py:333); 21 tests in the diagnostic run'],
        'recursion_degree=3 applied as BC 49 says, but not verified: the SK path cannot run on 2.5.2. 2.5.2 forwards the pass basis_gates to SolovayKitaevDecomposition alongside basic_approximations, and the client sets that pass attribute to the discrete basis, so the conflict is built into the design (not in the BC list). Also in this file, not in the BC list: basis_gates was removed from the plugin config (2.5.2 rejects it beside basic_approximations), and generate_basic_approximations is imported from the public discrete_basis package (GateSequence now private, used only as an annotation). Owner decision needed on the SK design.'),
    50: ('not_found', [], [NOT_FOUND_EVID], ''),
    51: ('not_found', [], [NOT_FOUND_EVID], ''),
    52: ('not_found', [], [NOT_FOUND_EVID], ''),
    53: ('environment_checked', ['pyproject.toml', 'uv.lock'],
        ['pyproject.toml: requires-python >=3.9 -> >=3.10; classifier Python :: 3.9 removed',
         'uv.lock regenerated inside the sandbox with uv lock --exclude-newer 2026-09-28T12:51:07+02:00 (qiskit 2.5.2, qiskit-qir-alice-bob-fork 0.6.1)',
         'sandbox interpreter: CPython 3.12.15'],
        'Python 3.9 is no longer admitted. The dependency update changed the lock as well: the QIR fork pin moved from 0.5.0 to 0.6.1 because 0.5.0 requires qiskit<2.0; 0.6.1 is the version /locks/new.txt already installs, so no environment pin moved.'),
    54: ('environment_checked', [], ['pyproject.toml declares no numpy', 'sandbox numpy 2.5.3 satisfies >=2.0'], 'Not declared by the client; reached only through qiskit.'),
    55: ('environment_checked', [], ['pyproject.toml declares no scipy', 'sandbox scipy 1.18.1 satisfies >=1.14'], 'Not declared by the client.'),
    56: ('environment_checked', [], ['sympy absent in the sandbox; the client neither declares nor imports sympy (grep)'], 'The validation commands pass without sympy.'),
    57: ('environment_checked', [], ['symengine absent in the sandbox; the client neither declares nor imports it (grep)'], ''),
    58: ('environment_checked', [], ['the client neither declares nor imports python-dateutil (grep)'], ''),
    59: ('environment_checked', [], ['grep: the client does not use QPY (no qpy references)'], ''),
    60: ('environment_checked', [], ['pyproject.toml classifiers list Windows, macOS and Linux only; no 32-bit claim'], ''),
    61: ('environment_checked', [], ['sandbox image pybd-py:3.12 installed qiskit 2.5.2 wheels successfully'], 'Glibc floor was not checked beyond the sandbox install succeeding.'),
    62: ('environment_checked', [], ['the client builds no Rust code; the install used wheels only'], ''),
}

assert set(spec) == {e['bc_id'] for e in r['entries']}, 'spec must cover every BC'
bc_by_id = {b['Id']: b for b in bc}
for e in r['entries']:
    status, files, evid, notes = spec[e['bc_id']]
    e['status'] = status
    e['changed_files'] = files
    e['evidence'] = evid
    e['notes'] = notes

cmds = [
    ('cd /w && python -m qiskit_alice_bob_provider.local.quantum_errors', 61, 'passed'),
    ('cd /w && python -c "import qiskit_alice_bob_provider.local.provider"', 62, 'passed'),
    ('cd /w && python -c "import qiskit_alice_bob_provider.plugins.ab_asap"', 63, 'passed'),
    ('cd /w && python -c "import qiskit_alice_bob_provider.plugins.sk_synthesis"', 64, 'passed'),
    ('cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/local/test_backend.py tests/local/test_control_flow_operators.py tests/local/test_coupling_maps.py tests/local/test_instruction_durations.py tests/local/test_noise_model.py tests/local/test_proc_to_qiskit.py tests/local/test_provider.py tests/local/test_quantum_errors.py tests/local/test_readout_errors.py tests/local/test_scheduling.py --deselect tests/local/test_scheduling.py::test_unbound_parameter_delay_raises_transpiler_error --deselect tests/local/test_scheduling.py::test_unbound_parameter_duration_raises_transpiler_error tests/local/test_simulation.py tests/local/test_target.py tests/plugins/test_state_preparation.py tests/processor/serialization/test_interpolation.py tests/processor/test_custom_cat.py tests/processor/test_interpolated_cat.py tests/processor/test_logical_cat.py tests/processor/test_physical_cat.py tests/processor/test_utils.py tests/remote/test_api.py tests/remote/test_backend.py tests/remote/test_provider.py tests/remote/test_qir_to_qiskit.py tests/remote/test_version.py tests/test_custom_instructions.py --deselect tests/local/test_scheduling.py::test_unbound_parameter_delay_raises_transpiler_error --deselect tests/local/test_scheduling.py::test_unbound_parameter_duration_raises_transpiler_error', 67, 'failed'),
]
r['validation'] = {
    'overall': 'failed',
    'commands': [{'command': c, 'exec_seq': s, 'status': st} for c, s, st in cmds],
}
r['extra_install_commands'] = []

tmp = REPORT + '.tmp'
json.dump(r, open(tmp, 'w'), indent=2)
import os
os.replace(tmp, REPORT)
from collections import Counter
print(Counter(e['status'] for e in r['entries']))

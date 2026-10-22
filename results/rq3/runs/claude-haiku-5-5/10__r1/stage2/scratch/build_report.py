import json
from pathlib import Path

STATE = Path('/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/10__r1/stage2')
report_path = STATE / 'repair_report.json'
report = json.loads(report_path.read_text())
preflight = json.loads((STATE / 'preflight.json').read_text())
log = [json.loads(x) for x in (STATE / 'exec_log.main.jsonl').read_text().splitlines() if x.strip()]

NOT_FOUND_EV = ['stage2/locate-run.json: complete run, 0 hits for this BC']

def ledger(bc, status, changed=(), evidence=(), notes=''):
    return {'bc_id': bc, 'status': status, 'changed_files': list(changed),
            'evidence': list(evidence), 'notes': notes}

prov = ['qiskit_alice_bob_provider/local/provider.py',
        'qiskit_alice_bob_provider/remote/provider.py']
S = {}
S[0] = ledger(0, 'blocked',
    evidence=['sandbox: tests/remote/test_backend.py:25 ModuleNotFoundError: qiskit.pulse',
              'locate-run: pattern hits in tests/remote/test_backend.py:25,119,120'],
    notes='Test-only use. Schedule() fixtures (lines 119-120) check that non-circuit inputs '
          'are rejected (remote/backend.py:96). Removing the import/fixtures or swapping in another '
          'object changes a test, so it was not edited; needs a decision. Collection error blocks the '
          'declared pytest run.')
S[1] = ledger(1, 'not_found', evidence=NOT_FOUND_EV)
S[2] = ledger(2, 'not_found', evidence=NOT_FOUND_EV)
S[3] = ledger(3, 'not_found', evidence=NOT_FOUND_EV)
S[4] = ledger(4, 'repaired', changed=['qiskit_alice_bob_provider/remote/job.py'],
    evidence=['sandbox: ImportError QobjExperimentHeader from qiskit.result.models',
              '2.5.2 qiskit/result/models.py: ExperimentResult.header is a free-form dict'],
    notes='The qobj header class was re-exported by qiskit.result.models and the locator did not '
          'flag the import. Header is now a dict with the same keys (name, input_params, memory_slots).')
S[5] = ledger(5, 'not_found', evidence=NOT_FOUND_EV)
S[6] = ledger(6, 'not_found', evidence=NOT_FOUND_EV)
S[7] = ledger(7, 'repaired', changed=prov,
    evidence=['sandbox: ImportError ProviderV1 from qiskit.providers (before the edit)',
              'Stage-1 BC 7 Adaptation_method (drop ProviderV1; restate get_backend)'],
    notes='Base class dropped from both providers. remote get_backend called super().get_backend; '
          'it now does the BC 7 logic inline: raise QiskitBackendNotFoundError when zero or several '
          'backends match, else return the one.')
for i in (8, 9, 10, 11):
    S[i] = ledger(i, 'not_found', evidence=NOT_FOUND_EV)
S[12] = ledger(12, 'blocked',
    evidence=['sandbox: tests/local/test_simulation.py::test_conditional_instruction '
              "AttributeError: 'InstructionSet' object has no attribute 'c_if'"],
    notes='The locator reported no c_if call site, but tests/local/test_simulation.py:287 and :296 '
          'call .c_if(). Source does not use c_if. Fixing means rewriting those tests (for example to '
          'if_test); not edited, needs a decision.')
S[13] = ledger(13, 'repaired', changed=['qiskit_alice_bob_provider/local/quantum_errors.py'],
    evidence=['sandbox: Instruction has no attribute condition (hasattr False, 2.5.2)',
              'sandbox: Delay(100, "ns").duration/unit exist (Delay keeps its own)'],
    notes='Dropped `instruction.condition is None` (c_if removed, so the test always held). '
          'Line 298 requested.duration/unit is unaffected: the reference is a Delay, which keeps its own '
          'duration and unit.')
for i in range(14, 19):
    S[i] = ledger(i, 'not_found', evidence=NOT_FOUND_EV)
for i in range(19, 26):
    S[i] = ledger(i, 'not_found', evidence=NOT_FOUND_EV)
S[26] = ledger(26, 'not_found', evidence=NOT_FOUND_EV)
S[27] = ledger(27, 'not_found', evidence=NOT_FOUND_EV)
S[28] = ledger(28, 'repaired', changed=['qiskit_alice_bob_provider/plugins/ab_asap.py'],
    evidence=['sandbox: 2.5.2 PassManagerConfig has no inst_map; generate_scheduling has no inst_map'],
    notes='No transpile(inst_map=) call site. The client read PassManagerConfig.inst_map and passed it '
          'to generate_scheduling; that kwarg was removed (generate_scheduling(instruction_durations, '
          'scheduling_method, timing_constraints, target)).')
S[29] = ledger(29, 'repaired',
    changed=['qiskit_alice_bob_provider/plugins/state_preparation.py'],
    evidence=['sandbox: 2.5.2 PassManagerConfig has no backend_properties; UnitarySynthesis.__init__ has no backend_props'],
    notes='Dropped backend_props=config.backend_properties from _get_unitary_synthesis. Same file: '
          'DefaultUnitarySynthesis import moved to qiskit.transpiler.passes.synthesis.'
          'default_unitary_synth_plugin (not in the BC list; found by sandbox import error).')
S[30] = ledger(30, 'blocked',
    evidence=['sandbox: pytest 44 failures ValueError: The processor does not support instruction '
              '"initialize" on qubits [0] with params "[]" (local/instruction_durations.py:164)',
              '2.5.2 transpiler/passes/scheduling/scheduling/base_scheduler.py:_get_node_duration calls '
              'durations.get(node.name, indices, unit) with no parameters'],
    notes='No transpile(instruction_durations=) call site. Related, not in the BC list: 2.5.2 scheduler '
          'looks durations up by name without parameters, so the processor lookup for initialize fails. '
          'Also plugins/ab_asap.py:_update_inst_durations is never called in 2.5.2 (dead override). '
          'Not fixed: fixing it means choosing how the scheduler should get the instruction parameters.')
S[31] = ledger(31, 'not_found', evidence=NOT_FOUND_EV,
    notes='No timing_constraints argument call site; PassManagerConfig.timing_constraints still exists in 2.5.2.')
S[32] = ledger(32, 'unaffected',
    evidence=['grep: all transpile( call sites in tests/ and qiskit_alice_bob_provider/ pass only the circuit and '
              'backend positionally (tests/local, tests/remote, tests/test_custom_instructions.py, local/backend.py)'],
    notes='Other arguments are keywords (seed_transpiler=, optimization_level=, basis_gates=).')
for i in range(33, 36):
    S[i] = ledger(i, 'not_found', evidence=NOT_FOUND_EV)
S[35] = ledger(35, 'not_found', evidence=NOT_FOUND_EV)
S[36] = ledger(36, 'blocked',
    changed=['qiskit_alice_bob_provider/plugins/sk_synthesis.py'],
    evidence=["sandbox: ValueError 'Either basic_approximations or basis_gates + depth can be specified, not both.' "
              '(21 failures)',
              '2.5.2 qiskit/synthesis/discrete_basis/solovay_kitaev.py:76-92'],
    notes='No SolovayKitaev pass call site in the client. The SK plugin hands the pass both precomputed '
          'basic_approximations and the basis_gates it gets from UnitarySynthesis._basis_gates; 2.5.2 refuses '
          'the pair. The workaround changes UnitarySynthesis._basis_gates, which also drives basis selection '
          '(_choose_bases), so it was not made; needs a decision. Import paths were moved in this file '
          '(GateSequence, generate_basic_approximations), not in the BC list.')
S[37] = ledger(37, 'not_found', evidence=NOT_FOUND_EV)
S[38] = ledger(38, 'not_found', evidence=NOT_FOUND_EV)
S[39] = ledger(39, 'not_found', evidence=NOT_FOUND_EV)
S[40] = ledger(40, 'not_found', evidence=NOT_FOUND_EV)
S[41] = ledger(41, 'not_found', evidence=NOT_FOUND_EV)
S[42] = ledger(42, 'not_found', evidence=NOT_FOUND_EV)
S[43] = ledger(43, 'not_found', evidence=NOT_FOUND_EV)
S[44] = ledger(44, 'not_found', evidence=NOT_FOUND_EV)
S[45] = ledger(45, 'not_found', evidence=NOT_FOUND_EV)
S[46] = ledger(46, 'unaffected',
    evidence=['sandbox: Result.__init__(self, *, backend_name, backend_version, job_id, success, results, '
              'date, status, header, **kwargs) (2.5.2)',
              'remote/job.py:255 call uses keyword arguments only; qobj_id goes to **kwargs'],
    notes='Positional form is not used. Call is unchanged.')
for i in range(47, 53):
    S[i] = ledger(i, 'not_found', evidence=NOT_FOUND_EV)
S[53] = ledger(53, 'repaired', changed=['pyproject.toml'],
    evidence=['uv lock (sandbox): qiskit-qir-alice-bob-fork==0.6.1 requires Python>=3.10 under requires-python >=3.9'],
    notes='requires-python changed to >=3.10,<3.14 and the Python 3.9 classifier removed.')
S[54] = ledger(54, 'environment_checked',
    evidence=['sandbox: numpy 2.5.3 installed (env locks/new.txt)'],
    notes='Client manifest does not declare numpy; the sandbox numpy satisfies numpy>=2.0.')
S[55] = ledger(55, 'environment_checked',
    evidence=['install commands used wheels and the pure-Python editable install of /w'],
    notes='No Rust toolchain was needed or used in the sandbox build.')
S[56] = ledger(56, 'environment_checked',
    evidence=['grep: no sympy, symengine or dateutil import in qiskit_alice_bob_provider or tests',
              'uv lock (sandbox): sympy and symengine removed from uv.lock'],
    notes='Nothing in the client needs them.')
S[57] = ledger(57, 'environment_checked',
    evidence=['sandbox: linux container pybd-py:3.12 only'],
    notes='Platform support not exercised beyond this container.')

entries = []
for e in report['entries']:
    bc = e['bc_id']
    new = dict(S[bc])
    new['hit_count'] = e.get('hit_count', 0)
    entries.append(new)
report['entries'] = entries

def cmd_record(command, seq):
    ex = next(x for x in log if x.get('seq') == seq)
    return ex

vc = preflight['validation_commands']
records = []
seqs = [64, 65, 66, 67, 70]
status = ['passed', 'passed', 'passed', 'passed', 'failed']
for command, seq, st in zip(vc, seqs, status):
    ex = cmd_record(command, seq)
    assert ex['command'] == command, (ex['command'][:60], command[:60])
    records.append({'command': command, 'exec_seq': seq, 'status': st,
                    'exit_code': ex['exit_code']})
report['validation'] = {'overall': 'failed', 'commands': records}
report_path.write_text(json.dumps(report, indent=2) + '\n')
print('entries', len(entries), 'statuses', sorted({e['status'] for e in entries}))
print('validation', report['validation']['overall'], [r['exec_seq'] for r in records])

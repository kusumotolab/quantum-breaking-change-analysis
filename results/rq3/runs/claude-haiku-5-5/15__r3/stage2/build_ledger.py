import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))
pf = json.load(open('stage2/preflight.json'))
lr = json.load(open('stage2/locate-run.json'))
hits = {int(k): v for k, v in lr['hits_per_bc'].items()}
vcmds = pf['validation_commands']

ENV_NOTES = {
    23: 'Operator @ and * semantics. No operator-level @ or * on Operator/Pauli/channel objects in qvtsim/ or the notebooks (grep; the only @ is the decorator at estimation_class.py:152). Nothing to change.',
    50: 'QPY format. Client does not use qpy (grep). Nothing to change.',
    51: 'QISKIT_PARALLEL default. Client does not set or read the variable (grep). Validation ran in the sandbox with the new default and passed (exec_seq 14).',
    52: 'Python floor. setup.py python_requires >=3.8; the sandbox image runs Python 3.9.25, which meets it.',
    53: 'Core dependency floors. The client declares none of retworkx, symengine or stevedore; the sandbox installed retworkx 0.11.0, symengine 0.9.2 and stevedore 3.5.0 from locks/new.txt. Only the qiskit declaration changed.',
    54: 'Matplotlib floor. Client requires matplotlib>=3.5.1 (requirements.txt), which is above 3.3; sandbox has 3.5.1.',
    55: 'csp-layout extra. Client does not use csp-layout or python-constraint (grep). Nothing to change.',
    56: 'Rust/Cython build toolchain. The client is pure Python; uv pip install --no-deps /w built qvtsim in the sandbox with no Rust or Cython.',
}
ENV_EVID = {
    23: ['git grep of workspace for @ and * operator uses'],
    50: ['git grep of workspace for qpy'],
    51: ['git grep of workspace for QISKIT_PARALLEL / parallel'],
    52: ['setup.py python_requires; sandbox python 3.9.25'],
    53: ['requirements.txt; locks/new.txt; sandbox pip install log'],
    54: ['requirements.txt; sandbox matplotlib 3.5.1'],
    55: ['git grep of workspace for csp / python-constraint'],
    56: ['sandbox install of /w (seq 11)'],
}

entries = []
for i in range(57):
    h = hits.get(i, 0)
    e = {'bc_id': i, 'status': 'not_found', 'hit_count': h, 'changed_files': [], 'evidence': [], 'notes': ''}
    if i in ENV_NOTES:
        e['status'] = 'environment_checked'
        e['notes'] = ENV_NOTES[i]
        e['evidence'] = ENV_EVID[i]
    elif i == 2:
        e['status'] = 'repaired'
        e['changed_files'] = ['qvtsim/transpiler_passes.py']
        e['evidence'] = [
            'sandbox /venv qiskit 0.21 dagcircuit/dagcircuit.py:540 apply_operation_back(self, op, qargs=(), cargs=()) has no condition parameter; :557-560 read op.condition',
            'baseline validation failed at transpiler_passes.py:146 before reaching these calls; post-repair validation exec_seq 14 passed',
        ]
        e['notes'] = ('Hits: 176 (block[0].condition), 217 (2-argument call, no condition: unaffected), 232 (nd.condition). '
                      'Repaired 176 and 232 by dropping the condition argument, not with op.c_if: the condition is carried on op, and 0.21 reads it from op.condition. '
                      'Line 217 needed no change. Not proven: that the 176/232 branches ran in the validation command.')
    elif i == 3:
        e['notes'] = ("No DAGNode constructor call in the client (0 hits). Separate break found by the baseline validation: transpiler_passes.py:146 nd.type == 'op' "
                      '-> isinstance(nd, DAGOpNode). qiskit 0.21 dagnode.py:20-25 DAGNode has no type attribute. BC 3 excludes attribute reads on base-class receivers, '
                      'and no BC in bc_final_list.json covers this, so it is a Stage-1 coverage gap. The edit is in transpiler_passes.py (listed under BC 2); the DAGOpNode import is on line 25.')
        e['evidence'] = ['baseline validation failure: AttributeError: DAGOpNode object has no attribute type at transpiler_passes.py:146']
    elif i == 21:
        e['status'] = 'unaffected'
        e['evidence'] = ['qvtsim/error_models.py:21 import numpy as np']
        e['notes'] = ('One low-confidence hit: error_models.py:60 np.kron(sigmaz, sigmaz) is numpy.kron, not Pauli.kron. '
                      'The client has no other use of the removed Pauli methods (grep). Unaffected.')
    elif i == 47:
        e['status'] = 'repaired'
        e['changed_files'] = ['qvtsim/numerical_class.py', 'notebooks/QV fitter example.ipynb']
        e['evidence'] = [
            'sandbox probe: Aer statevector_simulator default shots=1, qasm_simulator default shots=1024 (exec_seq 8); qiskit 0.21 execute_function.py shots=None',
            'post-repair validation exec_seq 14 passed (runs notebook cells 5 and 7)',
        ]
        e['notes'] = ('Hits: numerical_class.py:110 (statevector, default shots changed 1024 -> 1): repaired with shots=1024. '
                      'notebook cell 5 (same statevector call): repaired with shots=1024. '
                      'numerical_class.py:166 (qasm_simulator, default still 1024 and no shots argument): unaffected. '
                      'notebook cell 7 (already passes shots=nshots): unaffected. '
                      'Notebook edited as raw JSON text; it still parses as JSON.')
    entries.append(e)

r['entries'] = entries
r['extra_install_commands'] = []
r['validation'] = {'overall': 'passed', 'commands': [{'command': vcmds[0], 'status': 'passed', 'exec_seq': 14}]}
json.dump(r, open(REPORT, 'w'), indent=2)

from collections import Counter
print(Counter(e['status'] for e in entries), len(entries))

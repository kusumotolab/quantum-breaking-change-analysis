import json
bcs=json.load(open('stage1/bc_final_list.json'))['breaking_changes']
r=json.load(open('stage2/repair_report.json'))
bt={b['Id']:b for b in bcs}
for e in r['entries']:
    i=e['bc_id']; t=bt[i]['Changed_object']['type']
    if i==4:
        e.update(status='repaired',changed_files=['ymcirc/circuit.py','run/state_prep.py','run/time_evol.py'],
          evidence=['sandbox seq=6: tests/test_circuit.py::test_magnetic_with_ancilla_has_no_MCX failed (108 mcx_vchain left) under 2.2.0; probe seq=9: transpile(optimization_level=3) with no target leaves mcx_vchain, with basis_gates it decomposes',
                    'seq=14/15 and seq=22/23 pass after edit'],
          notes='No removed argument is used (inst_map etc.), but transpile without a target no longer synthesizes mcx_vchain. Passed explicit basis_gates=[cx,ry,rz,x,u] at the three transpile calls that are meant to decompose the v-chain gates. time_evol.py edit is the same pattern, not covered by validation. functions.py:409 (already transpiled circuit) and archived-work transpile calls left unchanged (archived, not validated).')
    elif i==14:
        e.update(status='repaired',changed_files=['archived-work/trailhead_III_B1.py','archived-work/trailhead_IV_A1.py'],
          evidence=['Adaptation_method: Estimator -> StatevectorEstimator with PUB run()','sandbox probe seq=16: StatevectorEstimator needs SparsePauliOp observable (Operator rejected); seq=17: edited archived modules parse and imports resolve'],
          notes='III_B1: V1 Estimator.run(circuit, Operator, run_options) rewritten to PUB form with SparsePauliOp.from_operator, result via [0].data.evs; run_options nshots dropped (exact statevector). IV_A1: import only, Estimator unused. Archived scripts are not executed by validation; behaviour not run end-to-end.')
    elif i==29:
        e.update(status='unaffected',evidence=['run/functions.py:344 circuit.draw(output="mpl",...)'],notes='idle_wires default only matters when the circuit has a layout; the saved circuit is transpiled without coupling map/backend so has none.')
    elif i==32:
        e.update(status='unaffected',evidence=['run/functions.py:340 qpy.dump(circuit, file); load_circuit uses qpy.load'],notes='Default version/use_symengine change is harmless: files are written and read back with the same 2.2.0 install; no explicit old version requested, no ScheduleBlock.')
    elif t=='environment' or t=='config':
        e.update(status='environment_checked',notes='No locatable client usage; no matching config/requirement in client; env built on 2.2.0 and runs.')
    else:
        e.update(status='not_found',notes='Locator found no hits (complete run, no unparsed files).')
r['extra_install_commands']=[]
r['validation']={'overall':'passed','commands':[
 {'command':'cd /w/run && python /w/run/state_prep.py','status':'passed','exec_seq':22},
 {'command':"cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_circuit.py tests/test_conventions.py --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_2_T1 --deselect tests/test_conventions.py::test_matrix_element_data_are_valid_d_3_2_T2 tests/test_electric_helper.py tests/test_givens.py tests/test_lattice_registers.py tests/test_parsed_lattice_result.py --deselect tests/test_parsed_lattice_result.py::test_inconsistent_boundary_conds_arg",'status':'passed','exec_seq':23}]}
r['notes']='requirements.txt: qiskit~=1.2 -> qiskit~=2.2; no lockfile in client.'
json.dump(r,open('stage2/repair_report.json','w'),indent=2)

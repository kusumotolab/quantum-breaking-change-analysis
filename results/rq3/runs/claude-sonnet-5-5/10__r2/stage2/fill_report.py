import json
p='stage2/repair_report.json'
r=json.load(open(p))
pre=json.load(open('stage2/preflight.json'))
Q='qiskit_alice_bob_provider/'
spec={
0:('repaired',['tests/remote/test_backend.py'],['qiskit.pulse.schedule.Schedule used in test_input_not_quantum_circuit; release note 2.0/remove-pulse says there is no replacement'],'Schedule is gone with Qiskit Pulse; the test now uses plain non-circuit objects, still checking run() raises NotImplementedError for non-circuit input.'),
1:('repaired',[Q+'remote/job.py'],['qiskit.result.models has no QobjExperimentHeader at 2.5.2 (checked in the sandbox venv); ExperimentResult.header is a free-form dict'],'Not flagged by the locator (import from qiskit.result.models); found as an ImportError during validation. The header is now a dict with the same keys.'),
4:('repaired',[Q+'local/provider.py',Q+'remote/provider.py'],['release note remove_provider_abc: drop the base class, plain class with backends()/get_backend()'],'Dropped the ProviderV1 base. The remote provider relied on ProviderV1.get_backend, so get_backend now filters backends(name) and raises QiskitBackendNotFoundError like the removed base did.'),
13:('unaffected',[],['grep for routing_method/stochastic in the client: no matches'],'34 transpile() hits, none passes routing_method.'),
23:('repaired',[Q+'local/quantum_errors.py',Q+'local/patch/local_noise_pass.py','tests/local/test_simulation.py'],['Instruction.condition/c_if absent at 2.5.2 (checked in the sandbox venv)'],'quantum_errors.py: dropped the instruction.condition check. Delay.duration/unit at quantum_errors.py:298 still exist (the reference is a Delay): unaffected. Not flagged by the locator: LocalNoisePass set .condition=None on a copy of the op and did not visit ops inside the control-flow blocks that replace c_if; it now uses node.op and recurses into blocks. Tests: two c_if calls became if_test blocks.'),
25:('repaired',[Q+'plugins/ab_asap.py'],['DAGCircuit.calibrations absent at 2.5.2'],'Not flagged by the locator (dag.calibrations in CustomTimeUnitConversion._update_inst_durations): removed the calibration block.'),
30:('unaffected',[],['grep for inst_map/backend_properties/instruction_durations=/timing_constraints at transpile calls: none'],'The 34 transpile() hits do not pass the removed arguments. The generate_scheduling arguments in ab_asap.py are still accepted at 2.5.2 except inst_map (see BC 32).'),
32:('repaired',[Q+'plugins/ab_asap.py'],['PassManagerConfig at 2.5.2 has no inst_map (AttributeError seen in validation)'],'Removed the inst_map argument that generate_scheduling got from pass_manager_config.inst_map (generate_scheduling no longer takes inst_map).'),
33:('repaired',[Q+'plugins/state_preparation.py'],['UnitarySynthesis.__init__ at 2.5.2 has no backend_props'],'Not flagged by the locator (CustomUnitarySynthesis subclass call): removed backend_props=config.backend_properties. Also imported DefaultUnitarySynthesis from its new module, default_unitary_synth_plugin.'),
35:('repaired',[Q+'plugins/ab_asap.py'],['BasePadding.get_duration at 2.5.2 reads target properties only; ASAPScheduleAnalysis._get_node_duration queries durations by name only'],'The client never builds PadDelay itself, but its scheduling plugin relies on ProcessorInstructionDurations: both duration lookups are bound per instance to versions that pass the whole instruction (parameter-dependent durations, control flow). test_scheduling and test_simulation failed without this.'),
37:('unaffected',[],['remote/job.py:255 already passes every Result argument by keyword; qobj_id is accepted through **kwargs at 2.5.2'],'No change needed.'),
43:('unaffected',[],['the client does not call SolovayKitaev directly; recursion_degree comes from the plugin default'],'See BC 51 for the SK plugin changes.'),
47:('environment_checked',[],['grep for qpy in the client: no matches'],'The client does not use QPY.'),
48:('environment_checked',['pyproject.toml','uv.lock'],['sandbox python is 3.12; qiskit 2.5.2 requires >=3.10'],'requires-python raised to >=3.10 (qiskit drops 3.9); qiskit>=2.0,<3.0; qiskit-qir-alice-bob-fork pinned 0.5.0 -> 0.6.1 (the version in /locks/new.txt, requires qiskit>=2.4). uv.lock regenerated with uv lock --exclude-newer 2026-09-28T12:51:07+02:00 inside the sandbox, not hand-edited.'),
51:('repaired',[Q+'plugins/sk_synthesis.py',Q+'plugins/state_preparation.py'],['GateSequence only lives in qiskit._accelerate at 2.5.2; the SolovayKitaevSynthesis plugin rejects basic_approximations together with basis_gates (2.5.2 source, solovay_kitaev_synthesis.py)'],'GateSequence was only a return annotation of a memoized helper. The SK plugin now builds and caches approximations itself from sk_basis_gates (1-qubit gates) + depth, so that helper and generate_basic_approximations are gone; CustomUnitarySynthesis hands them to the plugin and gives the default plugin the pass basis gates plus rz/sx and no target. Several of these breaks were found only by running validation.'),
}
for e in r['entries']:
    i=e['bc_id']
    if i in spec:
        e['status'],e['changed_files'],e['evidence'],e['notes']=spec[i]
    else:
        assert e['hit_count']==0,i
        e['status']='not_found'; e['notes']='No locator hits; nothing in the client matched during the validation investigation.'
r['extra_install_commands']=[]
r['validation']={'overall':'passed','commands':[{'command':c,'status':'passed','exec_seq':s} for c,s in zip(pre['validation_commands'],range(67,72))]}
json.dump(r,open(p,'w'),indent=2)

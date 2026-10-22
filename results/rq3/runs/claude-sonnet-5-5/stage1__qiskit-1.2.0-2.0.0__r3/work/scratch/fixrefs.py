import json,re,subprocess
L='../../library'
def find(phrase):
    out=subprocess.run(['git','-C',L,'grep','-lE',phrase,'2.0.0','--','releasenotes/notes/2.0','releasenotes/notes/1.3','releasenotes/notes/1.2'],capture_output=True,text=True).stdout.split()
    return [o.split(':',1)[1] for o in out]
P={
"remove-assemble-*":"assemble. function and related capabilities",
"remove-qobj-*":"Qobj. structure and related classes, deprecated in Qiskit v1.2.0",
"remove-backend-v1-*":"BackendV1. model has been removed",
"remove-fake-backends-v1-*":"All fake backend classes based on the deprecated",
"remove-providers-*":"Provider. and ..ProviderV1",
"remove-primitives-v1-*":"Primitive V1 implementations and V1-exclusive non-versioned type aliases, deprecated in",
"remove-pulse-*":"Qiskit Pulse has been completely removed",
"remove-result-mitigation-*":"qiskit.result.mitigation. module has been removed",
"remove-classicalfunction-*":"classicalfunction. module has been removed",
"remove-stochastic-swap-*":"StochasticSwap. transpiler pass, and its associated",
"remove-cxcancellation-*":"CXCancellation. pass has been removed",
"remove-legacy-scheduling-*":"legacy scheduling passes",
"remove-condition-*":"deprecated methods for :class:.~qiskit.circuit.Instruction. and :class:..Gate.: ..c_if",
"remove-instruction-duration-*":"deprecated attributes for :class:.~qiskit.circuit.Instruction. and :class:..Gate.",
"remove-quantumcircuit-internal-*":"cbit_argument_conversion",
"fix-measure-active-*":"measure_active. has changed the name",
"remove-backend-properties-*":"BackendProperties. object in the transpilation",
"remove-transpile-args-*":"instruction_durations. *$|timing_constraints. *$",
"transpile-default-opt-level-*":"default ..optimization_level.. used by the",
"directionality-*":"respect :class:..Target. gate directionality",
"remove-dagnode-dag-*":"DAGNode. ..dag.. argument has been removed",
"remove-sort-key-*":"DAGNode.sort_key",
"bit-register-rust-*":"can no longer be\\s*$|no longer guaranteed to be comparable",
"remove-deprecate-function-*":"deprecate_function. and ..deprecate_arguments",
"remove-add-control-*":"add_control. has been removed",
"remove-basicsimulator-config-*":"run_experiment. method of",
"remove-pulse-calibrations":"calibrations. property has been removed",
}
d=json.load(open('../bc_final_list.json'))
miss=set()
for b in d['breaking_changes']:
    new=[]
    for r in b['Reference']:
        m=re.match(r'releasenotes/notes/2\.0/|^R20',r)
        if r.startswith('releasenotes/notes/2.0/'):
            key=r.split('/')[-1].split(' (')[0]
            sect=r[r.find(' ('):] if ' (' in r else ''
            ph=P.get(key)
            if ph:
                fs=find(ph)
                if fs: new+= [f+sect for f in fs[:2]]; continue
            miss.add(key); 
            new.append('UNRESOLVED:'+r)
        else: new.append(r)
    b['Reference']=new
json.dump(d,open('../bc_final_list.json','w'),indent=2)
print(sorted(miss))

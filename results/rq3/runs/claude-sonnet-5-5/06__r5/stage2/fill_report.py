import json
p='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/06__r5/stage2/repair_report.json'
r=json.load(open(p))
E={e['bc_id']:e for e in r['entries']}
def s(i,st,files,ev,note):
    E[i].update(status=st,changed_files=files,evidence=ev,notes=note)
for i in E:
    if E[i]['hit_count']==0: s(i,'not_found',[],[],'No locator hits and no usage found in client.')
s(1,'unaffected',[],['hamiltonian/h2.py:26 and main.py:364'],'Low-confidence hits are variables/attributes named hamiltonian (problem.hamiltonian, mapper results), not QuantumCircuit.hamiltonian() calls.')
s(2,'repaired',['model.py'],['BC 2 adaptation: cnot -> cx'],'ansatz_custom.cnot(...) -> ansatz_custom.cx(...) in model.py.')
s(11,'repaired',['main.py','vqe/custom_vqe.py','conf/search/h2.yaml','conf/search/kagome.yaml','requirements.txt'],['BC 11 adaptation: qiskit.algorithms -> qiskit_algorithms; qiskit-algorithms==0.3.0 in lock'],'Imports moved to qiskit_algorithms (MinimumEigensolverResult from minimum_eigensolvers); SPSA hydra targets updated in conf; qiskit-algorithms added to requirements.')
s(12,'repaired',['hamiltonian/h2.py','hamiltonian/kagome.py','main.py','vqe/custom_vqe.py'],['BC 12 migration guide: opflow -> quantum_info'],'PauliSumOp -> SparsePauliOp (qiskit-nature 0.7 mappers return it), PauliSumOp.permute -> SparsePauliOp.apply_layout, OperatorBase -> BaseOperator, unused opflow I import removed.')
s(13,'repaired',['main.py'],['BC 13 adaptation: algorithm_globals from qiskit_algorithms.utils'],'Import switched to qiskit_algorithms.utils.')
s(15,'repaired',['conf/search/h2.yaml','conf/search/kagome.yaml','requirements.txt'],['BC 15 adaptation: use qiskit_ibm_runtime.fake_provider; validation run h2/kagome'],'Config-only hits (hydra _target_ FakeCasablanca/FakeGuadalupe, V1 devices) moved to qiskit_ibm_runtime.fake_provider; qiskit-ibm-runtime==0.24.0 added to requirements. Python FakeBackend type imports from qiskit still resolve.')
s(40,'unaffected',[],['model.py:103'],'transpile() is called with one circuit and scalar arguments, no per-circuit lists.')
for i in (10,16,35,44,45,46):
    s(i,'environment_checked',[],[],'Environment/behavioural note; no client config or code depends on it. Python 3.10 in sandbox satisfies runtime requirements; validation runs pass.')
r['validation']={'overall':'passed','commands':[
 {'command':'cd /w/hamiltonian && python -c "import h2"','status':'passed','exec_seq':20},
 {'command':'cd /w/hamiltonian && python -c "import kagome"','status':'passed','exec_seq':21},
 {'command':'cd /w/vqe && python -c "import custom_vqe"','status':'passed','exec_seq':22},
 {'command':'cd /w && python main.py search=h2 search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2','status':'passed','exec_seq':23},
 {'command':'cd /w && python main.py search=kagome search.epochs=2 search.warmup_epochs=1 search.qas.ea_gens=1 search.qas.n_experts=2 search.qas.ea_pop_size=2','status':'passed','exec_seq':24}]}
json.dump(r,open(p,'w'),indent=2)

import json, sys
path = sys.argv[1]
r = json.load(open(path))
NF = ("No client reference to the removed/changed names (name scan over .py/.ipynb/.md/.txt/.toml/.cfg/.yml/.yaml "
      "in the client; locator reported no hits for this BC).")
notes = {}
ev = {}
def put(i, status, files=(), evidence=(), note=""):
    notes[i] = (status, list(files), list(evidence), note)
for i in list(range(0, 21)) + [22, 26, 27, 28, 29, 30, 31, 35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48]:
    put(i, "not_found", evidence=[NF])
put(44, "not_found", evidence=[NF], note="The only 'control' match is a PyZX gate attribute name in zxpass/zxpass.py; no Gate.control or XGate.control call.")
put(41, "not_found", evidence=[NF], note="The only 'draw' matches are circuit .draw() calls, not the timeline drawer.")
put(3, "not_found", evidence=[NF], note="'target' matches are unrelated attribute names, not Target calibration methods.")
put(21, "repaired", files=["zxpass/zxpass.py", "test/test_zxpass.py"],
    evidence=["Baseline validation (before any edit): 19/19 tests fail, zxpass/zxpass.py:250 AttributeError: '_SingletonC3SXGate' object has no attribute 'condition'.",
              "Qiskit 2.3.1 in sandbox: IfElseOp.condition exists; a conditioned op is an 'if_else' node whose body holds the gate (probe seq 7)."],
    note="Locator reported 0 hits (the receiver `gate = node.op` is untraced), so the affected sites were found by validation and a name grep. Fix: _try_convert_conditional and _dag_to_circuits_and_nodes now recognise IfElseOp and read the gate from its body; the measure/reset guards no longer test for a condition (a conditional op is never named measure/reset in 2.x). Tests: the `op.condition is not None` predicates are now isinstance(op, IfElseOp).")
put(23, "repaired", files=["zxpass/zxpass.py", "test/test_zxpass.py"],
    evidence=["Locator: 9 hits (8 untraced `.c_if` in test/test_zxpass.py, 1 at zxpass/zxpass.py:321).",
              "Qiskit 2.3.1 in sandbox: hasattr(Instruction, 'c_if') is False; hasattr(QuantumCircuit, 'if_test') is True (probe seq 7)."],
    note="_recover_conditional_gate builds IfElseOp((creg, value), body) instead of c_if. Test constructions use `with qc.if_test((c, v)):`. Assertions on the recovered op now check name 'if_else' and that its single body op is the original gate (same strictness as before). Dependency declaration: requirements.txt qiskit~=1.1.0 -> qiskit~=2.3.1 (policy update; not a BC-specific file).")
put(24, "unaffected", evidence=["Locator hits: benchmarking/run_benchmarks.py:41,43; benchmarking/examine_benchmark_circuit.ipynb:26; zx_transpiler_pass_demo.ipynb:34. Each call passes only basis_gates, optimization_level and/or optimization_method.",
    "No client call passes instruction_durations or timing_constraints."])
put(25, "unaffected", evidence=["Same transpile call sites: no inst_map, backend_properties, backend_prop or Target.from_configuration use.",
    "zxpass/plugin.py imports PassManagerConfig only for a type annotation and does not construct it."])
put(32, "unaffected", evidence=["Every executable transpile call passes optimization_level explicitly (3 in run_benchmarks.py and both notebooks).",
    "zxpass/plugin.py ZXPlugin.pass_manager ignores optimization_level."],
    note="README.md line 47 (transpile(qc, optimization_method=\"zxpass\")) relies on the default. It is documentation and is not executed by validation; left unchanged.")
put(33, "unaffected", evidence=["All transpile call sites pass optimization_level=3 explicitly, so the level-0 routing default is not reached."])
put(34, "unaffected", evidence=["Transpile call sites run on circuits that start in |0> (QASMBench circuits; the notebook's 5-qubit circuit). The default qubits_initially_zero=True is correct for them, so no argument needs passing."])
put(39, "unaffected", evidence=["zx_transpiler_pass_demo.ipynb cell 1 `qc.draw(output='mpl', style='clifford')` has no idle_wires argument.",
    "Sandbox probe seq 9 and seq 24: default and idle_wires=True render identically (text) for the notebook circuit, its transpiled version and the ZXPass output; all 5 qubits are used and no layout is set."],
    note="Checked with text rendering as a proxy for the mpl output. The notebook is not executed by validation.")
put(49, "environment_checked", evidence=["pyproject.toml requires-python = \">=3.10\"; sandbox interpreter is Python 3.12.15 (probe seq 17); install and validation ran on it."])
put(50, "environment_checked", evidence=["Sandbox `uname -m` = x86_64 (probe seq 17)."])
put(51, "environment_checked", evidence=["No sympy, symengine or dateutil reference in the client (name scan).", "/locks/new.txt pins python-dateutil==2.9.0.post0 explicitly."])
put(52, "repaired", files=["zxpass/zxpass.py"],
    evidence=["Validation seq 10 (validation-1.out): AttributeError: attribute 'cregs' of 'qiskit._accelerate.circuit.DAGCircuit' objects is not writable at zxpass/zxpass.py:343 (original `dag.cregs = ...` and `dag.qregs = ...`).",
              "Sandbox probe seq 12: add_creg/add_qreg accept bits already present, and the registers are then readable through cregs/qregs."],
    note="The locator cannot find this; it was found by validation. The DAG attributes are read-only in the Rust model, which is the BC's 'object mutation' change. _recover_dag now registers the same registers with add_creg/add_qreg, keeping the bit order. No `is` comparisons on bits exist in the client.")
out = []
for e in r["entries"]:
    i = e["bc_id"]
    st, files, evid, note = notes[i]
    e["status"] = st
    e["changed_files"] = files
    e["evidence"] = evid
    e["notes"] = note
    out.append(e)
r["entries"] = out
r["extra_install_commands"] = []
r["validation"] = {
    "overall": "failed",
    "commands": [{"command": "cd /w && python -m pytest -q -p no:cacheprovider", "status": "failed", "exec_seq": 30}],
}
json.dump(r, open(path, "w"), indent=2)
from collections import Counter
print(Counter(e["status"] for e in out))

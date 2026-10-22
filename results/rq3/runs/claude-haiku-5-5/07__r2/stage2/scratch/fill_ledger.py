import json, sys

ledger_path, seq = sys.argv[1], int(sys.argv[2])
r = json.load(open(ledger_path))
by_id = {e["bc_id"]: e for e in r["entries"]}

LOC = "stage2/locate-run.json (complete, 0 hits)"
SUP = "stage2/supplemental-run.json (0 text candidates)"


def set_entry(bc_id, status, hits, changed, evidence, notes):
    e = by_id[bc_id]
    e.update(status=status, hit_count=hits, changed_files=changed, evidence=evidence, notes=notes)


# Not found: complete AST locate run, no text candidates.
NOT_FOUND = {
    0: "BackendV1 (qiskit.providers) is not used in the client; grep for BackendV1 is empty.",
    1: "qiskit.providers.models is not imported by the client.",
    2: "BackendV2Converter / convert_to_target are not used.",
    3: "Provider / ProviderV1 base classes are not subclassed or imported.",
    4: "V1 fake backends (qiskit.providers.fake_provider) are not used.",
    5: "Primitive V1 Estimator/Sampler and Backend* aliases are not used.",
    6: "init_circuit / init_observable / final_measurement_mapping are not used.",
    7: "StochasticSwap is not used.",
    8: "CXCancellation is not used.",
    9: "ASAP/ALAP schedule, DynamicalDecoupling, AlignMeasures are not used.",
    10: "ConvertConditionsToIfOps is not used.",
    11: "Pulse-calibration transpiler passes are not used.",
    12: "qiskit.pulse and qiskit.visualization.pulse_drawer are not used (grep empty).",
    13: "qiskit.compiler.assemble / schedule / sequence are not used.",
    16: "Instruction.duration / Instruction.unit are not used (no text candidates).",
    17: "Instruction constructor duration/unit arguments are not passed.",
    18: "QuantumCircuit internal helpers (cast, cls_instances, ...) are not used.",
    19: "QuantumCircuit/DAGCircuit calibration members are not used.",
    20: "DAGNode.sort_key is not used.",
    21: "DAGOpNode constructor 'dag' argument is not passed.",
    23: "generate_preset_pass_manager removed arguments are not passed.",
    24: "Target.from_configuration is not called.",
    25: "Target calibration API is not used.",
    26: "BackendV2 pulse accessors are not used.",
    27: "GenericBackendV2 is not used.",
    28: "BasicSimulator.configuration / run_experiment are not used.",
    29: "qiskit.circuit.classicalfunction is not imported.",
    30: "PhaseOracle is not used.",
    31: "qiskit.circuit.add_control is not used.",
    34: "generate_routing_passmanager is not used.",
    35: "Backend-properties arguments of transpiler passes are not passed.",
    36: "SolovayKitaev is not used.",
    37: "PadDynamicalDecoupling is not used.",
    38: "PadDelay is not used.",
    39: "ProductFormula atomic_evolution callables are not used.",
    40: "LieTrotter / SuzukiTrotter are not used.",
    41: "QuantumVolume is not used.",
    42: "excitation_preserving / ExcitationPreserving are not used.",
    43: "qs_decomposition is not used.",
    44: "DAGCircuit.control_flow_op_nodes is not used.",
    45: "BlueprintCircuit.copy_empty_like is not used.",
    46: "QuantumCircuit.measure_active is not used.",
    48: "Gate.control / QuantumCircuit.control with annotated=True are not used.",
    49: "VF2Layout / VF2PostLayout are not used.",
    50: "No write to DAGOpNode.op anywhere in the client (grep for '.op =' is empty).",
    53: "qpy.dump is not used.",
    54: "qpy.dump is not used.",
}
for bc, note in NOT_FOUND.items():
    set_entry(bc, "not_found", 0, [], [LOC, SUP], note)

set_entry(22, "unaffected", 4, [],
    [LOC, "benchmarking/run_benchmarks.py:41,43; benchmarking/examine_benchmark_circuit.ipynb (cell 5); zx_transpiler_pass_demo.ipynb (cell 5)"],
    "transpile() is called only with basis_gates, optimization_level and optimization_method. None of inst_map, backend_properties, instruction_durations or timing_constraints is passed, and no call uses 4+ positional arguments, so the parameter removals and index shifts do not apply.")

set_entry(32, "unaffected", 4, [],
    [LOC, "benchmarking/run_benchmarks.py:41,43; notebook transpile calls"],
    "basis_gates=['u3','cx'] are standard gates, not custom gates. No backend or coupling_map is passed, so none of the new ValueError/UserWarning conflicts apply.")

set_entry(33, "unaffected", 0, [],
    ["stage1/locator2.json patterns 132-134 (call transpile omits:optimization_level): 0 hits",
     "benchmarking/run_benchmarks.py:41,43 pass optimization_level=3 explicitly"],
    "Every transpile() call in the client passes optimization_level explicitly (=3), so the changed default is never used. The pattern's zero hits are consistent with this.")

set_entry(47, "unaffected", 3, [],
    [LOC,
     "zx_transpiler_pass_demo.ipynb cell 1 (qc.draw on a QuantumCircuit with no layout)",
     "zx_transpiler_pass_demo.ipynb cell 4 (zx_qc.draw, no layout)",
     "zx_transpiler_pass_demo.ipynb cell 5 (opt_qc.draw): verified in sandbox that transpile(...) without a coupling map gives layout=None, so 'auto' idle_wires hides nothing"],
    "The idle_wires default only changes output for circuits that have a layout. None of the drawn circuits has one. The AST locator found only cell 1; cells 4 and 5 were found by reading the notebook, because the locator does not trace transpile() return values.")

set_entry(51, "unaffected", 10, [],
    [LOC, "zxpass/zxpass.py:182-286 (reads of node.op / gate attributes only)"],
    "The client reads DAG node operations and never mutates them in place (no writes to .op or .params), so the copy semantics do not change behaviour.")

set_entry(52, "unaffected", 8, [],
    [SUP, "zxpass/zxpass.py:191-286 (.params reads)",
     "zxpass/zxpass.py:250-256: UnitaryGate is not in qiskit_gate_table and returns early before any params read"],
    "The client reads .params only for gates in qiskit_gate_table. UnitaryGate is not in that table, so the matrix-in-params change is never reached.")

set_entry(14, "manual", 8, [],
    ["zxpass/zxpass.py:321 qiskit_gate.c_if(creg, ...) in _recover_conditional_gate",
     "test/test_zxpass.py:199,226,256,283,311,328,352 (qc.<gate>(...).c_if(c, v))",
     "pytest: 14 failures 'InstructionSet' object has no attribute 'c_if' (stage2/diag_tb_line.txt)"],
    "Decision needed; not repaired. c_if has no equivalent for plain gates in 2.x; the only replacement is IfElseOp (if_test). The 7 test circuits and the ZX pass's ConditionalGate conversion depend on c_if. Fixing this means choosing a design and rewriting test assertions, which needs your decision. See the report for options.")

set_entry(15, "manual", 13, [],
    ["zxpass/zxpass.py:183,233,242,250,256 (gate.condition reads; 250 raises on every operation)",
     "test/test_zxpass.py:215,244,247,271,274,300,303,369 (node.op.condition reads)",
     "pytest: 12 'has no attribute condition' failures at zxpass/zxpass.py:250 (stage2/diag_tb_line.txt)"],
    "Decision needed; not repaired. Instruction.condition is gone, so the pass fails on the first operation of any circuit, which is why all 19 tests fail. The only faithful replacement is to read IfElseOp, which changes what the pass does. Same decision as BC 14. Not patched with a shim: getattr(gate, 'condition', None) would silently treat conditional gates as unconditional.")

set_entry(55, "environment_checked", 0, ["requirements.txt"],
    ["pyproject.toml requires-python >=3.10", "sandbox: Python 3.12.15 (x86_64, 64-bit)",
     "requirements.txt: qiskit~=1.1.0 -> qiskit~=2.3.1 (policy update)"],
    "pyproject requires-python >=3.10 is satisfied by the sandbox Python 3.12. The requirements.txt declaration of qiskit was updated to admit 2.3.1 as the update policy requires.")
set_entry(56, "environment_checked", 0, [],
    ["sandbox: platform.machine()=x86_64, 64-bit", "classifiers in pyproject.toml list no 32-bit target"],
    "The client declares no 32-bit platform and the sandbox is 64-bit x86_64, so the removed 32-bit wheels do not apply.")
set_entry(57, "environment_checked", 0, [],
    ["requirements.txt does not declare sympy", "sandbox: sympy is not installed"],
    "The client does not depend on sympy directly, and the new environment does not install it.")
set_entry(58, "environment_checked", 0, [],
    ["requirements.txt does not declare python-dateutil", "sandbox: python-dateutil 2.9.0.post0 present (transitive)"],
    "The client does not declare python-dateutil. Any copy in the environment is transitive and the client does not import it.")
set_entry(59, "environment_checked", 0, [],
    ["requirements.txt does not declare symengine", "sandbox: symengine is not installed"],
    "The client does not declare symengine, and it is not installed in the new environment.")
set_entry(60, "environment_checked", 0, [],
    ["requirements.txt does not declare rustworkx", "sandbox: rustworkx 0.17.1 installed (>= 0.15.0)"],
    "The client does not declare rustworkx, and the installed version is above the new floor.")

r["validation"] = {
    "overall": "failed",
    "commands": [{"command": "cd /w && python -m pytest -q -p no:cacheprovider", "status": "failed", "exec_seq": seq}],
}
json.dump(r, open(ledger_path, "w"), indent=2)
print("entries:", len(r["entries"]), "statuses:", sorted({e["status"] for e in r["entries"]}))

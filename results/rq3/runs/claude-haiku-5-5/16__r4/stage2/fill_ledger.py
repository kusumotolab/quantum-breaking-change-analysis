import json
path = "stage2/repair_report.json"
report = json.load(open(path))
bc_list = json.load(open("stage1/bc_final_list.json"))["breaking_changes"]
types = {b["Id"]: b["Changed_object"].get("type") for b in bc_list}
hits = json.load(open("stage2/locate-run.json"))["hits_per_bc"]

SCHED = "src/cutqc2/cutqc/helper_functions/schedule.py"
TESTHWEA = "src/cutqc2/cutqc/qcg/utils/testhwea.py"
TRANSPILE_FILES = [SCHED, TESTHWEA]
CALL_HITS = "schedule.py:115, 281, 287; testhwea.py:12"
LOCATE_EV = "py_locate complete run (stage2/locate-run.json): complete=true, no unparsed/unsupported/star-import files"

special = {
    7: dict(status="manual", hit_count=2, changed_files=[], evidence=[
        "schedule.py:9 'from qiskit.compiler import transpile, assemble'",
        "schedule.py:126 assemble(job_circuits, ...) building a Qobj for device.run / Aer run"],
        notes="Affected: qiskit 2.1.1 has no compiler.assemble, so schedule.py cannot import. Not edited: the Stage-1 adaptation (pass circuits to backend.run()) depends on the client's device backend (device_info['device'] from ibmq_functions.get_device_info, a legacy IBMQ backend) which cannot be exercised in this sandbox, and RequireInfoFlag is set. schedule.py is not imported by any validation command. Decision needed: how device jobs should be submitted."),
    36: dict(status="unaffected", hit_count=4, changed_files=[], evidence=[CALL_HITS + " call transpile() without instruction_durations / timing_constraints"],
        notes="Locator hits are the transpile() call sites; none passes the removed arguments, so the change does not apply."),
    37: dict(status="unaffected", hit_count=4, changed_files=[], evidence=[CALL_HITS + " call transpile() without inst_map / backend_properties",
        "py_locate: 0 hits for PassManagerConfig.__init__ and Target.from_configuration"],
        notes="No call passes inst_map or backend_properties and the PassManagerConfig/Target.from_configuration patterns have no hits."),
    47: dict(status="repaired", hit_count=4, changed_files=TRANSPILE_FILES, evidence=[CALL_HITS,
        "Stage-1 BC 47 adaptation: pass optimization_level=1 to keep the previous output"],
        notes="Each transpile() call without optimization_level now passes optimization_level=1 (schedule.py at the three sites, testhwea.py at line 12), keeping the 1.2.4 default. Formatting follows the file."),
    48: dict(status="repaired", hit_count=4, changed_files=TRANSPILE_FILES, evidence=[CALL_HITS,
        "Stage-1 BC 48 adaptation: pass qubits_initially_zero=False to keep the earlier behaviour",
        "sandbox: inspect.signature(qiskit.transpile) on 2.1.1 includes qubits_initially_zero and optimization_level"],
        notes="Same four call sites now pass qubits_initially_zero=False alongside optimization_level=1."),
    60: dict(status="repaired", hit_count=1, changed_files=["src/cutqc2/qiskit_to_cudaq.py"], evidence=[
        "qiskit_to_cudaq.py:45 read of instr.params",
        "sandbox on qiskit 2.1.1: UnitaryGate CircuitInstruction.params == [] while operation.params == [ndarray]; for H both are []"],
        notes="Changed instr.params to instr.operation.params, which matches the 1.2.4 CircuitInstruction.params for every operation (it carries the unitary matrix). Adds a one-line comment explaining why. Covered by tests/test_qiskit_to_cudaq.py, which is collected in the validation command."),
    61: dict(status="environment_checked", hit_count=0, changed_files=[], evidence=[
        "pyproject.toml requires-python >=3.12; sandbox version probe: Python 3.12.15"],
        notes="Client requires Python 3.12, above the 3.9 floor. Not affected."),
    62: dict(status="environment_checked", hit_count=0, changed_files=[], evidence=[
        "pyproject.toml classifiers: Operating System :: POSIX :: Linux only"],
        notes="Client declares Linux only; no i686 or 32-bit Windows target. Not affected."),
    63: dict(status="environment_checked", hit_count=0, changed_files=[], evidence=[
        "grep of src/ and tests/ for array_to_latex, TemplateOptimization, sympify, SparsePauliOp, simplify, latex drawing: no matches"],
        notes="Client uses none of the sympy-dependent functions. sympy==1.14.0 is installed explicitly by the lock file install command. Not affected."),
    64: dict(status="environment_checked", hit_count=0, changed_files=[], evidence=[
        "grep of src/ and tests/ for qpy and symengine: no matches"],
        notes="Client does not load QPY v10-v12 payloads and does not import symengine. Not affected."),
    65: dict(status="environment_checked", hit_count=0, changed_files=[], evidence=[
        "grep of src/ and tests/ for dateutil: no matches"],
        notes="Client does not import dateutil. Not affected."),
    66: dict(status="environment_checked", hit_count=0, changed_files=[], evidence=[
        "grep of src/ and tests/ for Bit/Register subclasses: none",
        "sandbox on qiskit 2.1.1: QuantumRegister(2), ClassicalRegister(1), Qubit(), Clbit() construct successfully"],
        notes="Client has no Bit or Register subclasses. It constructs Qubit(...) and QuantumRegister(...) directly (about 39 sites); those constructors still work on 2.1.1, so the record's 'instantiated directly' claim is not borne out for the forms used. Not affected by this check."),
}

entries = []
for bc_id in sorted(types):
    if bc_id in special:
        e = dict(bc_id=bc_id, **special[bc_id])
    else:
        n = hits.get(str(bc_id), 0)
        if n:
            raise SystemExit(f"BC {bc_id} has {n} hits but no disposition written")
        e = dict(bc_id=bc_id, status="not_found", hit_count=0, changed_files=[],
                 evidence=[LOCATE_EV], notes="No locator hits for this BC's patterns; nothing to edit.")
    entries.append(e)
report["entries"] = entries
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "failed",
    "commands": [
        {"command": 'cd /w && python -c "import cutqc2.core.cut_circuit"', "status": "failed", "exec_seq": 16},
        {"command": 'cd /w && python -c "import cutqc2.core.dag"', "status": "failed", "exec_seq": 17},
        {"command": 'cd /w && python -c "import cutqc2.io.h5"', "status": "failed", "exec_seq": 18},
        {"command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_cudaq.py tests/test_cut_circuit.py --deselect tests/test_cut_circuit.py::test_cut_circuit_figure4_cut --deselect tests/test_cut_circuit.py::test_cut_circuit_figure4_to_file --deselect tests/test_cut_circuit.py::test_cut_circuit_find_cuts tests/test_dag.py tests/test_dynamic_definition.py tests/test_misc.py tests/test_qiskit_to_cudaq.py tests/test_reconstruction.py tests/test_subcircuit_combinations.py", "status": "failed", "exec_seq": 19},
    ],
}
json.dump(report, open(path, "w"), indent=2)
from collections import Counter
print(Counter(e["status"] for e in entries))

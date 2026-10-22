import json
import sys

report_path = sys.argv[1]
report = json.load(open(report_path))

NOT_FOUND_GREP = "grep of src/ and tests/: no reference to the removed API"

E = {}  # bc_id -> (status, changed_files, evidence, notes)

E[0] = (
    "manual",
    [],
    [
        "sandbox seq 12: `from qiskit.compiler import assemble` -> ImportError in qiskit 2.1.1",
        "locate-run hits: schedule.py:9 (import) and schedule.py:126 (assemble call, pre-edit line numbers)",
    ],
    "Affected, no evidence-backed replacement. schedule.py:9 imports assemble from qiskit.compiler, which fails at import. "
    "The assemble(job_circuits, backend=..., shots=..., memory=True) call builds a Qobj that is submitted to device.run(); "
    "the BC gives no code mapping (the 2.0 note says Qobj conversion is 'no longer necessary' but this path submits the Qobj, "
    "so replacing it is a restructure, not a Before->After). Left unedited rather than guessed. "
    "Not on the validation import path (nothing imports cutqc2.cutqc.helper_functions.schedule), so the declared validation passes without it. "
    "Stage 2 is not complete until this legacy IBMQ submission path is migrated or the owner decides its fate.",
)

for i in (1, 2, 3, 4, 5, 6):
    E[i] = (
        "not_found",
        [],
        [NOT_FOUND_GREP + " (pulse / calibration / instruction_schedule_map / *_channel names)"],
        "",
    )
E[1] = ("not_found", [], [NOT_FOUND_GREP + " (qiskit.pulse, pulse_drawer)"], "")

for i in (7, 8, 9):
    E[i] = (
        "not_found",
        [],
        [NOT_FOUND_GREP + " (.condition, .duration, .unit, c_if, condition_bits; Instruction( constructions)"],
        "",
    )

E[10] = ("not_found", [], [NOT_FOUND_GREP + " (cast, cbit_argument_conversion, qbit_argument_conversion, cls_instances, cls_prefix)"], "")
E[11] = ("not_found", [], [NOT_FOUND_GREP + " (add_control)"], "")

E[12] = (
    "repaired",
    ["src/cutqc2/core/dag.py", "tests/test_dynamic_definition.py"],
    [
        "pre-edit: sandbox seq 7 and 9 -> ModuleNotFoundError: qiskit.circuit.quantumregister",
        "sandbox seq 11: `from qiskit.circuit import Qubit, QuantumRegister` works in 2.1.1",
        "post-edit: validation seq 21-24 pass",
    ],
    "Module path qiskit.circuit.quantumregister is gone; the names are re-exported from qiskit.circuit. "
    "Edited import lines: tests/test_dynamic_definition.py:2 (located, hit_count 3) and src/cutqc2/core/dag.py:2 (not located). "
    "dag.py:2 was missed by the locator because the BC 12 patterns name only the four classes, not Qubit, while the BC's module-path rule covers every name imported from the path. "
    "Stage-1 pattern recall gap, recorded here; the pattern file was not changed (Stage 2 does not re-mine).",
)

for i in (13, 14, 15):
    E[i] = (
        "not_found",
        [],
        [NOT_FOUND_GREP + " (V1 primitives, BaseEstimator/BaseSampler, primitives.utils helpers); tests use V2 StatevectorSampler, which exists in 2.1.1 and passes"],
        "",
    )

for i in range(16, 26):
    E[i] = ("not_found", [], [NOT_FOUND_GREP + " (BackendV1 family, providers, passes and schedule/calibration builders)"], "")

E[26] = (
    "unaffected",
    [],
    ["locate-run hits: schedule.py (transpile calls, 3) and qcg/utils/testhwea.py:12"],
    "The four located transpile calls pass at most backend and basis-gate positional arguments and none of inst_map, "
    "backend_properties, instruction_durations or timing_constraints, so the removed keywords cannot be hit.",
)

E[27] = (
    "unaffected",
    [],
    ["locate-run hits: schedule.py (transpile calls, 3) and qcg/utils/testhwea.py:12"],
    "No located call passes a positional argument past basis_gates. Calls are transpile(qc, backend=...), "
    "transpile(mapped_circuit, backend), and transpile(circ, simulator).",
)

E[28] = (
    "repaired",
    ["src/cutqc2/cutqc/helper_functions/schedule.py", "src/cutqc2/cutqc/qcg/utils/testhwea.py"],
    [
        "sandbox seq 12: qiskit 2.1.1 transpile signature includes qubits_initially_zero",
        "locate-run hits: schedule.py (3) and testhwea.py:12",
    ],
    "The BC adds a behaviour change with an unchanged call signature. Added qubits_initially_zero=False to the four "
    "transpile calls (schedule.py transpilation path, ibmq path, and the simulator transpile; testhwea.py:12) to keep the 1.2.4 behaviour. "
    "This is the conservative pre-upgrade option repair.md allows. These files are not imported by the validation commands; "
    "the edits are verified by reading and by the import checks.",
)

for i in (29, 30, 31, 32):
    E[i] = ("not_found", [], [NOT_FOUND_GREP + " (generate_routing_passmanager, SolovayKitaev, qpy.dump)"], "")

E[33] = (
    "unaffected",
    [],
    [
        "grep (not located: untraced receiver): cut_circuit.py:59 unlabeled_circuit.draw(output='text', fold=-1); qcg/Supremacy/Qgrid_Sycamore.py:113,122 and Qgrid_original.py:121,130 .draw(...) without idle_wires",
        "grep: no 'layout' in cut_circuit.py; no transpile/layout in the Qgrid files",
    ],
    "The 2.0 change hides idle wires only for circuits with a layout (BC description). The drawn circuits are built, not transpiled, "
    "so the 'auto' default draws the same wires as True. Not edited. hit_count 0 is the locator's count, which missed these untraced-receiver calls.",
)

for i in (34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47):
    E[i] = ("not_found", [], [NOT_FOUND_GREP], "")

E[48] = (
    "environment_checked",
    [],
    ["sandbox seq 19: CPython 3.12.15", "requires-python >=3.12 in pyproject.toml"],
    "Client and sandbox run Python 3.12.15, above the 3.9 minimum. Nothing edited.",
)
E[49] = (
    "environment_checked",
    [],
    ["sandbox seq 19: uname -m = x86_64 (64-bit)", "sandbox seq 20: qiskit 2.1.1 is a manylinux x86_64 wheel"],
    "Environment is 64-bit Linux. Nothing edited.",
)
E[50] = (
    "environment_checked",
    [],
    ["sandbox seq 20: qiskit-2.1.1.dist-info/WHEEL tag cp39-abi3-manylinux_2_17_x86_64 (prebuilt wheel)", "sandbox seq 3: cutqc2 editable install is setuptools-only"],
    "No source build of qiskit occurred in this environment, so no Rust toolchain is needed here. Nothing edited.",
)
E[51] = (
    "environment_checked",
    [],
    ["sandbox seq 19: sympy 1.14.0, symengine 0.13.0, python-dateutil 2.9.0.post0 installed", "requirements.txt:118,140,141 declare them"],
    "The client declares sympy, symengine and python-dateutil directly in requirements.txt, and all three are installed in the sandbox. "
    "src/ and tests/ import none of them. Nothing edited.",
)

for entry in report["entries"]:
    status, changed, evidence, notes = E[entry["bc_id"]]
    entry["status"] = status
    entry["changed_files"] = changed
    entry["evidence"] = evidence
    entry["notes"] = notes

report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [
        {"command": 'cd /w && python -c "import cutqc2.core.cut_circuit"', "status": "passed", "exec_seq": 21},
        {"command": 'cd /w && python -c "import cutqc2.core.dag"', "status": "passed", "exec_seq": 22},
        {"command": 'cd /w && python -c "import cutqc2.io.h5"', "status": "passed", "exec_seq": 23},
        {
            "command": "cd /w && python -m pytest -q -p no:cacheprovider -o addopts= tests/test_cudaq.py tests/test_cut_circuit.py --deselect tests/test_cut_circuit.py::test_cut_circuit_figure4_cut --deselect tests/test_cut_circuit.py::test_cut_circuit_figure4_to_file --deselect tests/test_cut_circuit.py::test_cut_circuit_find_cuts tests/test_dag.py tests/test_dynamic_definition.py tests/test_misc.py tests/test_qiskit_to_cudaq.py tests/test_reconstruction.py tests/test_subcircuit_combinations.py",
            "status": "passed",
            "exec_seq": 24,
        },
    ],
}

json.dump(report, open(report_path, "w"), indent=2)
print("updated", report_path, len(report["entries"]), "entries")

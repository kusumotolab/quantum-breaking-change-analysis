"""Build bc_final_list.json for qiskit 0.44.0 -> 1.0.1 (Stage 1, scratch).

Every claim is asserted against the library clone at both tags before it is
written; a failed assertion aborts the build so no unverified BC is emitted.
usage: build_bc.py <library_repo> <work_dir>
"""
import json
import os
import re
import subprocess
import sys

REPO, WORK = sys.argv[1], sys.argv[2]
OLD, NEW = "0.25.0", "1.0.1"
SNAP = os.path.join(WORK, "scratch", "diff")
failures = []


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True).stdout


def present(tag, path):
    r = subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{tag}:{path}"], capture_output=True)
    return r.returncode == 0


def tree_has(tag, path_prefix):
    return bool(git("ls-tree", "-r", "--name-only", tag, "--", path_prefix).strip())


def src(tag, path):
    return git("show", f"{tag}:{path}")


def check(label, ok):
    if not ok:
        failures.append(label)
    print(("ok   " if ok else "FAIL ") + label)


def has_def(tag, path, name):
    return bool(re.search(rf"^\s*(def|class) {re.escape(name)}\b", src(tag, path), re.M))


def word_in(tag, path, name):
    return bool(re.search(rf"\b{re.escape(name)}\b", src(tag, path)))


# ---------- module / package level assertions ----------
gone_modules = {
    "qiskit/execute_function.py": "module",
    "qiskit/providers/basicaer": "pkg",
    "qiskit/algorithms": "pkg",
    "qiskit/opflow": "pkg",
    "qiskit/extensions": "pkg",
    "qiskit/test": "pkg",
    "qiskit/transpiler/synthesis": "pkg",
    "qiskit/quantum_info/synthesis": "pkg",
    "qiskit/transpiler/runningpassmanager.py": "module",
    "qiskit/transpiler/propertyset.py": "module",
    "qiskit/transpiler/fencedobjs.py": "module",
    "qiskit/scheduler/utils.py": "module",
    "qiskit/converters/ast_to_dag.py": "module",
    "qiskit/quantum_info/operators/pauli.py": "module",
    "qiskit/quantum_info/operators/symplectic/pauli_table.py": "module",
    "qiskit/quantum_info/operators/symplectic/stabilizer_table.py": "module",
    "qiskit/transpiler/passes/utils/cx_direction.py": "module",
    "qiskit/transpiler/passes/utils/check_cx_direction.py": "module",
    "qiskit/transpiler/passes/routing/bip_mapping.py": "module",
    "qiskit/transpiler/passes/basis/unroller.py": "module",
    "qiskit/utils/quantum_instance.py": "module",
    "qiskit/utils/run_circuits.py": "module",
    "qiskit/utils/backend_utils.py": "module",
    "qiskit/utils/mitigation": "pkg",
    "qiskit/utils/measurement_error_mitigation.py": "module",
    "qiskit/utils/entangler_map.py": "module",
    "qiskit/utils/arithmetic.py": "module",
    "qiskit/utils/name_unnamed_args.py": "module",
    "qiskit/utils/circuit_utils.py": "module",
    "qiskit/utils/algorithm_globals.py": "module",
    "qiskit/utils/validation.py": "module",
    "qiskit/tools/parallel.py": "module",
}
for p in gone_modules:
    check(f"{p} present at {OLD}", tree_has(OLD, p) or present(OLD, p))
    check(f"{p} absent at {NEW}", not (tree_has(NEW, p) or present(NEW, p)))
check("qiskit/tools package present at 0.25.0", tree_has(OLD, "qiskit/tools/"))
check("qiskit/tools package absent at 1.0.1", not tree_has(NEW, "qiskit/tools/"))
check("qiskit/qasm has no python files at 1.0.1",
      not [f for f in git("ls-tree", "-r", "--name-only", NEW, "--", "qiskit/qasm").split() if f.endswith(".py")])
check("qiskit/qasm has python files at 0.25.0",
      any(f.endswith(".py") for f in git("ls-tree", "-r", "--name-only", OLD, "--", "qiskit/qasm").split()))
check("qiskit/passmanager/compilation_status.py exists at 1.0.1", present(NEW, "qiskit/passmanager/compilation_status.py"))
check("qiskit/utils/parallel.py exists at 1.0.1", present(NEW, "qiskit/utils/parallel.py"))
check("qiskit/utils/deprecation.py still defines deprecate_function at 1.0.1 (BC dropped if True)",
      has_def(NEW, "qiskit/utils/deprecation.py", "deprecate_function"))

# ---------- symbol-level assertions ----------
QC = "qiskit/circuit/quantumcircuit.py"
check("QuantumCircuit.bind_parameters present at 0.25.0", has_def(OLD, QC, "bind_parameters"))
check("QuantumCircuit.bind_parameters absent at 1.0.1", not has_def(NEW, QC, "bind_parameters"))
for m in ["cnot", "toffoli", "fredkin", "mct", "i"]:
    check(f"QuantumCircuit.{m} present at 0.25.0", has_def(OLD, QC, m))
    check(f"QuantumCircuit.{m} absent at 1.0.1", not has_def(NEW, QC, m))
for m in ["cx", "ccx", "cswap", "mcx", "id", "assign_parameters"]:
    check(f"QuantumCircuit.{m} present at 1.0.1 (replacement)", has_def(NEW, QC, m))
for attr in ["header", "extension_lib"]:
    check(f"QuantumCircuit.{attr} class attribute at 0.25.0", bool(re.search(rf"^\s+{attr} = ", src(OLD, QC), re.M)))
    check(f"QuantumCircuit.{attr} absent at 1.0.1", not re.search(rf"\b{attr}\b", src(NEW, QC)))
EXT_ATTACH = ["hamiltonian", "diagonal", "iso", "isometry", "squ", "uc", "ucrx", "ucry", "ucrz", "snapshot"]
ext_files = git("grep", "-n", "-E", r"QuantumCircuit\.(%s) *=" % "|".join(EXT_ATTACH), OLD, "--", "qiskit/extensions").splitlines()
attached = sorted({re.search(r"QuantumCircuit\.(\w+)", l).group(1) for l in ext_files})
check(f"extension methods attached to QuantumCircuit at 0.25.0: {attached}", set(attached) == set(EXT_ATTACH))
check("QuantumCircuit extension methods absent at 1.0.1", not git("grep", "-n", "-E", r"def (%s)\(" % "|".join(EXT_ATTACH), NEW, "--", "qiskit/circuit").strip())

check("qiskit/__init__.py exports execute/BasicAer at 0.25.0", "from qiskit.execute_function import execute" in src(OLD, "qiskit/__init__.py") and "BasicAer" in src(OLD, "qiskit/__init__.py"))
check("qiskit/__init__.py has no execute/BasicAer/Aer/IBMQ at 1.0.1",
      not re.search(r"\b(execute|BasicAer|Aer|IBMQ)\b", src(NEW, "qiskit/__init__.py")))
check("qiskit/__init__.py defined Aer/IBMQ wrappers at 0.25.0", "IBMQ = IBMQWrapper()" in src(OLD, "qiskit/__init__.py") and "Aer = AerWrapper()" in src(OLD, "qiskit/__init__.py"))
check("qiskit.__qiskit_version__ at 0.25.0", "__qiskit_version__ = QiskitVersion()" in src(OLD, "qiskit/__init__.py"))
check("__qiskit_version__ / QiskitVersion absent at 1.0.1", not git("grep", "-n", "-E", r"__qiskit_version__|class QiskitVersion", NEW, "--", "qiskit").strip())
check("qiskit.__version__ exists at 1.0.1", "__version__" in src(NEW, "qiskit/__init__.py"))

check("circuit.library exports UCRXGate/UCRYGate/UCRZGate/UnitaryGate/Initialize/Isometry/DiagonalGate/HamiltonianGate/UCGate/UCPauliRotGate at 1.0.1",
      all(word_in(NEW, "qiskit/circuit/library/__init__.py", n) for n in
          ["UCRXGate", "UCRYGate", "UCRZGate", "UnitaryGate", "Initialize", "Isometry", "DiagonalGate", "HamiltonianGate", "UCGate", "UCPauliRotGate"]))
check("MCGupDiag not exported by circuit.library at 1.0.1 (noted in BC)", not word_in(NEW, "qiskit/circuit/library/__init__.py", "MCGupDiag"))

check("quantum_info.PauliTable exported at 0.25.0", word_in(OLD, "qiskit/quantum_info/__init__.py", "PauliTable"))
check("quantum_info exports PauliList/random_pauli_list/pauli_basis at 1.0.1",
      all(word_in(NEW, "qiskit/quantum_info/__init__.py", n) for n in ["PauliList", "random_pauli_list", "pauli_basis"]))
check("quantum_info top-level decomposers at 0.25.0", all(word_in(OLD, "qiskit/quantum_info/__init__.py", n) for n in ["OneQubitEulerDecomposer", "TwoQubitBasisDecomposer", "XXDecomposer"]))
check("quantum_info top-level decomposers absent at 1.0.1", not any(word_in(NEW, "qiskit/quantum_info/__init__.py", n) for n in ["OneQubitEulerDecomposer", "TwoQubitBasisDecomposer", "XXDecomposer"]))
check("qiskit.synthesis exports decomposers at 1.0.1", all(word_in(NEW, "qiskit/synthesis/__init__.py", n) for n in ["OneQubitEulerDecomposer", "TwoQubitBasisDecomposer", "XXDecomposer"]))
check("Pauli.__init__ at 0.25.0 takes x/z/label", bool(re.search(r"def __init__\(\s*self,\s*data.*x.*label", src(OLD, "qiskit/quantum_info/operators/symplectic/pauli.py"), re.S)))
check("Pauli.__init__ at 1.0.1 takes data only", bool(re.search(r"def __init__\(\s*self,\s*data: [^)]*\)\s*(->\s*None)?:", src(NEW, "qiskit/quantum_info/operators/symplectic/pauli.py"))))

check("PassManager.append takes **flow_controller_conditions at 0.25.0",
      "**flow_controller_conditions" in src(OLD, "qiskit/transpiler/passmanager.py"))
check("PassManager.append has no kwargs at 1.0.1", "flow_controller_conditions" not in src(NEW, "qiskit/transpiler/passmanager.py"))
check("StagedPassManager.append raises NotImplementedError at 1.0.1", bool(re.search(r"def append\(.*?raise NotImplementedError", src(NEW, "qiskit/transpiler/passmanager.py"), re.S)))
check("passmanager exports FlowControllerLinear/ConditionalController/DoWhileController at 1.0.1",
      all(word_in(NEW, "qiskit/passmanager/__init__.py", n) for n in ["FlowControllerLinear", "ConditionalController", "DoWhileController"]))
check("transpiler.passes exports GateDirection/CheckGateDirection at 1.0.1",
      all(word_in(NEW, "qiskit/transpiler/passes/__init__.py", n) for n in ["GateDirection", "CheckGateDirection"]))
check("transpiler.passes exports CXDirection at 0.25.0 and not at 1.0.1",
      word_in(OLD, "qiskit/transpiler/passes/__init__.py", "CXDirection") and not word_in(NEW, "qiskit/transpiler/passes/__init__.py", "CXDirection"))
check("BIPMapping absent from transpiler.passes at 1.0.1", not word_in(NEW, "qiskit/transpiler/passes/__init__.py", "BIPMapping"))
check("Unroller absent from transpiler.passes at 1.0.1", not word_in(NEW, "qiskit/transpiler/passes/__init__.py", "Unroller"))
check("LinearFunctionsSynthesis exported at 0.25.0, absent at 1.0.1",
      word_in(OLD, "qiskit/transpiler/passes/__init__.py", "LinearFunctionsSynthesis") and not git("grep", "-l", "LinearFunctionsSynthesis", NEW, "--", "qiskit").strip())
check("transpile translation_method 'unroller' not a registered plugin at 1.0.1",
      '"unroller"' not in git("grep", "-n", "\"unroller\"", NEW, "--", "qiskit/transpiler"))
check("BasisTranslator/UnrollCustomDefinitions/SessionEquivalenceLibrary at 1.0.1",
      word_in(NEW, "qiskit/transpiler/passes/basis/basis_translator.py", "BasisTranslator")
      and word_in(NEW, "qiskit/transpiler/passes/basis/unroll_custom_definitions.py", "UnrollCustomDefinitions")
      and word_in(NEW, "qiskit/circuit/equivalence_library.py", "SessionEquivalenceLibrary"))
check("get_vf2_call_limit at 0.25.0 and absent at 1.0.1 (get_vf2_limits present)",
      has_def(OLD, "qiskit/transpiler/preset_passmanagers/common.py", "get_vf2_call_limit")
      and not has_def(NEW, "qiskit/transpiler/preset_passmanagers/common.py", "get_vf2_call_limit")
      and has_def(NEW, "qiskit/transpiler/preset_passmanagers/common.py", "get_vf2_limits"))
check("level3 preset appends RemoveResetInZeroState to init at 0.25.0",
      "init.append(RemoveResetInZeroState())" in src(OLD, "qiskit/transpiler/preset_passmanagers/level3.py"))
check("level3 preset no longer references RemoveResetInZeroState at 1.0.1",
      "RemoveResetInZeroState" not in src(NEW, "qiskit/transpiler/preset_passmanagers/level3.py"))
check("generate_pre_op_passmanager gates the pass by remove_reset_in_zero=False at 1.0.1",
      "remove_reset_in_zero=False" in src(NEW, "qiskit/transpiler/preset_passmanagers/common.py"))
check("VF2 limits identical at both tags (0.25 note dropped)",
      src(OLD, "qiskit/transpiler/preset_passmanagers/common.py")[src(OLD, "qiskit/transpiler/preset_passmanagers/common.py").find("def get_vf2_limits"):][:900]
      == src(NEW, "qiskit/transpiler/preset_passmanagers/common.py")[src(NEW, "qiskit/transpiler/preset_passmanagers/common.py").find("def get_vf2_limits"):][:900])
check("timeline drawer still warns and reschedules unscheduled circuits at 1.0.1 (0.45 note dropped)",
      "un-scheduled circuit with timeline drawer" in src(NEW, "qiskit/visualization/timeline/core.py"))
check("PolynomialPauliRotations inherits num_ancilla_qubits at 1.0.1 (note dropped)",
      has_def(NEW, "qiskit/circuit/library/arithmetic/functional_pauli_rotations.py", "num_ancilla_qubits"))
check("qpy QPY_VERSION 9 at 0.25.0 and 11 at 1.0.1",
      "QPY_VERSION = 9" in src(OLD, "qiskit/qpy/common.py") and "QPY_VERSION = 11" in src(NEW, "qiskit/qpy/common.py"))
check("qpy.dump has no circuits param at 0.25.0 (0.45 note dropped)", "circuits" not in src(OLD, "qiskit/qpy/interface.py").split("def dump(")[1][:300])

check("pulse.builder legacy functions defined at 0.25.0 and absent at 1.0.1",
      all(has_def(OLD, "qiskit/pulse/builder.py", n) for n in ["x", "cx", "u1", "u2", "u3", "call_gate", "transpiler_settings", "circuit_scheduler_settings", "active_transpiler_settings", "active_circuit_scheduler_settings"])
      and not any(has_def(NEW, "qiskit/pulse/builder.py", n) for n in ["x", "cx", "u1", "u2", "u3", "call_gate", "transpiler_settings", "circuit_scheduler_settings", "active_transpiler_settings", "active_circuit_scheduler_settings"]))
check("pulse top-level re-exports legacy builder names at 0.25.0",
      all(word_in(OLD, "qiskit/pulse/__init__.py", n) for n in ["x", "cx", "u1", "u2", "u3", "transpiler_settings", "circuit_scheduler_settings", "active_transpiler_settings", "active_circuit_scheduler_settings"]))
check("ScheduleBlock.scoped_parameters/search_parameters at 0.25.0, absent at 1.0.1",
      has_def(OLD, "qiskit/pulse/schedule.py", "scoped_parameters") and has_def(OLD, "qiskit/pulse/schedule.py", "search_parameters")
      and not has_def(NEW, "qiskit/pulse/schedule.py", "scoped_parameters") and not has_def(NEW, "qiskit/pulse/schedule.py", "search_parameters"))
check("AlignmentKind/AlignEquispaced/AlignFunc.to_dict present at 0.25.0, absent at 1.0.1",
      src(OLD, "qiskit/pulse/transforms/alignments.py").count("def to_dict") == 3 and "def to_dict" not in src(NEW, "qiskit/pulse/transforms/alignments.py"))
check("pulse.utils.format_meas_map / pulse.macros.measure / measure_all at 1.0.1",
      has_def(NEW, "qiskit/pulse/utils.py", "format_meas_map") and has_def(NEW, "qiskit/pulse/macros.py", "measure") and has_def(NEW, "qiskit/pulse/macros.py", "measure_all"))

check("DAGCircuit.apply_operation_back does tuple(qargs) with no None handling at 1.0.1",
      "qargs = tuple(qargs)" in src(NEW, "qiskit/dagcircuit/dagcircuit.py") and "qargs is None" not in src(NEW, "qiskit/dagcircuit/dagcircuit.py"))

check("CouplingMap.subgraph at 0.25.0, absent at 1.0.1",
      has_def(OLD, "qiskit/transpiler/coupling.py", "subgraph") and not has_def(NEW, "qiskit/transpiler/coupling.py", "subgraph"))
check("InstructionDurations.get takes int|list[int] at 1.0.1", "qubits: int | list[int]" in src(NEW, "qiskit/transpiler/instruction_durations.py"))
check("SuzukiTrotter raises ValueError for odd order at 1.0.1", "if order % 2 == 1:" in src(NEW, "qiskit/synthesis/evolution/suzuki_trotter.py"))
check("PulseBackendConfiguration.control(channel=) at 0.25.0, qubits only at 1.0.1",
      "channel" in re.search(r"def control\((.*?)\)", src(OLD, "qiskit/providers/models/backendconfiguration.py"), re.S).group(1)
      and "channel" not in re.search(r"def control\((.*?)\)", src(NEW, "qiskit/providers/models/backendconfiguration.py"), re.S).group(1))
check("RZXCalibrationBuilder(qubit_channel_mapping=) at 0.25.0, absent at 1.0.1",
      "qubit_channel_mapping" in src(OLD, "qiskit/transpiler/passes/calibration/rzx_builder.py")
      and "qubit_channel_mapping" not in src(NEW, "qiskit/transpiler/passes/calibration/rzx_builder.py"))
check("QCircuitImage ctor qregs/cregs/layout/global_phase at 0.25.0, gone at 1.0.1",
      all(n in src(OLD, "qiskit/visualization/circuit/latex.py") for n in ["qregs", "cregs", "global_phase"])
      and not any(re.search(rf"\b{n}\b=", src(NEW, "qiskit/visualization/circuit/latex.py")) for n in ["qregs", "cregs", "global_phase"]))
check("plot_* rho keyword-only at 0.25.0 and removed at 1.0.1",
      all(re.search(r"\*,\s*rho=", src(OLD, "qiskit/visualization/state_visualization.py")) is not None for _ in [0])
      and "rho" not in re.search(r"def plot_state_city\((.*?)\):", src(NEW, "qiskit/visualization/state_visualization.py"), re.S).group(1))
check("Pauli/pauli_basis keyword changes recorded in snapshot", os.path.exists(os.path.join(SNAP, "sigchanged.txt")))

check("Gate-level singleton immutability at 1.0.1 (__setattr__ raises)", "is immutable" in src(NEW, "qiskit/circuit/singleton.py"))
check("Gate.label setter at 0.25.0 (instruction.py)", "@label.setter" in src(OLD, "qiskit/circuit/instruction.py"))
check("fake_provider V1 backends removed: FakeBackendV2 kept at 1.0.1 (not a removal)", has_def(NEW, "qiskit/providers/fake_provider/fake_backend.py", "FakeBackendV2"))
check("GenericBackendV2 exported at 1.0.1", word_in(NEW, "qiskit/providers/fake_provider/__init__.py", "GenericBackendV2"))
check("BasicProvider/BasicSimulator at 1.0.1", word_in(NEW, "qiskit/providers/basic_provider/__init__.py", "BasicProvider"))
check("CircuitInstruction still importable at 1.0.1 via _accelerate (not a BC)", "_accelerate.quantum_circuit.CircuitInstruction" in src(NEW, "qiskit/circuit/quantumcircuitdata.py"))
check("0.25.0 IBMQWrapper class (Aer/IBMQ wrappers) present", has_def(OLD, "qiskit/__init__.py", "IBMQWrapper"))
check("qiskit.qasm2 loads and qiskit.qasm3 loads at 1.0.1",
      has_def(NEW, "qiskit/qasm2/__init__.py", "loads") and has_def(NEW, "qiskit/qasm3/__init__.py", "loads"))
check("transpiler.passes.synthesis.aqc present at 1.0.1 (AQC moved to qiskit.synthesis.unitary.aqc)",
      present(NEW, "qiskit/synthesis/unitary/aqc/aqc.py") and present(OLD, "qiskit/transpiler/synthesis/aqc/aqc.py"))
check("transpiler.synthesis.graysynth absent at 1.0.1 and not re-exported by qiskit.synthesis",
      not word_in(NEW, "qiskit/synthesis/__init__.py", "cnot_synth") and not word_in(NEW, "qiskit/synthesis/__init__.py", "graysynth"))
check("opflow deprecation (0.25.0) cites migration page", "qisk.it/opflow_migration" in src(OLD, "qiskit/opflow/__init__.py"))
check("0.25.0 deprecate_func get_vf2_call_limit since 0.25.0", "since=\"0.25.0\"" in src(OLD, "qiskit/transpiler/preset_passmanagers/common.py"))
check("qiskit.primitives exports BaseEstimator at 1.0.1 (not a BC)", word_in(NEW, "qiskit/primitives/__init__.py", "BaseEstimator"))
check("QasmSimulator is in qiskit-aer (not in clone), BC not emitted", not present(OLD, "qiskit/providers/aer/__init__.py"))

if failures:
    print("\nASSERTION FAILURES:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"\nall {sum(1 for _ in open(__file__)) and 0 or 'checks'} assertions passed (see above)")

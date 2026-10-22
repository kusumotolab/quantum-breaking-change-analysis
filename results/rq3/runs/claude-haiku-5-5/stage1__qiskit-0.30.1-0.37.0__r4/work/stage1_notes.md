# Stage 1 notes: qiskit 0.30.1 -> 0.37.0 (terra tags 0.18.3 -> 0.21.0)

Artifacts: bc_final_list.json (40 BCs), locator.json (128 patterns, generated),
locator2.json (precision-reviewed), handoff.json (validated; old/new commits recorded).

## Coverage
- Release notes: releasenotes/notes/0.19, 0.20, 0.21, upgrade and deprecation sections only
  (75 files). Features and fixes sections were not read for BCs.
- No migration guide, CHANGELOG or api_diff_dir in this run; no AST API-diff evidence.
- Commits 0.18.3..0.21.0 (612): removal/deprecation subjects read; a BREAKING/`!:` grep found no
  BREAKING CHANGE footers. Commit bodies were not read in full. No gh/PR reads were made.
- Deleted/renamed qiskit/ files: git diff --name-status (59 entries), reviewed.

## Precision pass
- Only `?` removed: `Schedule#flatten`, `Instruction#flatten` (generic name; .flatten() is common).
- Kept `?`: `Instruction#mirror` (library-specific name; gates lose provenance through circuit.data).

## Candidates not in the list (and why)
- Operator `*` removed; `@` now maps to dot() instead of compose() (base mixin group.py:58 vs 0.18.3:70-71).
  Operator syntax is not name-locatable, so no pattern. Stage 2 needs a manual look at `@`/`*` on operators.
- qiskit.util: release note says removal in 0.20, but qiskit/util.py still exists at 0.21.0.
- scheduling.calibration_creators / rzx_templates import paths: still present at 0.21 as DeprecationWarning shims.
- PhaseEstimationResult.most_likely_phase: note says removed in 0.20; still present (deprecated) at 0.21.0.
- ScheduleBlock timeslots/start_time/..., Channel.assign, ParametrizedSchedule, C3XGate `angle`:
  not present at 0.18.3, so no removal between the tags can be confirmed.
- FakeMumbaiV2 rename: no FakeMumbaiV2 at 0.18.3, so no rename between the tags.
- Operation base class (#7840): Instruction has no base class at either tag.
- ParametricPulse base (0.21): kept as BC 34; the library classes now derive from SymbolicPulse.
- execute() default shots (0.19): the 1024 default is in the BaseBackend branch (0.18.3 execute_function.py:317);
  the BackendV1 path was not traced. Not confirmed.
- Statevector.draw('latex') ket form (0.19): no source change found for the default. Not confirmed.
- `from qiskit import *` no longer imports submodules (0.19): star-import behaviour, not name-locatable.
- Qubit/Clbit __slots__ (0.20): attribute assignment breaks; not name-locatable.
- Gate.params ndarray support removed (0.20): value-type behaviour; not name-locatable.
- QPY version 5 (0.21): affects readers of the output, not client code.
- CircuitInstruction in QuantumCircuit.data (0.21): tuple-compatible for indexing; not name-locatable.
- Legacy pulse drawer arguments removed (0.19: Waveform/Schedule/ScheduleBlock.draw): NOT checked in source; a gap.
- AlignMeasures deep import path (qiskit.transpiler.passes.scheduling.instruction_alignment renamed to
  alignments/align_measures.py): the class is still exported from qiskit.transpiler.passes; deep path not covered.
- qasm node proc/nested_scope kwargs removed (0.19): not checked in source; a gap (qiskit.qasm.node).
- Estimator/Sampler argument renames: deprecated only; primitives are new at 0.21 (not in 0.18.3).

## Adaptations left open (RequireInfoFlag true)
- BC 3 DAGNode.type (no documented replacement; isinstance suggested).
- BC 5 pauli_group -> pauli_basis (not drop-in: container type and phases).
- BC 8 BaseBackend -> BackendV1 vs BackendV2 (note does not choose).
- BC 14 num_ancilla_qubits -> num_ancillas (replacement named in the note is not defined in the 0.21 source).
- BC 17 VQE.get_optimal_vector (no confirmed 0.21 equivalent).
- BC 20 VariationalAlgorithm find_minimum and helpers (no replacement stated).
- BC 25 pulse.transforms.align_* -> AlignmentKind (Schedule vs ScheduleBlock; not drop-in).
- BC 31 transpile behaviour changes (cannot be filtered by name; review compiled output).

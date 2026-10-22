# Stage 1 notes: qiskit 0.41.0 -> 1.1.0 (library-only)

Identities: package `qiskit`, upstream `Qiskit/qiskit`, import root `qiskit`.
Tags: old `0.23.1` (d4e7144e), new `1.1.0` (7d29dc1b). The library clone is detached at 1.1.0.

## Outputs
- `bc_final_list.json`: 82 breaking changes (5 `environment`, 77 locatable).
- `locator.json`: 342 patterns from `transform_targets.py`.
- `locator2.json`: precision-reviewed (`--precision-reviewed`). 35 `?` removed, 28 kept.
- `handoff.json`: created with `--old-commit` / `--new-commit`; `handoff.py validate` exit 0.
- `scratch/`: generator and checks (`build_candidates.py`, `refine_final.py`, `precision_pass.py`, `paths.sh`, `grepat.sh`).

## How the list was built
1. Release notes in `releasenotes/notes/` for the directories 0.22 through 1.1 that were added after the 0.23.1 tag. The upgrade and deprecation sections were read in full (`scratch/upgrade_notes_*.txt`).
2. Each candidate was checked in the clone at both tags with `git cat-file`, `git grep` and `git show`. Every BC cites the file and line at each tag.
3. Every reference path in the list was confirmed to exist at its tag.
4. No `api_diff_dir` was given, so there is no signature-level API diff evidence.
5. `docs/migration_guides/` does not exist in the clone at 1.1.0. Migration evidence is the release notes plus source.
6. `git log 0.23.1..1.1.0` has no `!:` subjects and no `BREAKING CHANGE:` footers, so commit messages added nothing.

## Release-note claims the source contradicts (not emitted)
- `qiskit.utils.deprecation.deprecate_function` "removed" (0.45 note): still defined and exported at 1.1.0, now with a keyword-only `since`.
- `PolynomialPauliRotations.num_ancilla_qubits` "removed" (0.45 note): the override is gone, but the property is inherited from `FunctionalPauliRotations` at both tags, so the attribute is still reachable.
- 0.22/0.23 backport notes whose changes were already in place at 0.23.1: `QiskitIndexError`, `L_BFGS_B` `epsilon`/`factr`/`maxfun`, `SparsePauliOp.table`, pulse builder `inline`/`pad`, `qiskit.providers.aer` (absent at both tags).

## Not locatable as a pattern (recorded here, no BC)
- `Clifford.__getitem__` / `__setitem__` removal (subscript syntax has no pattern kind).
- Standard gates no longer accept `label`, `duration`, `unit`, `condition` assignment (0.45 and 1.0 singleton notes). Needs type information per class.
- Implicit `sampler(...)` / `estimator(...)` calls through `__call__`. BC 20 records the `__call__` removal with RequireInfo, but the pattern can only match the explicit `.__call__` attribute, so the call sites must be found by review.
- Value-level changes with no argument-level condition: `QuantumCircuit.metadata = None` (1.0 note), `plot_histogram` input types (1.0), `Estimator` with `PauliList` observables (1.0), `translation_method="unroller"` and `layout_method="noise_adaptive"` string values. The transpile list-broadcast and DAG `None` BCs are emitted with `RequireInfoFlag`.

## Behaviour-only changes (no BC, source checked only at the level of the note)
Sabre/transpile output changes (0.22, 0.24, 0.25, 1.1 optimization level 2); `Layout.add`; `CouplingMap.__eq__`; faulty-qubit remapping in `transpile` (0.24); `assign_parameters` binding (0.25); `Gate.control` definitions (0.45); QPY version bumps (0.25, 1.0, 1.1); `QuantumVolume` seeds (1.1); pulse `isinstance` checks on pulse subclasses (0.22); `plot_histogram` default style (1.0); `TwoQubitBasisDecomposer` behaviour; `InstructionDurations.get` qubit arguments (0.45).

## Deprecated, not removed in range (no BC)
`ALAPSchedule`, `ASAPSchedule`, `DynamicalDecoupling`, `AlignMeasures`, `CXCancellation`, `show_idle`/`show_barrier`, `ProviderV1`/`Provider`, `TwoQubitWeylDecomposition.specialize`, Python 3.8 support (removal planned for 1.3).

## Internal classes (no BC)
`TextDrawing` argument removal (0.24) and `MatplotlibDrawer` argument removal (0.25) are internal worker classes per their notes.

## Evidence gaps (RequireInfoFlag = true, 34 BCs)
Ids: 4, 5, 7, 10, 18, 20, 21, 24, 26, 28, 31, 37, 44, 45, 50, 52, 53, 54, 55, 56, 58, 62, 63, 64, 65, 67, 68, 69, 70, 71, 72, 73, 74, 75.
The usual gaps: no migration code in the sources (IBMQ, opflow, QuantumInstance, Snapshot, CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, NoiseAdaptiveLayout, BIPMapping, the Sampler/Estimator run migration); replacement packages not in the clone (`qiskit_ibm_runtime`, `qiskit_algorithms`, `qiskit-bip-mapper`, `qiskit_ibm_provider`); argument shapes of replacements not compared; positional shifts (RZX `verbose`).

## Not verified in the clone
- `graphviz` as a requirement for `plot_gate_map` and related functions (0.45 note): not in `requirements-optional.txt` at 1.1.0; left as a note only.
- `psutil` removal effects on `parallel_map` (1.0 note).
- Names of the `qiskit_ibm_runtime.fake_provider` classes that replace the removed V1 backends (BC 61/62).
- Public names of `qiskit.pulse.library` discrete pulses and their symbolic counterparts (BC 45).

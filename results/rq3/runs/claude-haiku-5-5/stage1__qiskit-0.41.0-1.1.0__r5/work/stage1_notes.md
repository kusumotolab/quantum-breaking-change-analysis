# Stage 1 notes — qiskit 0.41.0 -> 1.1.0 (library only)

Tags/commits: 0.23.1 (d4e7144e) -> 1.1.0 (7d29dc1b), checked in `library/`.
Artifacts: `bc_final_list.json` (40 BCs), `locator.json` (161 patterns, compiled),
`locator2.json` (precision-reviewed, same array, 12 `?` removed), `handoff.json`
(`handoff.py validate` passed). `bc_candidate_list.json` is the same content, kept for the record.

## Scope and coverage
- Release-note folders added after 0.23.1: 0.24, 0.25, 0.45, 1.0, 1.1 (only `upgrade`,
  `deprecations`, `issues` sections were extracted for the first pass; `scratch/upgrade_notes.txt`).
- Tags between 0.25.3 and 0.45.0 do not exist in this clone and there are no notes folders for
  0.26–0.44. Changes from that window are covered only as restated in the 0.45/1.0 notes and
  by the source checks. This is a known gap.
- 1833 commits in range; only 6 `BREAKING CHANGE` footers and no `!` subjects that were relevant.
  Those footers describe packaging and reverted changes, so no BC was taken from commits.
- No `api_diff_dir` was given; every signature claim was checked with `git show` / `git grep` at both tags.

## Dropped after source check (the notes say removed, the source says otherwise)
- `qiskit.utils.deprecate_function` (0.45 note says removed): still defined and exported at 1.1.0 (`utils/deprecation.py:279`).
- `PolynomialPauliRotations.num_ancilla_qubits` (0.45 note): the deprecated override is gone, but the property is still inherited from `FunctionalPauliRotations` at 1.1.0, so it does not break.
- `qpy.dump(circuits=...)` (0.45 note): the 0.23.1 signature already takes `programs`, so the change predates the range.

## Not emitted: evidence missing or behaviour-only (no evidence-backed locator)
- Sabre routing/layout defaults at optimization_level 1 (0.25 note): behaviour change, no call filter is evidence-backed.
- transpile list-broadcast removal (0.25 note): the code path was not found at 1.1.0; not confirmed.
- `translation_method='unroller'` (0.45 note): docstrings still list it; no registered plugin found in code; not confirmed.
- Gate attribute setters after construction (`label`, `duration`, `unit`, `condition`; 0.45): singleton gates cannot be located by class tracing.
- `CouplingMap.__eq__` semantics (0.24), `DAGCircuit.apply_operation_back(None)` (0.45), `QuantumCircuit.metadata = None` (0.24),
  `assign_parameters` float binding (0.25), `plot_histogram` style (1.1), `passes` -> `tasks` rename (0.45), QPY version bump (0.25),
  `parallel_map` process count / psutil removal (1.0), `Target.update_from_instruction_schedule_map` (0.24): behaviour only, not located.
- `Estimator`/`Sampler` used as context managers (0.24): not a pattern-locatable use.
- `Instruction.qasm` (deprecated 0.25): still present at 1.1.0, not a removal.
- Aer `QasmSimulator.run(qobj=...)` (0.45 note): belongs to qiskit-aer, not this repository.
- Qiskit 0.22 items (e.g. `L_BFGS_B` args, `SparsePauliOp.table`) are before the old tag and out of range.

## Not fetched (external migration references)
- Opflow migration guide (`https://qisk.it/opflow_migration`), QuantumInstance migration (`qisk.it/qi_migration`),
  qiskit-algorithms API, qiskit-bip-mapper plugin selection. BCs that depend on them are `RequireInfoFlag: true`.

## Precision pass (`locator.json` -> `locator2.json`)
- Kept `?` on specific names: `squ`, `hamiltonian`, `isometry`, `ucrx`, `ucry`, `ucrz`, `cnot`, `toffoli`, `fredkin`, `mct`,
  `bind_parameters`, `scoped_parameters`, `search_parameters`, `aquire_alignment`, `subgraph`.
- Removed `?` from generic names: `snapshot`, `diagonal`, `iso`, `uc` (12 patterns across the 3 QuantumCircuit entry points).
- `i` never had `?`.

## Known pattern-level limits
- `primitives.BaseEstimator/BaseSampler.__call__`: the locator can match `.__call__` only; implicit `est(...)` calls must be found by reading (RequireInfo says so).
- `qiskit.__qiskit_version__` is an attribute target; the transformer accepted it.

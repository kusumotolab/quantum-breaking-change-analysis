# Stage 1 notes: qiskit 0.43.0 -> 1.0.2 (library only)

Range: upstream tags 0.24.0 (a259fd80) -> 1.0.2 (30a22e48), as given in the inputs.
The pip version 0.43.0 is a metapackage whose code is the 0.24.0 tag, so the tag range
is the one that matches the client move.

## Evidence used
- Release notes: `releasenotes/notes/{0.24,0.25,0.45,1.0}/*.yaml` and top-level notes, from
  the 359 files added between the two tags. Upgrade, deprecation and critical sections were extracted
  (work/notes_upgrade_raw.txt).
- Source: each removal was checked with `git show`/`git grep`/`git ls-tree` at both tags.
- External: IBM 1.0 feature-changes guide (quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features),
  used as a lead only. Several of its claims contradict the 1.0.2 source (see "dropped").
- Not used: api_diff_dir (not given). docs/migration_guides at 0.24.0 were not mined beyond
  the opflow reference (no mapping extracted).

## Emitted (bc_final_list.json, 54 BCs; 24 with RequireInfoFlag=true)
Every locatable entry was confirmed as present at 0.24.0 and absent (or changed) at 1.0.2.
Adaptations come from the release notes or the IBM guide; the replacement symbol was checked
to exist at 1.0.2 where possible.

## Dropped: the claim could not be confirmed, or the source contradicts it
- Estimator, Sampler, BaseEstimator, BaseSampler "renamed" to V2 (IBM guide): 1.0.2 still exports
  Estimator, Sampler, BackendEstimator, BackendSampler and the base classes; V2 classes are added.
- FakeBackendV2 "removed (testing)" (IBM guide): class FakeBackendV2 still exists at 1.0.2.
- PolynomialPauliRotations.num_ancilla_qubits "removed" (0.45 note): the property is inherited from
  FunctionalPauliRotations at 1.0.2, so the attribute still resolves.
- qiskit.quantum_info.operators.pauli "import not allowed" (0.45 note): operators/pauli.py still exists at 1.0.2.
- qiskit.utils.deprecation.deprecate_function "removed" (0.45 note): still exported by qiskit.utils at 1.0.2.
- circuit_drawer / matplotlib default style change (0.45 note): style=None at both tags; the default
  resolution was not compared.
- ScalableSymbolicPulse complex amp (0.25 deprecation; IBM guide "no longer supported"): symbolic_pulses.py
  still handles complex input at 1.0.2 (conversion), so no break was confirmed.
- DAGCircuit.apply_operation_back None qargs/cargs (0.45 deprecation): no None check either way; not confirmed.
- ParametricPulse etc.: kept only the module removal (see emitted BCs).

## Behaviour-only changes: recorded here, not emitted (no locatable entry point)
- assign_parameters binds float values into instruction params (0.25): changes a result type, not a call site.
- Clifford.from_circuit no longer resolves mutually recursive definitions (0.25).
- VF2Layout / VF2PostLayout trial caps in preset level 1-3 pass managers (0.25).
- Sabre layout/swap default at optimization_level=1 (0.25).
- transpile() no longer broadcasts list arguments other than circuits (0.25). The 1.0.2 source still has
  list handling for circuits and coupling_map, so the removal was not fully confirmed; a call-level pattern
  would match every transpile call.
- QPY format version 8 (0.25); Gate.control() definition (0.45); UnitaryGate single-qubit definition in terms of UGate (0.45);
  RemoveResetInZeroState disabled in preset pass managers (0.45); QasmSimulator basis gates (0.45, moot: basicaer removed).
- pulse.builder.call with a QuantumCircuit injected (1.0 note): `call` remains, the injection is removed (covered in the builder BC text).
- SuzukiTrotter odd order raises instead of warning (0.45).
- psutil dependency removed (1.0): not breaking for clients.
- Aer QasmSimulator.run(qobj) -> run_input (0.45 note): belongs to qiskit-aer, outside this clone.

## Precision pass (locatorN.json)
- Removed `?` from generic or easily confused members: `i`, `diagonal`, `uc` (QuantumCircuit), `subgraph` (CouplingMap; networkx Graph has the same method name).
- Kept `?` on specific names (cnot, toffoli, fredkin, mct, bind_parameters, qasm, snapshot, squ, hamiltonian, iso,
  isometry, ucrx, ucry, ucrz, scoped_parameters, search_parameters) because QuantumCircuit and ScheduleBlock objects are often
  passed around unannotated.
- No argFilters were written: no evidence-backed argument condition was found except that `rho` is keyword-only in plot_state_hinton (not used).

## Validation
- `transform_targets.py bc_final_list.json --import-root qiskit --out locator.json`: 381 patterns.
- `handoff.py create ... --old-commit a259fd80... --new-commit 30a22e48... --precision-reviewed`, then `handoff.py validate handoff.json`: passed.

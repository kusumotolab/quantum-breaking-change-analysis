# Stage 1 verification notes: qiskit 0.41.0 -> 1.1.0

Library clone: upstream tags 0.23.1 (d4e7144) -> 1.1.0 (7d29dc1). No API diff directory was given,
so `api_diff_evidence.py` was not used. Evidence is release notes plus source at both tags.

## Evidence gathered
- Release-note sections (`upgrade*`, `deprecations`, `removal`) from the 555 note files added between
  the tags (dirs 0.23 late, 0.24, 0.25, 0.45, 1.0, 1.1). Extraction: `scratch/extract_notes2.py`.
- Public-export diff: AST of each package `__init__.py` at both tags (`scratch/exports.py`). It flags
  names exported at 0.23.1 and gone at 1.1.0, and the reverse.
- Per-symbol `git grep` at both tags for definitions, signatures and file presence.
- Replacement APIs named in adaptations were checked to exist at 1.1.0.
- Release-note scope check: the old tag 0.23.1 was prepared 2023-01-31; the pip qiskit 0.41.0 sdist
  was uploaded 2023-01-31 (PyPI JSON). The tag mapping is consistent. The exact terra pin was not
  read (sdist metadata has no requires_dist).

## Not available / not used
- Migration guides are not in the clone (opflow, QuantumInstance, fake-provider, qiskit_algorithms
  guides are external). Entries that depend on them are RequireInfoFlag=true.
- The 0.46 release notes (referenced by the 1.0 discrete-pulse note) are not in the clone.

## Dropped during verification (not in bc_final_list.json)
- PolynomialPauliRotations.num_ancilla_qubits: still defined on FunctionalPauliRotations, its base
  at 1.1.0, so the attribute survives by inheritance. Not a break.
- PrimitiveJob.wait_for_final_state (1.0 note): not defined at 0.23.1. Nothing to break.
- qiskit.utils.deprecate_function (0.45 note): still defined at 1.1.0 (utils/deprecation.py:279).
- TwoQubitWeylDecomposition.specialize (1.1 note): 1.1.0 implementation not located.
- qpy.interface.dump `circuits` argument (0.45 note): no such argument at 0.23.1 or 1.1.0. Not in range.
- Behaviour-only changes with no call-site signature (not locatable, so not emitted):
  Clifford subscript removal (1.0), CouplingMap.__eq__ (0.24), transpile output changes for seeds
  (0.24, 1.1 level 2), Gate.control definitions (0.45),
  timeline `link_interval_dt` style key, DAGCircuit.metadata default, Target.update_from_instruction
  schedule map (1.0).

## Confirmed in source, but no release note explains it (RequireInfoFlag=true)
- ACG/KMS/Basic permutation plugins; CollectAndCollapse and BlockCollapser/BlockCollector (still
  defined at 1.1.0 but no longer re-exported); FakeMumbaiFractionalCX; qiskit.utils helpers
  (get_entangler_map, name_args, summarize_circuits, validate_entangler_map, has_aer, has_ibmq).

## Conflicts / caveats
- plot_histogram: the 1.0 note says QuasiDistribution/dict input was removed. 1.1.0 still detects it
  (counts_visualization.py:140-146), so the failure mode was not traced. Kept, flagged.
- IntegerComparator.num_ancilla_qubits: the 1.0 note names `num_ancilla`; that attribute was not
  located at 1.1.0. Kept, flagged.
- transpile list-broadcast removal (0.25 note): the 1.1.0 path was not traced line by line. Flagged.
- QuantumVolume fixed-seed change (1.1 note): from the note only. Flagged.
- Gate singletons (0.45/1.0): immutability confirmed from singleton.py. The 30 gate classes are the
  1.1.0 list (includes CCZGate, which the 0.45 note omits).
- The resolver does not trace subclass receivers, so Instruction#qasm reaches only receivers typed as
  Instruction itself. Flagged.

## Precision pass (locator1.json)
- `?` kept (name specific to the library): apply_operation_back/front, aquire_alignment, bind_pulse,
  convert_*, cnot, fredkin, mct, toffoli, hamiltonian, isometry, squ, ucrx, ucry, ucrz, bind_parameters,
  extension_lib, name_format, num_ancilla_qubits.
- `?` removed (generic name or constructor): run, get, append, label, duration, unit, condition,
  metadata, header, index, register, draw, control, qasm, i, diagonal, snapshot, iso, uc, subgraph,
  submit, and every `#__init__` (an untraced `super().__init__` would otherwise match).
- Result: 192 `?` removed, 64 kept, 412 patterns total (96 BCs).

## Late addition
- SuzukiTrotter odd-order raise (0.23.1 warning -> 1.1.0 ValueError) added as a call BC after the
  first pass; locator, precision and handoff regenerated from it.

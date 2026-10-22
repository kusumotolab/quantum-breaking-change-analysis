# Stage 1 mining ledger: qiskit 0.43.0 -> 1.0.2 (terra 0.24.0 -> 1.0.2)

Scope: library clone only (no client). Release notes: 359 reno notes added between the tags; 111 carry upgrade/deprecation sections (extracted to scratch/upgrade_deprecation_blocks.txt). Feature/fix notes were not BC sources. Pending deprecations still present at 1.0.2 are not breaking yet and are not listed.

## Included (62 BCs, ids 0-61) — each confirmed in source at both tags unless noted
See bc_final_list.json. Environment BCs 55-60 come from requirements.txt, setup.py, pyproject.toml and gate_map.py.

Flagged RequireInfoFlag=true (evidence incomplete): 3 IBMQ (external), 5 opflow (guide not read), 6 algorithms (external), 8 extension methods (no per-method mapping), 12 transpiler.synthesis (signatures not compared), 14 CX/Gate direction ctor args, 15 LinearFunctionsSynthesis, 18 tools (jupyter/monitor/events), 27 IntegerComparator replacement not found, 29 pulse Call, 31 discrete pulse map, 34-35 build() settings, 39 QuantumInstance (guide not read), 40 utils (external), 41 fake providers (external), 42 Qobj target, 43 pauli_basis, 47 random_stabilizer semantics, 61 num_to_latex_ket (external replacement).

## Dropped or not included
- deprecate_function removal (1.0 note qiskit.utils.deprecation): still present at 1.0.2 (deprecation.py:279). Contradicted by source; dropped.
- PolynomialPauliRotations.num_ancilla_qubits removal (1.0 note): the property is inherited from FunctionalPauliRotations at 1.0.2 (functional_pauli_rotations.py:108). Not removed; dropped.
- qpy.dump 'circuits' -> 'programs' (0.45 note): 0.24.0 already has 'programs'. Predates range; dropped.
- PulseBackendConfiguration.control 'channel' removal (0.45 note): no control() method at 0.24.0. Predates range; dropped.
- Clifford __getitem__/__setitem__ removal (1.0 note): present at 0.24.0, absent at 1.0.2, but subscripts cannot be expressed as a member pattern, so it would fire on nothing. Not locatable; not included.
- Estimator.run rejecting PauliList observables (1.0 note): no explicit rejection found in primitives at 1.0.2 (validation.py coerces via SparsePauliOp). Not confirmed; not included.
- transpile() list-broadcasting removal (0.25 note): isinstance(circuits, list) still present at 1.0.2 and the removed path was not located. Not confirmed; not included.
- Sabre at optimization level 1 (0.25 note): the old default lived in level1.py (DenseLayout); at 1.0.2 presets moved to builtin_plugins.py and the change was not verified. Not included.
- VF2 trial limits at levels 1-3 (0.25 note): behaviour; not checked against source. Not included.
- Metadata None rejection, Measure/Reset immutability, DAG/transpile behaviours not listed above: not checked; Measure/Reset are covered only through the singleton write BC (52) at the Instruction level.
- AQC module path in the 0.46 note (qiskit.synthesis.unitary.aqc): absent at 1.0.2; recorded inside BC 12, mapping taken from source.
- two_qubits path in the 1.0 note (qiskit.synthesis.two_qubits): source package is qiskit/synthesis/two_qubit; source used in BC 10.
- migration guides: docs/migration_guides/opflow_migration.rst and qi_migration.rst exist in the clone but were not read for per-API mappings (flagged in BC 5 and 39). algorithms_migration.rst not read.

## Precision pass
- locator.json: 140 patterns. '?' kept on specific names (bind_parameters, cnot, toffoli, fredkin, mct, qasm, extension_lib, name_format, num_ancilla_qubits, aquire_alignment, scoped/search_parameters, ucrx/ucry/ucrz, squ, isometry).
- '?' removed on QuantumCircuit#iso, #hamiltonian, #snapshot (generic names that would hit unrelated untraced receivers). locatorN.json differs only in those three entries.

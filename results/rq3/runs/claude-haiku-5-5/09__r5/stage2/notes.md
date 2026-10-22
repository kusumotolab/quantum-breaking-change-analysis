# Stage 2 notes: qiskit 1.4.4 -> 2.2.0 (client: workspace)

## Break not in the BC list (found by validation)
`QuantumCircuit.mcx(..., mode='v-chain')` (deprecated in 2.1) appends a named
`MCXVChain` gate (`mcx_vchain*`) on the v-chain path. `test_magnetic_with_ancilla_has_no_MCX`
(control_fusion=True) fails at the pre-edit baseline because such a gate is left at the top level.
This is not a BC in bc_final_list.json, so it has no ledger entry. Stage 2 does not re-mine.

Fix (ymcirc/givens.py): `_append_mcx`. With ancillas and `decompose=True` (set only by
`givens_fused_controls`), the clean-ancilla v-chain is written with
`synth_mcx_n_clean_m15` plus X conjugation for 0-controls, so no `mcx*` gate remains.
Otherwise the call is the baseline `mcx(..., mode=...)`.

Why only the fused path: `test_apply_magnetic_trotter_step_d_3_2_small_lattice_with_ancillas`
(control_fusion off) builds its expected circuit with `mcx(mode='v-chain')` and compares op by op,
so decomposing on that path breaks it. The two tests together require the fused path to decompose
and the non-fused path to keep the MCX op. This is a judgement call. Please review.

Checks: the decomposition matches the old MCXVChain on the clean-ancilla subspace (k=3..5, mixed
control states). k<=2 falls back to mcx (cx/ccx). An all-ones control state was caught and fixed
(`circuit.x([])` raises).

## Deprecation kept
The non-fused path still passes the deprecated `mode=` argument (baseline behaviour). It emits
DeprecationWarnings and needs a follow-up before the argument is removed.

## Dependency declarations (policy: update)
requirements.txt: `qiskit~=1.2` -> `qiskit~=2.2`; `qiskit-aer~=0.15` -> `qiskit-aer~=0.17`.
qiskit-aer is a companion, not the policy's package: the lock installs qiskit-aer 0.17.2, which
the old ~=0.15 declaration does not admit. No other declaration needed a change. No lockfile exists.

## Ledger decisions
- BC 24 is `manual`. trailhead_III_B1.py uses V1 `Estimator().run(circuit, observable, run_options=...)`.
  The V2 port changes the call shape (PUBs) and no migration is sourced. The owner must decide.
- BC 38 uses `use_symengine=True` (the BC's adaptation). symengine is not installed; the option ran
  without error on parameterised expressions in the sandbox, so the symengine path itself was not exercised.

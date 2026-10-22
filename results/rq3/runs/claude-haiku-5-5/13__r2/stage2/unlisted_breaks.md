# Breaks found by validation that are not in bc_final_list.json

These were not in the Stage-1 BC list (35 BCs, 111 patterns), so the locator could not find them and the
per-BC ledger has no entry to record them under. They were found by the declared validation commands
and repaired in Stage 2 so validation could pass. The Stage-1 list should be re-mined to add them.

## 1. `_resolve_parameters_` protocol gained a `recursive` argument

- Evidence: validation seq 15 (pre-repair pytest run) failed with
  `TypeError: _resolve_parameters_() takes 2 positional arguments but 3 were given`
  at `cirq/protocols/resolve_parameters.py:184` (`getter(param_resolver, recursive)`).
  cirq 0.13.1 `resolve_parameters(val, param_resolver, recursive=True)` calls the hook positionally with `recursive`.
- Repair: each client `_resolve_parameters_` now takes `recursive: bool` as a third argument. The bodies are unchanged;
  none of them used recursion. No client code calls these hooks directly.
- Files: paulicirq/linear_combinations.py, paulicirq/op_tree.py, paulicirq/gates/general_rotation.py,
  paulicirq/gates/gate_block.py, paulicirq/gates/pauli_exp_gates.py (3 hooks).

## 2. `StateVectorTrialResult.final_state` renamed to `final_state_vector`

- Evidence: validation seq 15 failed with `AttributeError: 'StateVectorTrialResult' object has no attribute 'final_state'`
  (tests/utils.py:65, tests/gates_test/pauli_exp_gates_test.py:168). Sandbox probe seq 19:
  `final_state_vector` is True and `final_state` is False on the 0.13.1 result object.
- Repair: `.final_state` -> `.final_state_vector` at the client's use in paulicirq/linear_combinations.py:161 and in the
  test helpers tests/utils.py (2 uses) and tests/gates_test/pauli_exp_gates_test.py (5 uses).
- Files: paulicirq/linear_combinations.py, tests/utils.py, tests/gates_test/pauli_exp_gates_test.py.

## Recommendation

Re-run Stage 1 with BC entries for the two breaks above (locatable as `method_removal` / `call` patterns on
`_resolve_parameters_` and `final_state`), then re-run Stage 2 so the ledger records them with their own dispositions.

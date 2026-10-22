# Precision review (locator.json -> locator2.json)

Only `?` was edited; ids, order and count are unchanged (74 patterns).

## `?` removed (generic member name, receivers normally constructed directly)
- BC 3 `Operator#power` (call, read; three fqns): `power` is a common name; `Operator` objects are built by direct import in client code.
- BC 4 `BasicSimulator#configuration` (call, read; two fqns): `configuration` is common across backends; `BasicSimulator` is built directly.
- BC 7 `QuantumCircuit#depth` (call, read; two fqns): generic name; circuits are built directly.

## `?` kept
- BC 5 and BC 6 `DAGCircuit#apply_operation_back`, `#apply_operation_front`, `#replace_block_with_op`: specific names; DAG objects are commonly passed to helper functions without annotations, so the receiver loses its provenance.
- BC 17 `DAGOpNode#op` (write): nodes are usually obtained in loops (`for node in dag.op_nodes()`), which the per-file resolver does not trace.
- Constructor targets (`#__init__`) and module/reference/import targets carry no `?`; the `?` flag does not apply to them.

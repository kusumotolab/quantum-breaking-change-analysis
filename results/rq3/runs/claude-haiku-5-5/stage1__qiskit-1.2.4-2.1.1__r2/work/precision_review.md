# Precision pass (locator.json -> locator2.json)

Patterns with `?` (untraced receiver, low confidence): 16 in total, all on member targets of
Qiskit-specific names. Each was checked against the generic-name and direct-import rules in
references/locator-language.md. Decision: keep `?` on all 16.

- BC 11 (Target pulse-calibration methods): `has_calibration`, `get_calibration`,
  `instruction_schedule_map`, `update_from_instruction_schedule_map`. Specific to Qiskit's Target API.
  Keep.
- BC 13 (BackendV2 pulse accessors): `drive_channel`, `measure_channel`, `acquire_channel`,
  `control_channel`, `instruction_schedule_map`. Specific to the BackendV2 interface. Keep.

No `?` was removed, and no pattern was added or reworded. locator2.json is byte-identical to
locator.json, which is the reviewed output. Non-`?` member patterns (e.g. Instruction#duration,
QuantumCircuit#calibrations) were already emitted with uncertain=false, so they match only receivers
the resolver traces to the class.

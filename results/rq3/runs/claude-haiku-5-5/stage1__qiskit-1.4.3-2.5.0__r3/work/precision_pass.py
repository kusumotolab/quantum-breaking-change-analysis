"""Precision pass: write locator2.json from locator.json by keeping '?' only where it is justified.

The BC list marks every member target uncertain, so locator.json carries '?' everywhere.
This pass removes '?' from members whose names are generic; the validator accepts a
pattern with or without the transformer's '?', and nothing else changes.
"""

import json
import sys

SRC, OUT = sys.argv[1], sys.argv[2]

# Member names specific to the library, whose receivers are often passed around
# unannotated (DAG, circuit, backend, target and commutation objects): keep '?'.
# Generic names (condition, duration, unit, configuration, assemble, cast, sort_key,
# commute, assign_parameters, copy_empty_like, calibrations) lose '?'.
JUSTIFIED = {
    "drive_channel", "measure_channel", "acquire_channel", "control_channel",
    "instruction_schedule_map", "has_calibration", "get_calibration",
    "update_from_instruction_schedule_map", "target_to_backend_properties",
    "has_calibration_for", "add_calibration",
    "c_if", "condition_bits", "control_flow_op_nodes", "measure_active", "draw",
    "qbit_argument_conversion", "cbit_argument_conversion", "cls_instances", "cls_prefix",
    "run_experiment", "load_basic_approximations", "save_basic_approximations",
    "commute_nodes",
}

with open(SRC, encoding="utf-8") as fh:
    locator = json.load(fh)

out = []
kept = dropped = 0
for entry in locator:
    kind, target, *rest = entry["pattern"].split(" ")
    if "#" in target:
        member = target.split("#", 1)[1].rstrip("?")
        base = target.rstrip("?")
        if member in JUSTIFIED:
            target = base + "?" if target.endswith("?") else base
            kept += target.endswith("?")
        else:
            target = base
            dropped += entry["pattern"].split(" ")[1].endswith("?")
    out.append({"pattern": " ".join([kind, target, *rest]), "changelogId": entry["changelogId"]})

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
    fh.write("\n")

print(f"{len(out)} patterns; '?' kept on {kept}, removed from {dropped} -> {OUT}")

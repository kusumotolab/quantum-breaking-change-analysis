"""Precision pass: write locatorN.json from locator.json by removing `?` only where the decision is 'no'."""
import json
import re
import sys

WORK = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.0-2.0.0__r1/work"
# members whose `?` is removed: constructors / class-level calls (no untraced receiver), and names too
# generic to match only this library's objects
DROP_Q = {
    "__init__", "from_configuration", "from_instruction", "draw", "calibrations", "calibration", "cast",
    "duration", "unit", "condition", "op", "sort_key", "configuration",
}
src = json.load(open(f"{WORK}/locator.json"))
out, log = [], []
for x in src:
    pat = x["pattern"]
    def repl(m):
        name = m.group(1)
        if name in DROP_Q:
            log.append((x["changelogId"], pat, f"#{name}"))
            return f"#{name}"
        return m.group(0)
    new = re.sub(r"#(\w+)\?", repl, pat)
    out.append({"pattern": new, "changelogId": x["changelogId"]})
json.dump(out, open(f"{WORK}/locatorN.json", "w"), indent=2)
with open(f"{WORK}/precision_notes.md", "w") as fh:
    fh.write("# Precision pass (locator.json -> locatorN.json)\n\n")
    fh.write("`?` removed (no untraced-receiver match) where the member is a constructor/class-level call or a generic name:\n\n")
    seen = set()
    for bcid, before, _ in log:
        if before in seen:
            continue
        seen.add(before)
        fh.write(f"- BC {bcid}: `{before}` -> `{re.sub(r'#(\\w+)\\?', r'#\\1', before)}`\n")
    fh.write("\n`?` kept (specific names, or instances commonly passed unannotated): c_if, condition_bits, "
             "has_calibration_for, add_calibration, measure_active, copy_empty_like (BlueprintCircuit family), "
             "cbit_argument_conversion, qbit_argument_conversion, cls_instances, cls_prefix, get_calibration, "
             "has_calibration, instruction_schedule_map, update_from_instruction_schedule_map, drive_channel, "
             "measure_channel, acquire_channel, control_channel, run_experiment, DAGCircuit/DAGDependency helpers.\n")
print("patterns", len(out), "question marks removed", len(log))

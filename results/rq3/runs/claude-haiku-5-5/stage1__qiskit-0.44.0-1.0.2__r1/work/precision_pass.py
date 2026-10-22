"""Precision pass: decide, per untraced-receiver `?`, whether it is worth matching.

Only the `?` suffix is edited; the array, order and changelogIds stay as the
transformer produced them (handoff.py refuses anything else).

`?` is dropped for member names that are generic in Python code, so that an
untraced receiver with the same attribute name in unrelated code would match:
  i, uc, iso          short names used as ordinary attributes
  header              generic (HTTP headers, config objects)
  register, index     Bit.register / Bit.index: generic attribute names
  __getitem__, __setitem__  dunders; subscripts are not matched anyway
  submit              generic (executors, job queues)
  passes              generic word for a container attribute
  draw                generic (plotting objects, matplotlib artists)

Kept: qasm, cnot/toffoli/fredkin/mct, bind_parameters, snapshot, squ, diagonal,
hamiltonian, ucrx/ucry/ucrz, extension_lib, num_ancilla_qubits, aquire_alignment,
wait_for_final_state, scoped_parameters/search_parameters, apply_operation_*
and the Instruction.qasm member: each is specific to qiskit or to the entry
point, and an untraced receiver of that name is plausibly a qiskit object.
"""
import json
import os
import re
import sys

WORK = os.path.dirname(os.path.abspath(__file__))
GENERIC = {"i", "uc", "iso", "header", "register", "index", "__getitem__",
           "__setitem__", "submit", "passes", "draw"}

src = os.path.join(WORK, "locator.json")
dst = os.path.join(WORK, "locator2.json")
with open(src) as fh:
    patterns = json.load(fh)

changed = []
for entry in patterns:
    # `?` sits right after the member name, before any filter: "call X#draw? omits:style@3".
    match = re.search(r"#([A-Za-z_][A-Za-z_0-9]*)\?", entry["pattern"])
    if match and match.group(1) in GENERIC:
        entry["pattern"] = entry["pattern"].replace(match.group(0), "#" + match.group(1), 1)
        changed.append(entry["pattern"])

with open(dst, "w") as fh:
    json.dump(patterns, fh, indent=2)
    fh.write("\n")
print("patterns:", len(patterns), "question marks removed:", len(changed))
sys.stdout.write("\n".join(sorted(set(changed))) + "\n")

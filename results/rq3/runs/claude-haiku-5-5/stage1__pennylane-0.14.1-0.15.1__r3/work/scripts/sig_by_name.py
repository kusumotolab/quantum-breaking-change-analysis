"""For public top-level functions/classes of the old tree whose module moved, compare signature with the same-named new definition."""
import ast
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT_OLD, ROOT_NEW = sys.argv[1], sys.argv[2]
from sig_sweep_lib import collect_defs  # noqa: E402

old = collect_defs(ROOT_OLD)
new = collect_defs(ROOT_NEW)
newmods = {}
for key, val in new.items():
    newmods.setdefault(key.split(":")[1], []).append((key, val))
out = []
for key, val in old.items():
    mod, name = key.split(":")
    if key in new:
        continue  # same module and name: handled by sig_sweep
    cands = newmods.get(name, [])
    if len(cands) == 1:
        nkey, nval = cands[0]
        if nval["sig"] != val["sig"]:
            out.append({"old": key, "new": nkey, "old_sig": val["sig"], "new_sig": nval["sig"],
                        "old_file": val["file"], "new_file": nval["file"]})
json.dump(out, sys.stdout, indent=1)

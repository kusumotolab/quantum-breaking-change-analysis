"""Precision pass: keep `?` only where the member name is specific to the removed API
and clients reach it through receivers the locator may not trace. Drop it for internal
helpers (never called by clients) and for the generic name `calibration`."""
import json, sys
src, dst = sys.argv[1], sys.argv[2]
DROP = {"cls_instances", "cls_prefix", "qbit_argument_conversion", "cbit_argument_conversion", "calibration"}
arr = json.load(open(src))
changed = 0
for entry in arr:
    pat = entry["pattern"]
    if not pat.endswith("?"):
        # `?` may sit before filters; handle the member-target form `...#name?`
        pass
    member = pat.split("#", 1)[1].split(" ")[0] if "#" in pat else None
    if member and member.endswith("?") and member[:-1] in DROP:
        entry["pattern"] = pat.replace(member, member[:-1], 1)
        changed += 1
json.dump(arr, open(dst, "w"), indent=2)
print(len(arr), "patterns;", changed, "`?` removed;", sum("?" in e["pattern"] for e in arr), "remain")

"""Check every BC target with symcheck at old and new tags. usage: verify_bc.py BC_JSON LIB"""
import json, subprocess, sys
bc = json.load(open(sys.argv[1]))["breaking_changes"]
lib = sys.argv[2]
HERE = "work/scratch"
def names_of(b):
    out = []
    for t in b["Changed_object"].get("targets", []):
        fq = t["fqn"] + (f".{t['member']}" if t.get("member") else "")
        out.append(fq)
    return out
allnames = sorted({n for b in bc for n in names_of(b)})
res = {}
for tag in ["0.25.0", "1.0.1"]:
    out = subprocess.run(["/usr/bin/python3", "-I", f"{HERE}/symcheck.py", lib, tag] + allnames,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    for line in out:
        st, rest = line.split(None, 1)
        name = rest.split("  [")[0]
        det = rest.split("  [", 1)[1].rstrip("]") if "  [" in rest else ""
        res.setdefault(name, {})[tag] = (st, det)
REMOVAL = {"class_removal", "method_removal", "alias_removal", "field_removal", "optional_param_removal", "var_keyword_removal"}
for b in bc:
    issues = []
    ctype = b["bc_type"]
    for n in names_of(b):
        r = res.get(n, {})
        old = r.get("0.25.0", ("?", ""))[0]
        new = r.get("1.0.1", ("?", ""))[0]
        if old != "EXISTS":
            issues.append(f"old {old}: {n} [{r.get('0.25.0',('',''))[1]}]")
        if ctype in REMOVAL or (ctype is None and b["Changed_object"]["type"] == "import" and "removed" in b["BC_description"]):
            if new != "MISSING":
                issues.append(f"new {new}: {n} [{r.get('1.0.1',('',''))[1]}]")
        elif new == "EXISTS" and ctype in REMOVAL:
            issues.append(f"new still exists: {n}")
    if b["Changed_object"]["type"] in ("environment",):
        continue
    flag = "OK " if not issues else "CHK"
    print(f"{flag} BC{b['Id'] if 'Id' in b else ''} {ctype} {b['Changed_object']['type']} n={len(names_of(b))} :: {b['BC_description'][:70]}")
    for i in issues:
        print("      ", i)

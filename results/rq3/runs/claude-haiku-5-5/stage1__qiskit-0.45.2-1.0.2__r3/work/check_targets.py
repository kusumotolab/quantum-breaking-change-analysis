"""Sanity check: every target symbol of the BC list must be defined or re-exported in the 0.45.2 tree.

Scratch script in work_dir. For each target, the leaf name (member or last fqn component) must appear as a
class/def/assignment/import name in the old source (src-old). Reports what is not found, so the
targets can be reviewed. Module targets are checked by path.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_ROOT = os.path.join(HERE, "src-old")
NEW_ROOT = os.path.join(HERE, "src-new")


def sources(root):
    for dirpath, _, files in os.walk(root):
        for f in files:
            if f.endswith(".py"):
                path = os.path.join(dirpath, f)
                with open(path, encoding="utf-8", errors="replace") as fh:
                    yield path, fh.read()


def module_exists(root, fqn):
    parts = fqn.split(".")
    for cut in range(len(parts), 0, -1):
        base = os.path.join(root, *parts[:cut])
        if os.path.isdir(base) or os.path.isfile(base + ".py"):
            return cut == len(parts)  # full path exists as a module/package
    return False


def name_defined(texts, name):
    pat = re.compile(
        rf"^\s*(class|def)\s+{re.escape(name)}\b|^\s*{re.escape(name)}\s*=|"
        rf"\bimport\b[^\n]*\b{re.escape(name)}\b|^\s+{re.escape(name)},\s*$|\"{re.escape(name)}\"",
        re.M,
    )
    return any(pat.search(t) for t in texts)


def main():
    bcs = json.load(open(os.path.join(HERE, "bc_final_list.json"), encoding="utf-8"))["breaking_changes"]
    old_texts = [t for _, t in sources(os.path.join(OLD_ROOT, "qiskit"))]
    missing = []
    for bc in bcs:
        for t in bc["Changed_object"].get("targets", []):
            fqn, member = t["fqn"], t["member"]
            if member is None:
                leaf = fqn.split(".")[-1]
                if fqn.startswith("qiskit.") and (module_exists(os.path.join(OLD_ROOT, "qiskit"), fqn[len("qiskit."):])
                                                  or name_defined(old_texts, leaf)):
                    continue
                missing.append((bc["Id"], fqn, member))
            else:
                # a member must be reached through a class: the owner must be defined as a class in 0.45.2
                owner = fqn.split(".")[-1]
                is_class = any(re.search(rf"^class {re.escape(owner)}\b", t, re.M) for t in old_texts)
                if not is_class and owner != "Estimator":
                    missing.append((bc["Id"], fqn, member, "owner is not a class in 0.45.2"))
                    continue
                if member == "__init__" or name_defined(old_texts, member):
                    continue
                missing.append((bc["Id"], fqn, member))
    for m in missing:
        print("NOT FOUND in 0.45.2 tree:", m)
    print(f"checked {sum(len(b['Changed_object'].get('targets', [])) for b in bcs)} targets; {len(missing)} not found")
    return 0


if __name__ == "__main__":
    sys.exit(main())

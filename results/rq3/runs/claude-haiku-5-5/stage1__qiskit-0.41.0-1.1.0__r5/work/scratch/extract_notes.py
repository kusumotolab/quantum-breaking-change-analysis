"""Dump upgrade/deprecation/fix sections of reno notes added between two tags."""
import subprocess
import sys

import yaml

LIB = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-0.41.0-1.1.0__r5/library"
NEW = "1.1.0"
SECTIONS = ("upgrade", "deprecations", "issues")

paths = [p.strip() for p in open(sys.argv[1]) if p.strip()]
for path in sorted(paths):
    text = subprocess.run(["git", "-C", LIB, "show", f"{NEW}:{path}"],
                          capture_output=True, text=True, check=True).stdout
    try:
        doc = yaml.safe_load(text) or {}
    except yaml.YAMLError as exc:
        print(f"## {path}\nPARSE ERROR {exc}\n")
        continue
    picked = {k: doc[k] for k in SECTIONS if doc.get(k)}
    if not picked:
        continue
    print(f"## {path}")
    for key, items in picked.items():
        for item in items if isinstance(items, list) else [items]:
            if isinstance(item, dict):
                for k, v in item.items():
                    print(f"[{key}:{k}]")
                    print(str(v).rstrip())
            else:
                print(f"[{key}]")
                print(str(item).rstrip())
    print()

#!/usr/bin/env python3
"""Which modules export a given name at each tag (AST-only; uses ast_api_diff.Snapshot)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ast_api_diff import Snapshot, read_tree  # noqa: E402

repo, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
names = sys.argv[4:]
snaps = {tag: Snapshot(read_tree(repo, tag, "pennylane")) for tag in (old, new)}
for name in names:
    for tag, snap in snaps.items():
        mods = sorted(m for m in snap.modules if not any(p.startswith("_") for p in m.split(".")))
        hits = [m for m in mods if name in snap.exports(m)]
        print(f"{tag:8s} {name:22s} -> {hits}")

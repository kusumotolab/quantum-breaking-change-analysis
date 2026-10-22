"""For each (module_path, name) pair, report whether the module binds name at two tags.

Usage: entry_points.py REPO OLD NEW < pairs   (pairs: "module_path name" per line)
Sources are read with `git show`; nothing from the repo is imported or executed.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exported_names import names_for  # noqa: E402

repo, old, new = sys.argv[1:4]
for line in sys.stdin:
    if not line.strip():
        continue
    path, name = line.split()
    a = names_for(repo, old, path) or set()
    b = names_for(repo, new, path) or set()
    flag = lambda s: "Y" if name in s else "-"
    print(f"{flag(a)}{flag(b)}  {path}  {name}")

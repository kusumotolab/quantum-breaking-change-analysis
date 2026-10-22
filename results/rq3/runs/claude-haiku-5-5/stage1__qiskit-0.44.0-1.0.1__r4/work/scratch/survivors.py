import sys
removed = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
added = [l.rstrip("\n").split("\t") for l in open(sys.argv[2])]
added_names = {}
for name, kind, sig in added:
    added_names.setdefault(name.split(".")[-1], []).append(name)
for name, kind, sig in removed:
    if kind not in ("class", "function"):
        continue
    simple = name.split(".")[-1]
    if simple in added_names:
        print("MOVED?", name, "->", ",".join(added_names[simple][:3]))
    else:
        print("GONE", name, sig)

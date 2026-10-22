import json, re, sys

def dump(nb):
    return json.dumps(nb, indent=1, ensure_ascii=False) + "\n"

def indent_of(s):
    return len(s) - len(s.lstrip())

def patch(nb):
    changed = 0
    for cell in nb["cells"]:
        if cell.get("cell_type") != "code":
            continue
        src = cell["source"]
        i = 0
        while i < len(src):
            if not re.search(r"(?<![\w.])transpile\(", src[i]):
                i += 1
                continue
            ind = indent_of(src[i])
            j = i + 1
            while j < len(src) and not (src[j].strip().startswith(")") and indent_of(src[j]) == ind):
                j += 1
            if j >= len(src):
                raise SystemExit("unterminated transpile call in cell")
            block = src[i:j]
            if any("optimization_level" in b for b in block):
                i = j + 1
                continue
            args = [b for b in src[i + 1:j] if b.strip()]
            arg_ind = indent_of(args[0])
            last = src[j - 1]
            if not last.rstrip().endswith(","):
                src[j - 1] = last.rstrip("\n") + ",\n"
            src.insert(j, " " * arg_ind + "optimization_level=1\n")
            changed += 1
            i = j + 2
    return changed

path, mode = sys.argv[1], sys.argv[2]
raw = open(path, encoding="utf-8").read()
nb = json.loads(raw)
if mode == "roundtrip":
    print("identical" if dump(nb) == raw else "DIFFERENT")
else:
    n = patch(nb)
    open(path, "w", encoding="utf-8").write(dump(nb))
    print(path, "calls patched:", n)

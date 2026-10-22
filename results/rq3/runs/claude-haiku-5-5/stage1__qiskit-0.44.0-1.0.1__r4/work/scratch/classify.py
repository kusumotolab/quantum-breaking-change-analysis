import sys
# classify sigchanged.txt lines: name, kinds, "old -> new"
def parse(s):
    s = s.strip()[1:-1]
    return [p for p in s.split(",") if p] if s else []
out = []
for line in open(sys.argv[1]):
    name, kind, rest = line.rstrip("\n").split("\t")
    old, new = [parse(x.strip()) for x in rest.split(" -> ")]
    on = {p.rstrip("=").lstrip("*"): p for p in old}
    nn = {p.rstrip("=").lstrip("*"): p for p in new}
    tags = []
    for k in on:
        if k not in nn and k != "self":
            tags.append(f"removed:{k}")
    for k in nn:
        if k not in on and k != "self" and not nn[k].endswith("=") and not nn[k].startswith("*"):
            tags.append(f"added_required:{k}")
    for k in nn:
        if k not in on and nn[k].endswith("="):
            tags.append(f"added_optional:{k}")
    for k in on:
        if k in nn and on[k].endswith("=") and not nn[k].endswith("="):
            tags.append(f"default_removed:{k}")
        if k in nn and not on[k].endswith("=") and nn[k].endswith("=") and k != "self":
            tags.append(f"default_added:{k}")
    oldpos = [k for k in on if not on[k].startswith("*")]
    newpos = [k for k in nn if not nn[k].startswith("*")]
    common = [k for k in oldpos if k in nn]
    if [k for k in newpos if k in on] != common:
        tags.append("reordered")
    if any(t.startswith(("removed", "added_required", "default_removed", "reordered")) or t.startswith("default_added") for t in tags):
        out.append(f"{name}\t{kind}\t{' '.join(tags)}\t{rest}")
print("\n".join(out))

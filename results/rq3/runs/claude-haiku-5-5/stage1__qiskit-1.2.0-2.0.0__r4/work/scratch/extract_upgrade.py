import re, sys
# Print only the upgrade*/deprecations* sections of each dumped note.
cur_file, cur_key = None, None
out = []
for line in open(sys.argv[1], encoding="utf-8"):
    file_, _, rest = line.partition(": ")
    if not rest:
        continue
    m = re.match(r"^([A-Za-z_0-9]+):\s*$", rest)
    if m:
        cur_file, cur_key = file_, m.group(1)
        if re.match(r"^(upgrade|deprecations)", cur_key):
            out.append(f"### {file_} [{cur_key}]")
        continue
    if cur_key and re.match(r"^(upgrade|deprecations)", cur_key):
        out.append(rest.rstrip("\n"))
print("\n".join(out))

import re, sys
from collections import defaultdict
def load(path, tag):
    d = defaultdict(list)
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"^%s:([^:]+):(\d+):\s*(?:def|class) ([A-Za-z][A-Za-z0-9_]*)" % tag, line)
        if m:
            d[m.group(3)].append((m.group(1), int(m.group(2))))
    return d
old = load(sys.argv[1], "0.45.2")
new = load(sys.argv[2], "1.0.2")
gone = sorted(n for n in old if n not in new and not n.startswith("_"))
print(len(old), len(new), len(gone))
for n in gone:
    print(n, old[n][0][0], old[n][0][1])

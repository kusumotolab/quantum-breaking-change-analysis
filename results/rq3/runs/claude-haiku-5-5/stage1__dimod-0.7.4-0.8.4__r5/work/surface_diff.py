# Symbol-level diff of two api_surface.py outputs: prints names removed (old only) and added (new only), per module.
import sys
def load(p):
    d = {}
    for line in open(p, encoding='utf-8'):
        if ': ' not in line or line.startswith('<unknown>'):
            continue
        mod, _, rest = line.partition(': ')
        d[mod] = set(x.strip() for x in rest.strip().split(',') if x.strip())
    return d
old, new = load(sys.argv[1]), load(sys.argv[2])
for mod in sorted(set(old) | set(new)):
    o, n = old.get(mod), new.get(mod)
    if o is None:
        print(f'+MODULE {mod}: {sorted(n)}'); continue
    if n is None:
        print(f'-MODULE {mod}'); continue
    rem, add = sorted(o - n), sorted(n - o)
    if rem: print(f'-{mod}: {", ".join(rem)}')
    if add: print(f'+{mod}: {", ".join(add)}')

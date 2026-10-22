# Precision pass: writes locatorN.json from locator.json, removing the untraced-receiver `?`
# only for generic member names (to_json, from_json, sample). Everything else is copied unchanged.
import json, re, sys
src, dst = sys.argv[1], sys.argv[2]
GENERIC = re.compile(r'#(to_json|from_json|sample)\?$')
out, removed = [], 0
for entry in json.load(open(src, encoding='utf-8')):
    p = entry['pattern']
    if GENERIC.search(p):
        p = p[:-1]
        removed += 1
    out.append({**entry, 'pattern': p})
with open(dst, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2)
    f.write('\n')
print(f'{len(out)} patterns written, {removed} `?` removed')

"""Precision pass: decide each `?` in locator.json and write locatorN.json (only `pattern` strings change).

Decisions (see the printed table):
- to_json / from_json: REMOVE `?`. Generic verbs; many unrelated libraries define to_json (e.g. pandas).
  The classmethod from_json is normally reached through the class, which is traced without `?`.
- to_bson / from_bson, samples_matrix / data_vectors, variable_labels, to_ising: KEEP `?`.
  Names specific to dimod; BQM and Response objects are passed around unannotated.
- linear / quadratic: KEEP `?`. BQMs are commonly passed into functions without annotations.
"""
import json
import os

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REMOVE = {'to_json', 'from_json'}

with open(os.path.join(WORK, 'locator.json'), encoding='utf-8') as f:
    patterns = json.load(f)

out = []
for p in patterns:
    pat = p['pattern']
    if pat.endswith('?') and pat.rsplit('#', 1)[-1][:-1] in REMOVE:
        pat = pat[:-1]
    out.append({'pattern': pat, 'changelogId': p['changelogId']})

with open(os.path.join(WORK, 'locatorN.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2)
    f.write('\n')

kept = sorted({p['pattern'] for p in out if p['pattern'].endswith('?')})
removed = sorted({a['pattern'] for a, b in zip(patterns, out) if a['pattern'] != b['pattern']})
print('patterns:', len(out))
print('`?` removed:', len(removed))
for r in removed:
    print('  -', r)
print('`?` kept:', len(kept))
for k in kept:
    print('  +', k)

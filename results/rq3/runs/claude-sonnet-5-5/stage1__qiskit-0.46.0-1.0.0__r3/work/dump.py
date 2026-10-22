import re,glob
for f in sorted(glob.glob('releasenotes/notes/1.0/*.yaml')):
    sec=None
    out=[]
    for l in open(f):
        m=re.match(r'^(\w+):',l)
        if m: sec=m.group(1)
        if sec and (sec.startswith('upgrade') or sec.startswith('deprecations')): out.append(l.rstrip())
    if out: print('##',f.split('/')[-1]);print('\n'.join(out))

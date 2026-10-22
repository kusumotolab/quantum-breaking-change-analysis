import sys,subprocess,re
sec=sys.argv[1]
files=subprocess.check_output(['git','diff','--name-only','--no-renames','--diff-filter=AM','1.2.4','2.1.2','--','releasenotes/notes/1.3','releasenotes/notes/2.0','releasenotes/notes/2.1']).decode().split()
for f in sorted(files):
    if not f.endswith('.yaml'): continue
    out=[];on=False
    for l in open(f):
        m=re.match(r'^(\w+):',l)
        if m: on=m.group(1).startswith(sec); continue
        if on: out.append(l.rstrip())
    if out: print('###',f.replace('releasenotes/notes/','')); print('\n'.join(out))

import subprocess,re
out=subprocess.check_output(['git','diff','--name-only','--diff-filter=A','1.2.0','2.0.0','--','releasenotes/notes']).decode().split()
for f in out:
    if not f.endswith('.yaml'):continue
    t=subprocess.check_output(['git','show','2.0.0:'+f]).decode()
    cur=None;buf=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):',line)
        if m: cur=m.group(1)
        if cur and cur.startswith(('upgrade','deprecations','critical')): buf.append(line)
    if buf: print('## '+f); print('\n'.join(buf)); print()

import subprocess,re
for f in open('/tmp/added.txt').read().split():
    t=subprocess.run(['git','show','2.2.0:'+f],capture_output=True,text=True).stdout
    out=[];cur=None
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); continue
        if cur and (cur.startswith('upgrade') or cur.startswith('deprecations')): out.append(l)
    if out: print('##',f); print('\n'.join(out))

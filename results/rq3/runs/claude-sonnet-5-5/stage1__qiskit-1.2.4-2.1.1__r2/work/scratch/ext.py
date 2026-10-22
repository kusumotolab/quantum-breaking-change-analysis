import sys,subprocess,re
secs=sys.argv[1].split(',')
ls=lambda t:set(subprocess.check_output(['git','ls-tree','-r','--name-only',t,'releasenotes/notes']).decode().split('\n'))
old=ls('1.2.4')
for f in sorted(ls('2.1.1')-old):
    if not f.endswith('.yaml'): continue
    txt=subprocess.check_output(['git','show','2.1.1:'+f]).decode()
    cur=None; out=[]
    for l in txt.split('\n'):
        m=re.match(r'^(\w+):',l)
        if m: cur=m.group(1)
        if cur and any(cur.startswith(s) for s in secs): out.append(l)
    if out: print('###',f); print('\n'.join(out))

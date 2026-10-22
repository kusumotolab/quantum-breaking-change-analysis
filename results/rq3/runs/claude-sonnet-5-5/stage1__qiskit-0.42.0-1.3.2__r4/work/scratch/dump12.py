import subprocess,sys,re
L='library'
out=[x for x in subprocess.check_output(['git','-C',L,'ls-tree','-r','--name-only','1.2.4','releasenotes/notes/1.2'],text=True).split()]
old={p.split('/')[-1] for p in subprocess.check_output(['git','-C',L,'ls-tree','-r','--name-only','0.23.2','releasenotes/notes'],text=True).split() if re.search(r'notes/0\.\d+/',p)}
out=[f for f in out if f.split('/')[-1] not in old]
secs=sys.argv[1].split(',')
for f in sorted(out):
    txt=subprocess.check_output(['git','-C',L,'show','1.2.4:'+f],text=True)
    cur=None;buf=[]
    def flush():
        if cur and any(cur.startswith(x) for x in secs) and buf: print('###',f.replace('releasenotes/notes/',''),cur); print('\n'.join(buf)); print()
    for line in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m:
            flush(); cur=m.group(1); buf=[]
        else: buf.append(line)
    flush()

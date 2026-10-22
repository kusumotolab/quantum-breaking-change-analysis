import subprocess,re
def sh(*a): return subprocess.run(a,capture_output=True,text=True).stdout
new=set(sh('git','ls-tree','-r','--name-only','2.2.0','releasenotes/notes').split())
old=set(sh('git','ls-tree','-r','--name-only','1.4.4','releasenotes/notes').split())
out=[]
for f in sorted(new-old):
    txt=sh('git','show','2.2.0:'+f)
    cur=None;buf=[]
    for line in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1); continue
        if cur and (cur.startswith('upgrade') or cur.startswith('deprecations') ):
            out.append((f,cur,line))
res=[];last=None
for f,c,l in out:
    if (f,c)!=last: res.append(f"\n### {f} [{c}]"); last=(f,c)
    res.append(l)
open('/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.4-2.2.0__r5/work/notes_up.txt','w').write("\n".join(res))

import subprocess,re
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=AM','1.2.4','1.4.6','--','releasenotes/notes']).decode().split()
out=[]
for f in files:
    t=subprocess.check_output(['git','-C',L,'show','1.4.6:'+f]).decode()
    sec=None;buf=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m:
            sec=m.group(1);continue
        if sec and sec.split('_')[0] in('upgrade','deprecations','critical'):
            out.append((f,sec,line))
res=[];cur=None
for f,s,l in out:
    k=(f,s)
    if k!=cur: res.append(f"\n## {f} [{s}]"); cur=k
    res.append(l)
open('work/scratch/notes14.txt','w').write('\n'.join(res))

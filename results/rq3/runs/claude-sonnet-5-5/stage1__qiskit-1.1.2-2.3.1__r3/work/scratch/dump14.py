import subprocess,re
L='library'
files=[f for f in subprocess.check_output(['git','-C',L,'ls-tree','-r','--name-only','1.4.0','releasenotes/notes/1.4']).decode().split()]
out=[]
for f in sorted(files):
    t=subprocess.check_output(['git','-C',L,'show','1.4.0:'+f]).decode()
    cur=None;buf=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):',line)
        if m: cur=m.group(1)
        if cur and cur.startswith(('upgrade','deprecations','critical')): buf.append(line)
    if buf: out.append(f"### {f}\n"+"\n".join(buf)+"\n")
open('work/scratch/notes14.txt','w').write('\n'.join(out))
print(len(files),len(out))

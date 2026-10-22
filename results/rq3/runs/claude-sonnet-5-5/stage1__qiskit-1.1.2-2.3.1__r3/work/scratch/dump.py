import subprocess,re
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=A','1.1.2','2.3.1','--','releasenotes/notes']).decode().split()
out=[]
for f in sorted(files):
    t=subprocess.check_output(['git','-C',L,'show','2.3.1:'+f]).decode()
    cur=None;buf=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):',line)
        if m:
            cur=m.group(1)
        if cur and cur.startswith(('upgrade','deprecations','critical')):
            buf.append(line)
    if buf: out.append(f"### {f}\n"+"\n".join(buf)+"\n")
open('work/scratch/notes.txt','w').write('\n'.join(out))
print(len(files),len(out))

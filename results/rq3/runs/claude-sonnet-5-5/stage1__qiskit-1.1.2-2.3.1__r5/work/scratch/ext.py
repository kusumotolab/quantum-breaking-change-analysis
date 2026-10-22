import subprocess,re
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=A','1.1.2','2.3.1','--','releasenotes/notes']).decode().split()
out=[]
for f in sorted(files):
    t=subprocess.check_output(['git','-C',L,'show','2.3.1:'+f]).decode().splitlines()
    on=False;buf=[]
    for l in t:
        m=re.match(r'^([a-z_]+):',l)
        if m: on=m.group(1).startswith(('upgrade','deprecations'))
        if on: buf.append(l)
    if buf: out.append("## "+f+"\n"+"\n".join(buf)+"\n")
open('work/scratch/upg.txt','w').write("\n".join(out))

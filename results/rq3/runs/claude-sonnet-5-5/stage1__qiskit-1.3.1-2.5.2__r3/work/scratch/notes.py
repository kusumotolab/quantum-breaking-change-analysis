import subprocess,re
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--diff-filter=AM','--name-only','1.3.1','2.5.2','--','releasenotes/notes']).decode().split()
out=open('work/scratch/notes_upgrade.txt','w')
for f in files:
    t=subprocess.check_output(['git','-C',L,'show','2.5.2:'+f]).decode()
    sec='';buf=[]
    for line in t.splitlines():
        m=re.match(r'^([\w-]+):',line)
        if m:
            sec=m.group(1)
            if sec.startswith(('upgrade','deprecations','prelude')): out.write(f"\n### {f} [{sec}]\n")
            continue
        if sec.startswith(('upgrade','deprecations','prelude')): out.write(line+"\n")

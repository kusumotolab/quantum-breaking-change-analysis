import subprocess,re
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=AM','1.1.2','2.3.1','--','releasenotes/notes']).decode().split()
out=open('work/upgrade_notes.txt','w')
for f in files:
    if not f.endswith('.yaml'):continue
    txt=subprocess.check_output(['git','-C',L,'show','2.3.1:'+f]).decode()
    cur=None;buf=[]
    secs=[]
    for line in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m:
            if cur: secs.append((cur,buf))
            cur=m.group(1);buf=[]
        elif cur: buf.append(line)
    if cur: secs.append((cur,buf))
    for s,b in secs:
        if s.startswith('upgrade'):
            out.write(f"### {f} [{s}]\n"+"\n".join(b)+"\n\n")

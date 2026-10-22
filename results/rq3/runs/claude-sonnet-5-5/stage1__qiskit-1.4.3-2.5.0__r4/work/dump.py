import subprocess,sys,re
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=A','1.4.3','2.5.0','--','releasenotes/notes']).decode().split()
want=sys.argv[1:]
for f in sorted(files):
    t=subprocess.check_output(['git','-C',L,'show','2.5.0:'+f]).decode()
    cur=None;out=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1); continue
        if cur and any(cur.startswith(w) for w in want) and line.strip(): out.append(line.strip())
    if out: print('###',f); print(' '.join(out))

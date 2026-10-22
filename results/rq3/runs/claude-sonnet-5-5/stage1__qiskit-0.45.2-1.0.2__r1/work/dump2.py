import subprocess,sys,re
L=sys.argv[1]
out=subprocess.run(['git','-C',L,'log','--diff-filter=AM','--name-only','--format=C %H','0.45.2..1.0.2','--','releasenotes/notes'],capture_output=True,text=True).stdout
seen=set()
want={'prelude','upgrade','deprecations','critical','security'}
c=None
items=[]
for line in out.splitlines():
    if line.startswith('C '): c=line[2:]; continue
    if not line.strip(): continue
    if line in seen: continue
    seen.add(line); items.append((c,line))
for c,p in items:
    t=subprocess.run(['git','-C',L,'show',c+':'+p],capture_output=True,text=True).stdout
    cur=None
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m:
            cur=m.group(1)
            if cur in want: print('=====',c[:9],p,cur)
            continue
        if cur in want: print(l)

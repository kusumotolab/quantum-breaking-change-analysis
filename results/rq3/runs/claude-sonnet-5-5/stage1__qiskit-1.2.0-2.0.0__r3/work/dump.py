import subprocess,sys,re
L='../library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=AM','1.2.0','2.0.0','--','releasenotes/notes/1.3','releasenotes/notes/2.0','releasenotes/notes/1.2'],text=True).split()
secs=set(sys.argv[1:])
ALL=len(sys.argv)==1
for f in files:
    t=subprocess.check_output(['git','-C',L,'show','2.0.0:'+f],text=True).splitlines()
    cur=None;out=[]
    for l in t:
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); 
        if (cur in secs or (ALL and cur and re.match(r'(upgrade|deprecations|prelude)',cur))) and not m: out.append(l)
    if any(x.strip() for x in out):
        print('###',f.split('notes/')[1]); print('\n'.join(out))

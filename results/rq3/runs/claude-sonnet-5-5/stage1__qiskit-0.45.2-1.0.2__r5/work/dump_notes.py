import subprocess,sys,re
repo=sys.argv[1]
files=subprocess.check_output(['git','-C',repo,'diff','--name-only','--diff-filter=AMR','0.45.2','1.0.2','--','releasenotes/notes'],text=True).split()
files=[f for f in files if re.search(r'notes/(1\.0|0\.45)/|notes/[^/]*$',f)]
for f in files:
    t=subprocess.check_output(['git','-C',repo,'show','1.0.2:'+f],text=True)
    # sections: top-level keys
    cur=None;out=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1);continue
        if (cur or '').startswith(('upgrade','deprecations','prelude')) and line.strip(): out.append(line.strip())
    if out: print('##',f.split('/')[-1][:60],'\n'+' '.join(out)+'\n')

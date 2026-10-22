import subprocess,sys,re
L=sys.argv[1]
out=subprocess.run(['git','-C',L,'diff','--name-status','--diff-filter=AR','0.45.2','1.0.2','--','releasenotes/notes'],capture_output=True,text=True).stdout
want={'prelude','upgrade','deprecations','critical','security'}
for line in out.splitlines():
    p=line.split('\t')[-1]
    t=subprocess.run(['git','-C',L,'show','1.0.2:'+p],capture_output=True,text=True).stdout
    cur=None
    buf=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m:
            cur=m.group(1); 
            if cur in want: print('=====',p,cur)
            continue
        if cur in want: print(l)

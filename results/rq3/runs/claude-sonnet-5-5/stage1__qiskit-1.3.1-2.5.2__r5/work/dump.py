import sys,subprocess,re
out=open(sys.argv[1],'w')
files=subprocess.check_output(['git','diff','--name-only','--diff-filter=A','1.3.1','2.5.2','--','releasenotes/notes']).decode().split()
for f in sorted(files):
    if not f.endswith('.yaml'): continue
    txt=subprocess.check_output(['git','show','2.5.2:'+f]).decode()
    cur=None;buf=[]
    res=[]
    for l in txt.splitlines():
        m=re.match(r'^(\w+):',l)
        if m:
            cur=m.group(1) if re.match(r'(upgrade|deprecations|critical)',m.group(1)) else None
            if cur: res.append('['+cur+']')
            continue
        if cur and l.strip(): res.append(l)
    if res: out.write('\n### '+f+'\n'+'\n'.join(res)+'\n')

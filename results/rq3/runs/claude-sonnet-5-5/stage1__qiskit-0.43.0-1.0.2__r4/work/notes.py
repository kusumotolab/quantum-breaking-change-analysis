import sys,subprocess,re
files=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','0.24.0','1.0.2','--','releasenotes/notes'],text=True).split()
sec=sys.argv[1].split(',')
old=tuple('0.%d'%i for i in range(9,24))
for f in files:
    p=f.split('/')[2]
    if p in old: continue
    txt=subprocess.check_output(['git','show','1.0.2:'+f],text=True)
    cur=None;out=[]
    for l in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1);continue
        if cur and any(cur==s or cur.startswith(s+'_') for s in sec): out.append(l.strip())
    if out:
        print('##',f.replace('releasenotes/notes/',''));print(' '.join(out))

import sys,subprocess,re
L='../library'
secs=sys.argv[1].split(',')
for f in open('notes_changed.txt').read().split():
    t=subprocess.run(['git','-C',L,'show','1.0.2:'+f],capture_output=True,text=True).stdout
    cur=None;buf=[]
    out=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1); continue
        if cur and any(cur==s or cur.startswith(s+'_') for s in secs): out.append((cur,line))
    if out:
        print('###',f.replace('releasenotes/notes/',''))
        for c,l in out: print(l)
        print()

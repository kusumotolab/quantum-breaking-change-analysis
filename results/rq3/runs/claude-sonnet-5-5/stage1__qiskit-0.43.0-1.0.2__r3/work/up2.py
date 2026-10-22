import subprocess,re,sys
files=[l for l in open('/tmp/notes.txt').read().split() if '/1.0/' in l or '/0.45/' in l]
skip=sys.argv[1:]
for f in files:
    if any(s in f for s in skip): continue
    t=subprocess.run(['git','show','1.0.2:'+f],capture_output=True,text=True).stdout
    cur=None;out=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):',l)
        if m: cur=m.group(1); continue
        if cur and (cur.startswith('upgrade') or cur=='critical'): out.append(l)
    if out: print('##',f); print('\n'.join(out)[:1800]); print()

import subprocess,re
files=open('/tmp/notes.txt').read().split()
for f in files:
    t=subprocess.run(['git','show','1.0.2:'+f],capture_output=True,text=True).stdout
    cur=None;out=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); continue
        if cur in('upgrade','deprecations'): out.append(l)
    if out: print('##',f.split('notes/')[1]); print('\n'.join(out)[:900]); print()

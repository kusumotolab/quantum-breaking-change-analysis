import re,subprocess
out=[]
for f in open('work/notes_changed.txt').read().split():
    r=subprocess.run(['git','-C','library','show','2.2.0:'+f],capture_output=True,text=True)
    if r.returncode: continue
    keep=False; buf=[]
    for l in r.stdout.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: keep=m.group(1).startswith('upgrade'); 
        if keep: buf.append(l)
    if buf: out.append('### '+f+'\n'+'\n'.join(buf)+'\n')
open('work/upgrade_notes.txt','w').write('\n'.join(out))
print(len(out))

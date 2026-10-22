import subprocess,re
for f in open('../work/scratch/notes.txt').read().split():
    t=subprocess.run(['git','show','0.21.0:'+f],capture_output=True,text=True).stdout
    cur=None;out=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):',l)
        if m: cur=m.group(1)
        if cur in('upgrade','deprecations'): out.append(l)
    if out: print('###',f.split('notes/')[-1]);print('\n'.join(out))

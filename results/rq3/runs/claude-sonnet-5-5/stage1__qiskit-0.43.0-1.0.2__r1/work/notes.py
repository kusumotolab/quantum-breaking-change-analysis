import subprocess,re
L='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.43.0-1.0.2__r1/library'
out=subprocess.check_output(['git','-C',L,'diff','--no-renames','--name-only','--diff-filter=A','0.24.0','1.0.2','--','releasenotes/notes']).decode().split()
o=open('notes_dump.txt','w');n=0
for f in out:
    if not f.endswith('.yaml'): continue
    txt=subprocess.check_output(['git','-C',L,'show','1.0.2:'+f]).decode()
    cur=None;keep=[]
    for line in txt.splitlines():
        m=re.match(r'^(\w+):',line)
        if m: cur=m.group(1)
        if (cur or '').startswith(('upgrade','deprecations')) and not m: keep.append(line)
        elif (cur or '').startswith(('upgrade','deprecations')) and m: keep.append('['+cur+']')
    if keep:
        n+=1;o.write('### '+f+'\n'+'\n'.join(keep)+'\n\n')
print(n)

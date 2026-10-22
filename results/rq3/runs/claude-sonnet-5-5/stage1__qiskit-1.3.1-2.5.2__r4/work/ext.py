import sys,subprocess,re
lib='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.3.1-2.5.2__r4/library'
secs=sys.argv[1].split(',')
for f in open('notes_added.txt').read().split():
    t=subprocess.check_output(['git','-C',lib,'show','2.5.2:'+f],text=True)
    cur=None;out=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); continue
        if cur in secs: out.append(l)
    if out: print('##',f.replace('releasenotes/notes/',''));print('\n'.join(out))

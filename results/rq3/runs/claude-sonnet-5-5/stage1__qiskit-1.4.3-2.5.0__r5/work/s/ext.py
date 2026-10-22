import subprocess,re,sys
L='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.3-2.5.0__r5/library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=AM','1.4.3','2.5.0','--','releasenotes/notes']).decode().split()
secs=sys.argv[1].split(',')
for f in files:
    if not re.search(r'notes/2\.\d\/',f) and not '/2.' in f:continue
    t=subprocess.check_output(['git','-C',L,'show','2.5.0:'+f]).decode()
    cur=None;out=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1);continue
        if cur and cur.split('_')[0] in secs: out.append(line)
    if out: print('##',f.replace('releasenotes/notes/',''));print('\n'.join(out));print()

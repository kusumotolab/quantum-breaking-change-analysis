import subprocess,re,sys
lib='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.42.0-1.3.2__r2/library'
files=subprocess.check_output(['git','-C',lib,'diff','--name-only','--diff-filter=A','0.23.2','1.3.2','--','releasenotes/notes']).decode().split()
want=sys.argv[1]
for f in files:
    t=subprocess.check_output(['git','-C',lib,'show','1.3.2:'+f]).decode()
    m=re.search(r'^%s:\n(.*?)(?=^\w+:|\Z)'%want,t,re.S|re.M)
    if m: print('##',f.replace('releasenotes/notes/',''));print(m.group(1).rstrip())

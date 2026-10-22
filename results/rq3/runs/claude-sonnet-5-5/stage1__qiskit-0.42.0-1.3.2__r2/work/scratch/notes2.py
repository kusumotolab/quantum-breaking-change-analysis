import subprocess,re,sys,os
lib='.'
old=set(os.path.basename(x) for x in subprocess.check_output(['git','ls-tree','-r','--name-only','0.23.2','releasenotes/notes']).decode().splitlines())
files=subprocess.check_output(['git','diff','--name-only','--diff-filter=A','0.23.2','1.3.2','--','releasenotes/notes']).decode().split()
pat=re.compile(sys.argv[1])
for f in files:
    if os.path.basename(f) in old: continue
    t=subprocess.check_output(['git','show','1.3.2:'+f]).decode()
    for m in re.finditer(r'^(%s):\n(.*?)(?=^\w+:|\Z)'%sys.argv[1],t,re.S|re.M):
        print('##',f.replace('releasenotes/notes/',''),m.group(1));print(m.group(2).rstrip())

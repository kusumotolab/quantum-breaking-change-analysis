import subprocess,re
files=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','0.18.3','0.21.0','--','releasenotes/notes']).decode().split()
for f in sorted(files):
    t=subprocess.check_output(['git','show','0.21.0:'+f]).decode()
    m=re.search(r'^upgrade:\n(.*?)(?=^\S|\Z)',t,re.S|re.M)
    if m: print('##',f.replace('releasenotes/notes/',''));print(m.group(1).rstrip());print()

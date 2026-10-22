import subprocess,re
L='library'
out=subprocess.check_output(['git','-C',L,'diff','--name-status','0.18.3','0.21.0','--','releasenotes/notes']).decode().split('\n')
for l in out:
    if not l.startswith(('A','M')): continue
    s,f=l.split('\t')
    txt=open(L+'/'+f).read()
    for m in re.finditer(r'^(upgrade|deprecations):\n((?:(?:[ -].*)?\n)*)',txt,re.M):
        print(f"## [{m.group(1)}] {f.split('notes/')[1]}\n{m.group(2)}")

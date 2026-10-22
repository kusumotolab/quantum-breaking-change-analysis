import subprocess,sys,re
repo=sys.argv[1]
files=subprocess.check_output(['git','-C',repo,'diff','--name-only','--diff-filter=AMR','1.2.4','2.1.2','--','releasenotes/notes'],text=True).split()
files=[f for f in files if f.split('/')[2] in('1.3','1.4','2.0','2.1')]
for f in sorted(files):
    txt=subprocess.check_output(['git','-C',repo,'show','2.1.2:'+f],text=True)
    out=[];keep=False
    for line in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: keep=m.group(1).startswith(('upgrade','deprecations'))
        if keep: out.append(line)
    if out: print('###',f);print('\n'.join(out));print()

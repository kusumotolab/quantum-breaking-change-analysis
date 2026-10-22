import subprocess,re
files=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','0.18.3','0.21.0','--','releasenotes/notes'],cwd='library').decode().split()
for f in files:
    t=subprocess.check_output(['git','show','0.21.0:'+f],cwd='library').decode()
    out=[];cur=None
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); 
        if cur in('upgrade','deprecations'): out.append(l)
    if out: print('###',f.split('/')[-1]);print('\n'.join(out));print()

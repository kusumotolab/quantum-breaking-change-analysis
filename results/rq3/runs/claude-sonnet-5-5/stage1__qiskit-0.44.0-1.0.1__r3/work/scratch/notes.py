import subprocess,sys
repo,old,new=sys.argv[1:4]
files=subprocess.check_output(['git','-C',repo,'diff','--name-only','--no-renames','--diff-filter=A',old,new,'--','releasenotes/notes'],text=True).split()
for f in sorted(files):
    if not f.endswith('.yaml'): continue
    txt=subprocess.check_output(['git','-C',repo,'show',f'{new}:{f}'],text=True).splitlines()
    out=[];keep=False
    for l in txt:
        if l and not l[0].isspace() and not l.startswith('#'):
            keep=l.startswith(('upgrade','deprecations'))
            if keep: out.append(l)
        elif keep: out.append(l)
    if out: print('=====',f); print('\n'.join(out))

import sys,subprocess,re
tag,d=sys.argv[1:3]; secs=set(sys.argv[3].split(','))
for f in subprocess.check_output(['git','ls-tree','-r','--name-only',tag,d],text=True).split():
    if not f.endswith('.yaml'): continue
    cur=None; out=[]
    for l in subprocess.check_output(['git','show',f'{tag}:{f}'],text=True).splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); continue
        if cur in secs and l.strip(): out.append(f'[{cur}] '+l.strip())
    if out: print('## '+f.split('/')[-1]); print('\n'.join(out)); print()

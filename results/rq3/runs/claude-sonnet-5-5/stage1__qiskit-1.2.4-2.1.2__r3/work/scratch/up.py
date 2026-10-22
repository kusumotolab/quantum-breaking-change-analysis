import sys,subprocess,re
for f in open(sys.argv[1]).read().split():
    try: t=subprocess.check_output(['git','show','2.1.2:'+f],stderr=subprocess.DEVNULL).decode()
    except Exception: continue
    sec=None;out=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):',l)
        if m: sec=m.group(1); continue
        if sec and sec.startswith(('upgrade','deprecations')): out.append(l)
    if out: print('##',f); print('\n'.join(out)); print()

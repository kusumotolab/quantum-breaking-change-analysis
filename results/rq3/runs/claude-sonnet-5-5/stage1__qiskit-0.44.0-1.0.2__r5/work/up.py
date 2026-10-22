import sys,re,subprocess
lib=sys.argv[1]; secs=sys.argv[2].split(',')
for f in open(sys.argv[3]).read().split():
    t=subprocess.check_output(['git','-C',lib,'show','1.0.2:'+f],text=True)
    out=[];on=False
    for l in t.splitlines():
        m=re.match(r'^(\w+):',l)
        if m: on=any(m.group(1).startswith(s) for s in secs); 
        if on: out.append(l)
    if out: print('### '+f);print('\n'.join(out))

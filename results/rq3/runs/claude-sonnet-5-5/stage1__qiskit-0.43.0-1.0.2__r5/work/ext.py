import sys,subprocess,re
lib=sys.argv[1]
for f in open(sys.argv[2]).read().split():
    t=subprocess.run(['git','-C',lib,'show',sys.argv[3]+':'+f],capture_output=True,text=True).stdout
    cur=''; out=[]
    for l in t.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: cur=m.group(1); 
        if cur.startswith(('upgrade','deprecations')) and not m: out.append(l)
        elif m and cur.startswith(('upgrade','deprecations')): out.append('## '+cur)
    if out:
        print('###',f.split('notes/',1)[-1]); print('\n'.join(x for x in out if x.strip()))

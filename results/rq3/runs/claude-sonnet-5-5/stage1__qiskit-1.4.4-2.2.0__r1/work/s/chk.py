import sys,os,re
def chk(root,fqn):
    parts=fqn.split('.')
    # find longest module prefix
    for i in range(len(parts),0,-1):
        p=os.path.join(root,*parts[:i])
        f=None
        if os.path.isfile(p+'.py'): f=p+'.py'
        elif os.path.isfile(os.path.join(p,'__init__.py')): f=os.path.join(p,'__init__.py')
        if f:
            if i==len(parts): return 'module'
            rest=parts[i]
            t=open(f,encoding='utf8').read()
            if re.search(r'\b'+re.escape(rest)+r'\b',t):
                if i+1==len(parts): return 'sym@'+os.path.relpath(f,root)
                # member
                m=parts[-1]
                return 'sym+mem' if re.search(r'\b'+re.escape(m)+r'\b',t) else 'sym-nomem'
            # submodule dir w/o init? 
            return 'absent(in %s)'%os.path.relpath(f,root)
    return 'nomodule'
for l in sys.stdin:
    n=l.strip()
    if n: print(n.ljust(60), chk('/tmp/q144',n).ljust(40), chk('/tmp/q220',n))

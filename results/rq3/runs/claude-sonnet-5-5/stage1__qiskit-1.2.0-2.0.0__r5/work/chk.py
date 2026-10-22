import sys,os,re
def find(root,mod):
    p=os.path.join(root,*mod.split('.'))
    if os.path.isfile(p+'.py'): return p+'.py'
    if os.path.isdir(p): 
        i=os.path.join(p,'__init__.py'); return i if os.path.exists(i) else p
    return None
def has(root,spec):
    # spec: module[:name[.member]]
    mod,_,nm=spec.partition(':')
    f=find(root,mod)
    if f is None: return 'NOMOD'
    if not nm: return 'mod'
    if os.path.isdir(f): return 'pkg-noinit'
    t=open(f).read()
    n=nm.split('.')[0]
    ok=re.search(r'(^|\s)(class|def)\s+%s\b|^%s\s*[:=]|\b%s\b'%(n,n,n),t) is not None
    # name defined or imported (not only docstring): check non-doc lines
    code=[l for l in t.splitlines() if re.search(r'(class|def)\s+%s\b|^\s*%s\s*[:=]|import.*\b%s\b|^\s+%s,?\s*$|as %s\b'%(n,n,n,n,n),l)]
    r='DEF' if code else ('mention' if ok else 'absent')
    if len(nm.split('.'))>1 and code:
        m=nm.split('.')[1]
        r+= ' member:'+('Y' if re.search(r'(def|class)\s+%s\b|self\.%s\s*[:=]|^\s+%s\s*[:=]'%(m,m,m),t) else 'N')
    return r
base=os.path.dirname(os.path.abspath(__file__))+'/src/'
for s in sys.argv[1:]:
    print(f'{s:70s} old={has(base+"old",s):18s} new={has(base+"new",s)}')

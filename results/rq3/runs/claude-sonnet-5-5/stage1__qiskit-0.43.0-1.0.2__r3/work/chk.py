import os,re,sys
def res(root,fqn,member=None):
    parts=fqn.split('.')
    path=root; i=0; f=None
    while i<len(parts):
        d=os.path.join(path,parts[i])
        if os.path.isdir(d): path=d; i+=1; f=os.path.join(d,'__init__.py'); continue
        if os.path.isfile(d+'.py'): f=d+'.py'; i+=1; break
        break
    rest=parts[i:]
    if i==0: return 'noroot'
    if not rest and member is None: return 'module'
    if not os.path.isfile(f): return 'nofile'
    txt=open(f).read()
    names=rest+([member] if member else [])
    if rest:
        n=rest[0]
        if not re.search(r'(^|\s|\.)(class|def)\s+%s\b|^%s\s*[:=]|\bimport\b.*\b%s\b|\bas\s+%s\b|^\s+%s,?$|"%s"'%((n,)*6),txt,re.M): return 'absent:'+n
    if member:
        # search whole package dir if module is package
        scope=txt
        if not re.search(r'\b%s\b'%re.escape(member),scope): 
            # search sibling files
            dd=os.path.dirname(f); 
            for fn in os.listdir(dd):
                if fn.endswith('.py') and re.search(r'\b%s\b'%re.escape(member),open(os.path.join(dd,fn)).read()): return 'found(sibling)'
            return 'absent-member'
    return 'found'
for line in sys.stdin:
    line=line.strip()
    if not line: continue
    fqn,_,m=line.partition('#')
    m=m or None
    print(f"{line:80s} old={res('old_src',fqn,m):16s} new={res('new_src',fqn,m)}")

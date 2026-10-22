import json,subprocess,os,re,sys,functools
LIB='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.41.0-1.1.0__r2/library'
def git(*a):
    r=subprocess.run(['git','-C',LIB]+list(a),capture_output=True,text=True);return r.stdout if r.returncode==0 else None
@functools.lru_cache(None)
def files(tag):return set(git('ls-tree','-r','--name-only',tag,'qiskit').split())
@functools.lru_cache(None)
def src(tag,p):return git('show',f'{tag}:{p}') or ''
def modfile(tag,mod):
    p=mod.replace('.','/');F=files(tag)
    if p+'.py' in F:return p+'.py'
    if p+'/__init__.py' in F:return p+'/__init__.py'
    return None
def ispkgdir(tag,mod):
    p=mod.replace('.','/')+'/'
    return any(f.startswith(p) for f in files(tag))
def has_name(tag,mod,name):
    f=modfile(tag,mod)
    if not f:return False
    s=src(tag,f)
    pat=rf'(^|\n)\s*(def|class)\s+{re.escape(name)}\b|(^|\n){re.escape(name)}\s*(:[^=\n]*)?=|\b(import|as)\s+{re.escape(name)}\b|[ ,(]{re.escape(name)}\s*,|[(,\s]{re.escape(name)}\s*\)|"{re.escape(name)}"'
    if re.search(pat,s):return True
    # lazy __getattr__ / star import
    return False
def exists(tag,fqn):
    if modfile(tag,fqn) or ispkgdir(tag,fqn):return True
    parts=fqn.split('.')
    for i in range(len(parts)-1,0,-1):
        m='.'.join(parts[:i])
        if modfile(tag,m):
            rest=parts[i:]
            if len(rest)==1:return has_name(tag,m,rest[0])
            return False
    return False
def member_exists(tag,fqn,mem):
    # find class in module chain
    parts=fqn.split('.')
    for i in range(len(parts)-1,0,-1):
        m='.'.join(parts[:i])
        f=modfile(tag,m)
        if f:
            cls=parts[-1]
            # follow re-export: search all files for class def if not defined here
            s=src(tag,f)
            if not re.search(rf'class\s+{cls}\b',s):
                out=git('grep','-l','-E',rf'^class {cls}\b',tag,'--','qiskit') or ''
                fs=[l.split(':',1)[1] for l in out.split()]
                if not fs:return None
                s=''.join(src(tag,x) for x in fs)
            return bool(re.search(rf'(def\s+{re.escape(mem)}\b|\b{re.escape(mem)}\s*[:=]|self\.{re.escape(mem)}\b|"{re.escape(mem)}")',s))
    return None
bcs=json.load(open(sys.argv[1]))['breaking_changes']
for b in bcs:
    co=b['Changed_object']
    for t in co.get('targets',[]):
        fq=t['fqn'];m=t.get('member')
        if m and m!='__init__':
            o=member_exists('0.23.1',fq,m);n=member_exists('1.1.0',fq,m)
        else:
            o=exists('0.23.1',fq);n=exists('1.1.0',fq)
        flag=''
        if o is not True: flag+=' OLD-MISSING'
        if n is True and co['type'] in ('reference','import') : flag+=' STILL-IN-NEW'
        if flag: print(b['Id'],fq,m,f'old={o} new={n}',flag)

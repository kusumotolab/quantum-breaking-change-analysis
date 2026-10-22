import subprocess,sys,re
L='../library'
def show(tag,path):
    r=subprocess.run(['git','-C',L,'show',f'{tag}:{path}'],capture_output=True,text=True)
    return r.stdout if r.returncode==0 else None
def exists(tag,path):
    return subprocess.run(['git','-C',L,'cat-file','-e',f'{tag}:{path}'],capture_output=True).returncode==0
def modfile(tag,mod):
    p=mod.replace('.','/')
    for c in (p+'.py',p+'/__init__.py'):
        if exists(tag,c): return c
def defined(tag,mod,name):
    f=modfile(tag,mod)
    if not f: return 'nomod'
    s=show(tag,f)
    if re.search(r'^\s*(def|class)\s+%s\b|^%s\s*[:=]|\bimport\b.*\b%s\b|^\s+%s,?$|\bas %s\b'%((name,)*5),s,re.M): return 'yes'
    return 'no'
if __name__=='__main__':
    for line in sys.stdin:
        line=line.split('#')[0].strip()
        if not line: continue
        mod,name=line.split()
        name=name.strip()
        print(f'{line:70s} old={defined("0.23.1",mod,name):6s} new={defined("1.1.0",mod,name)}')

import subprocess,sys,re
L='library'
def g(*a):
    return subprocess.run(['git','-C',L,*a],capture_output=True,text=True).stdout
def modfile(tag,mod):
    p=mod.replace('.','/')
    for c in (p+'.py',p+'/__init__.py'):
        if g('cat-file','-e',f'{tag}:{c}')=='' and subprocess.run(['git','-C',L,'cat-file','-e',f'{tag}:{c}'],capture_output=True).returncode==0: return c
def present(tag,fqn):
    if modfile(tag,fqn): return 'module'
    mod,_,name=fqn.rpartition('.')
    # search name in the parent package's files
    p=mod.replace('.','/')
    pat=rf'(^|\s|,|\(|\.)(def|class)\s+{name}\b|^\s*{name}\s*(:[^=]+)?=|import.*\b{name}\b|^\s+{name},?$|"{name}"'
    out=g('grep','-nE',pat,tag,'--',p+'.py',p+'/') if True else ''
    hits=[l for l in out.splitlines() if '/test' not in l]
    return f'{len(hits)} hits' if hits else None
for f in sys.stdin.read().split():
    print(f"{f:75} old={present('1.4.3',f)!s:12} new={present('2.5.0',f)}")

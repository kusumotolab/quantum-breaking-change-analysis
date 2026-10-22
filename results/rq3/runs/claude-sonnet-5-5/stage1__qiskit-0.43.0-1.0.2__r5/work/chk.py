import subprocess,sys
L='../library'
def sh(*a):
    return subprocess.run(['git','-C',L]+list(a),capture_output=True,text=True).stdout
def modexists(tag,mod):
    p=mod.replace('.','/')
    return bool(sh('ls-tree','--name-only',tag,p+'.py') or sh('ls-tree','--name-only',tag,p+'/__init__.py') or sh('ls-tree','--name-only',tag,p+'/'))
def symgrep(tag,mod,name):
    p=mod.replace('.','/')
    out=''
    for f in (p+'.py',p+'/__init__.py'):
        out+=sh('grep','-nE',r'(class|def) %s\b|^\s*%s\s*=|import.*\b%s\b|^\s+%s,?$'%(name,name,name,name),tag,'--',f)
    return out.strip().replace('\n',' | ')[:150]
for line in sys.stdin:
    line=line.strip()
    if not line: continue
    if ':' in line:
        mod,name=line.split(':')
        print(line, '| old:',symgrep('0.24.0',mod,name) or '-', '|| new:',symgrep('1.0.2',mod,name) or '-')
    else:
        print(line,'old',modexists('0.24.0',line),'new',modexists('1.0.2',line))

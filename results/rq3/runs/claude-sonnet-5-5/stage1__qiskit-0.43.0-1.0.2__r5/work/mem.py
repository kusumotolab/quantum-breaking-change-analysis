import subprocess,sys,re
L='../library'
def show(tag,f):
    return subprocess.run(['git','-C',L,'show',f'{tag}:{f}'],capture_output=True,text=True).stdout
for line in sys.stdin:
    f,names=line.split(None,1)
    o=show('0.24.0',f); n=show('1.0.2',f)
    for nm in names.split():
        pat=re.compile(r'^\s*(def|class)\s+%s\b|^\s*%s\s*[:=]'%(nm,nm),re.M)
        print(f.split('/')[-1],nm,'old',bool(pat.search(o)),'new',bool(pat.search(n)))

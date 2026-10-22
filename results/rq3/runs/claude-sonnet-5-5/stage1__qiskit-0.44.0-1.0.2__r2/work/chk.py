import subprocess,re,sys
L='../library'
def show(tag,f):
    r=subprocess.run(['git','-C',L,'show',f'{tag}:{f}'],capture_output=True,text=True)
    return r.stdout if r.returncode==0 else None
def chk(f,names,pat=r'^\s*(?:def|class)\s+{n}\b|^\s*{n}\s*[=:]|^\s*@property|^\s*def {n}'):
    o,n=show('0.25.0',f),show('1.0.2',f)
    for nm in names:
        rx=re.compile(r'^\s*(?:async\s+)?(?:def|class)\s+'+nm+r'\b|^\s*'+nm+r'\s*=|^\s*'+nm+r'\s*:',re.M)
        a=bool(o and rx.search(o)); b=bool(n and rx.search(n))
        print(f'{"Y" if a else ("-" if o is None else "n")} {"Y" if b else ("-" if n is None else "n")}  {f}::{nm}')
for line in open(sys.argv[1]):
    line=line.strip()
    if not line or line.startswith('#'): continue
    f,*ns=line.split()
    chk(f,ns)

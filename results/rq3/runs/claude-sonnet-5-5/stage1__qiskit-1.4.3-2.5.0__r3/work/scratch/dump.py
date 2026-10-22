import subprocess,sys,re
L='library'
def g(*a): return subprocess.run(['git','-C',L,*a],capture_output=True,text=True).stdout
files=[l.split('\t')[1] for l in g('diff','--name-status','1.4.3','2.5.0','--','releasenotes/notes').splitlines() if l.startswith('A')]
sec=sys.argv[1]
for f in sorted(files):
    out=[];on=False
    for line in g('show','2.5.0:'+f).splitlines():
        m=re.match(r'^(\w+):',line)
        if m: on=m.group(1).startswith(sec); continue
        if on and line.strip(): out.append(line.strip())
    if out: print(f"## {f}\n"+"\n".join(out)+"\n")

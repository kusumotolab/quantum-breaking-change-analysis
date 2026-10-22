import subprocess,sys,re
L=sys.argv[1]
files=subprocess.check_output(["git","-C",L,"diff","--name-only","--no-renames","--diff-filter=AM","0.25.0","1.0.2","--","releasenotes/notes"],text=True).split()
for f in files:
    t=subprocess.check_output(["git","-C",L,"show","1.0.2:"+f],text=True)
    out=[];cur=None
    for line in t.splitlines():
        m=re.match(r"^(\w+):\s*$",line)
        if m: cur=m.group(1); 
        if cur and cur.startswith(("upgrade","deprecations","critical")): out.append(line)
    if out: print("###",f); print("\n".join(out))

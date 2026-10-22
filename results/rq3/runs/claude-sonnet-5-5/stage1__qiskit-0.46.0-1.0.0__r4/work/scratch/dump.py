import subprocess,re
L=lambda *a: subprocess.run(["git",*a],capture_output=True,text=True).stdout
for l in L("diff","--name-status","0.46.0","1.0.0","--","releasenotes/notes").splitlines():
    st,f=l.split("\t")
    if st=="D" or "/1.0/" not in f: continue
    out=[];on=False
    for ln in L("show","1.0.0:"+f).splitlines():
        m=re.match(r"^(\w+):",ln)
        if m: on=m.group(1).startswith(("upgrade","deprecations","critical"))
        if on: out.append(ln)
    if out: print("## "+f+"\n"+"\n".join(out)+"\n")

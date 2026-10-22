import subprocess,re
L=lambda *a:subprocess.run(["git",*a],capture_output=True,text=True).stdout
files=L("diff","--no-renames","--name-only","--diff-filter=A","0.23.1","1.1.0","--","releasenotes/notes").split()
out=[]
for f in files:
    if not re.search(r"notes/(0\.24|0\.25|0\.45|1\.0|1\.1)/",f): continue
    t=L("show","1.1.0:"+f)
    parts=re.split(r"^(\w+):\s*$",t,flags=re.M)
    for i in range(1,len(parts),2):
        if parts[i].startswith(("upgrade","deprecat")):
            out.append(f"### {f} [{parts[i]}]\n{parts[i+1].strip()}\n")
open("../work/notes_dump2.txt","w").write("\n".join(out))
print(len(files),len(out))

import subprocess,re
files=subprocess.run(['git','diff','--name-only','--diff-filter=AMR','0.25.0','1.0.1','--','releasenotes/notes'],capture_output=True,text=True).stdout.split()
for f in files:
    sec=None;out=[]
    for l in open(f):
        m=re.match(r'^(\w+):\s*$',l)
        if m: sec=m.group(1); continue
        if sec in('upgrade','deprecations'): out.append(l.rstrip())
    if out: print(f"## {f}\n"+"\n".join(out)+"\n")

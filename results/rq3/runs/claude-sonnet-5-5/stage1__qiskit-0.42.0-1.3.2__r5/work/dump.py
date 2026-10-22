import subprocess,sys,re
old,new,outp=sys.argv[1:4]
files=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM',old,new,'--','releasenotes/notes']).decode().split()
out=[]
for f in files:
    if subprocess.run(['git','cat-file','-e',f'{old}:{f}'],capture_output=True).returncode==0: continue
    txt=subprocess.check_output(['git','show',f'{new}:{f}']).decode()
    cur=None;buf=[]
    keep=[]
    for line in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1); 
        if cur in('upgrade','deprecations','critical'): keep.append(line)
    if keep: out.append(f"### {f}\n"+"\n".join(keep)+"\n")
open(outp,'w').write("\n".join(out)); print(len(out))

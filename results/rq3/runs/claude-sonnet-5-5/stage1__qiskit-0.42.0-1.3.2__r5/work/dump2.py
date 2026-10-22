import subprocess,re,os
old,new='0.23.2','1.3.2'
def names(tag):
    return {os.path.basename(p):p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',tag,'--','releasenotes/notes']).decode().split()}
o=names(old); n=names(new)
already=0
out=[];got=set()
for b,p in sorted(n.items(), key=lambda x:x[1]):
    if b in o or '/0.22/' in p or '/0.23/' in p or '/0.2[0-1]/' in p: continue
    txt=subprocess.check_output(['git','show',f'{new}:{p}']).decode()
    cur=None;keep=[]
    for line in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: cur=m.group(1)
        if cur and cur.split('_')[0] in('upgrade','deprecations','critical'): keep.append(line)
    if keep: out.append(f"### {p}\n"+"\n".join(keep)+"\n")
open('../work/notes_dump2.txt','w').write("\n".join(out)); print(len(out))

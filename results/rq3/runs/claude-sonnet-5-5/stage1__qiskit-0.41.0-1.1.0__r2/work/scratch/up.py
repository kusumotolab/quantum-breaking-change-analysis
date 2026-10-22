import subprocess,re,os
lib='library'
old=set(os.path.basename(x) for x in subprocess.check_output(['git','-C',lib,'ls-tree','-r','--name-only','0.23.1','releasenotes/notes']).decode().split())
files=subprocess.check_output(['git','-C',lib,'ls-tree','-r','--name-only','1.1.0','releasenotes/notes']).decode().split()
n=0
for f in sorted(files):
    if not f.endswith('.yaml') or os.path.basename(f) in old:continue
    out=[];cur=None
    for l in open(f'{lib}/{f}'):
        m=re.match(r'^(\w+):',l)
        if m: cur=m.group(1);continue
        if cur and (cur.startswith('upgrade') or cur.startswith('deprecations')):out.append(l.rstrip())
    t='\n'.join(out).strip()
    if t:print(f'## {f}\n{t}\n');n+=1

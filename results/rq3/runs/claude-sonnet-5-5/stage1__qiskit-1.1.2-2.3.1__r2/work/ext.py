import subprocess,sys,re,json
names=subprocess.check_output(['git','diff','--name-status','1.1.2','2.3.1','--','releasenotes/notes'],text=True).splitlines()
out=[]
for l in names:
    p=l.split('\t'); f=p[-1]
    if p[0].startswith('D') or not f.endswith('.yaml'): continue
    txt=subprocess.check_output(['git','show',f'2.3.1:{f}'],text=True)
    sec=None;buf=[]
    for line in txt.splitlines()+['end:']:
        m=re.match(r'^(\w+):\s*$',line)
        if m:
            if (sec or '').startswith(('upgrade','deprecations')) and buf: out.append((f,sec,'\n'.join(buf)))
            sec=m.group(1);buf=[];continue
        buf.append(line)
json.dump(out,open(sys.argv[1],'w'))
print(len(out))

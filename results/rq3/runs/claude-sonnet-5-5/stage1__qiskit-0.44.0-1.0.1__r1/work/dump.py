import subprocess,re
files=[l.strip() for l in open('/tmp/added.txt')]
out=[]
for f in files:
    t=subprocess.run(['git','show','1.0.1:'+f],capture_output=True,text=True).stdout
    cur=None;buf=[]
    secs=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m or re.match(r'^(\w+):',line):
            if cur: secs.append((cur,buf))
            cur=re.match(r'^(\w+)',line).group(1);buf=[]
        else: buf.append(line)
    if cur: secs.append((cur,buf))
    for k,b in secs:
        if k.startswith(('upgrade','deprecat')):
            out.append(f"### {f.split('/')[-1]} [{k}]\n"+re.sub(r'\n\s*\n','\n','\n'.join(x[2:] if x.startswith('  ') else x for x in b))+"\n")
open('../work/notes_dump.txt','w').write('\n'.join(out))

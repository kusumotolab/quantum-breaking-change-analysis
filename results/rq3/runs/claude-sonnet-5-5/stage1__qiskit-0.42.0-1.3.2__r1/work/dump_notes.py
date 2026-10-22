import subprocess,re
for f in open('/tmp/notes.txt').read().split():
    t=subprocess.run(['git','show','1.3.2:'+f],capture_output=True,text=True).stdout
    sec=None;out=[]
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: sec=m.group(1); continue
        if sec=='upgrade': out.append(line)
    if out:
        print('##',f.split('notes/')[1]); print(re.sub(r'\n\s*\n','\n','\n'.join(out))[:1300]); print()

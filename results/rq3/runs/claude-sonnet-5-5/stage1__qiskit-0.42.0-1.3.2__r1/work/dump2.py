import subprocess,re
for f in open('/tmp/notes.txt').read().split():
    if re.search(r'notes/0\.2[23]/',f): continue
    t=subprocess.run(['git','show','1.3.2:'+f],capture_output=True,text=True).stdout
    sec=None;out={}
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: sec=m.group(1); continue
        if sec and sec.startswith('upgrade_'): out.setdefault(sec,[]).append(line)
    for s,l in out.items():
        print('##',f.split('notes/')[1],s); print(re.sub(r'\n\s*\n','\n','\n'.join(l))[:900]); print()

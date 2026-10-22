import sys,subprocess,re
lib='library'
for f in open('work/notes_bc.txt').read().split():
    t=subprocess.run(['git','-C',lib,'show','2.1.1:'+f],capture_output=True,text=True).stdout
    # crude section parse
    out=[];sec=None
    for line in t.splitlines():
        m=re.match(r'^(\w+):\s*$',line)
        if m: sec=m.group(1); continue
        if sec and sec.startswith(('upgrade','deprecations','critical')): out.append(line)
    txt=' '.join(' '.join(out).split())
    print('===',f.split('notes/')[1]); print(txt[:int(sys.argv[1])])

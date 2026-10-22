import subprocess,sys,re
lib=sys.argv[1]
files=subprocess.check_output(['git','-C',lib,'diff','--name-only','--diff-filter=AMR','1.3.1','2.5.2','--','releasenotes/notes'],text=True).split()
for f in files:
    txt=subprocess.check_output(['git','-C',lib,'show','2.5.2:'+f],text=True)
    cur=None;buf=[]
    def flush():
        if cur and re.match(r'(upgrade|deprecations)',cur) and buf:
            print('###',f,cur); print(''.join(buf).rstrip()); print()
    for l in txt.splitlines(True):
        m=re.match(r'^(\w+):\s*$',l)
        if m:
            flush(); cur=m.group(1); buf=[]
        else: buf.append(l)
    flush()

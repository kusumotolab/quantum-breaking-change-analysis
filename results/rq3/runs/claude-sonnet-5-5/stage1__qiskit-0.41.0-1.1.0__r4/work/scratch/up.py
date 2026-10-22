import sys,subprocess,re
lib=sys.argv[1]; out=open(sys.argv[2],'w')
for f in open(sys.argv[3]).read().split():
    txt=subprocess.run(['git','-C',lib,'show','1.1.0:'+f],capture_output=True,text=True).stdout
    cur=None;buf=[]
    def flush():
        if cur and cur.startswith('upgrade_') and buf: out.write(f"### {f} [{cur}]\n"+"\n".join(buf)+"\n\n")
    for l in txt.splitlines():
        m=re.match(r'^(\w+):\s*$',l)
        if m: flush(); cur=m.group(1); buf=[]
        elif cur: buf.append(l)
    flush()

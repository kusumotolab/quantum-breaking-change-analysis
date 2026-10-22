import subprocess,sys,re,os
L='library'
def ls(tag): return subprocess.run(['git','-C',L,'ls-tree','-r','--name-only',tag,'--','releasenotes/notes'],capture_output=True,text=True).stdout.split()
old={os.path.basename(f) for f in ls('0.23.2')}
new=[f for f in ls('1.3.2') if f.endswith('.yaml') and os.path.basename(f) not in old]
pat=sys.argv[1]
for f in new:
    t=subprocess.run(['git','-C',L,'show','1.3.2:'+f],capture_output=True,text=True).stdout
    for m in re.finditer(r'^(%s):\n((?:[ \t-].*\n|\n)*)'%pat,t,re.M):
        print('##',f.replace('releasenotes/notes/',''),m.group(1))
        print(re.sub(r'\n\s*\n','\n',m.group(2)))

import subprocess,os,json
def g(*a): return subprocess.run(['git']+list(a),capture_output=True,text=True).stdout
files=g('ls-tree','-r','--name-only','1.3.2','releasenotes/notes').split('\n')
files=[f for f in files if f.endswith('.yaml')]
res={}
for f in files:
    b=os.path.basename(f)
    cs=g('log','--diff-filter=A','--format=%H','1.3.2','--','releasenotes/notes/'+b,'releasenotes/notes/*/'+b).split()
    if not cs: res[f]='?';continue
    c=cs[-1]
    anc=subprocess.run(['git','merge-base','--is-ancestor',c,'0.23.2']).returncode==0
    res[f]=not anc
json.dump(res,open('../work/scratch/inrange.json','w'))
print(sum(1 for v in res.values() if v is True),sum(1 for v in res.values() if v=='?'),len(res))

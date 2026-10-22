import json,re,subprocess,sys
r=json.load(open('../work/scratch/inrange.json'))
print(sum(1 for v in r.values() if v is True),sum(1 for v in r.values() if v=='?'),len(r),file=sys.stderr)
pat=sys.argv[1]
for f,v in sorted(r.items()):
    if v is not True: continue
    t=subprocess.check_output(['git','show','1.3.2:'+f]).decode()
    for m in re.finditer(r'^(%s):\n(.*?)(?=^\w+:|\Z)'%pat,t,re.S|re.M):
        print('##',f.replace('releasenotes/notes/',''),m.group(1));print(m.group(2).rstrip())

import json
d=json.load(open('api.json')); o,n=d['old'],d['new']
rem=[];sig=[]
for m,names in o.items():
    if m not in n: continue
    if 'pulse' in m: continue
    for k,v in names.items():
        if k not in n[m]: rem.append((m,k))
        elif n[m][k]!=v and v.startswith('def') and n[m][k].startswith('def'): sig.append((m,k,v,n[m][k]))
print('REMOVED',len(rem))
import itertools
for m,g in itertools.groupby(rem,key=lambda x:x[0]): print(m,':',' '.join(k for _,k in g))
print('SIG',len(sig))
for m,k,a,b in sig: print(m,k,'\n  ',a,'\n  ',b)

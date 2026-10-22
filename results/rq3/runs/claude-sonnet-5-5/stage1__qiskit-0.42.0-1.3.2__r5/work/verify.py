import json,ast,os,re
exec(open('symdiff.py').read())
def resolve(root,fqn):
    parts=fqn.split('.')
    mod=parts[0]; i=1
    # descend while module exists
    while i<len(parts) and modfile(root,mod+'.'+parts[i]) and os.path.exists(modfile(root,mod+'.'+parts[i])):
        mod+='.'+parts[i]; i+=1
    rest=parts[i:]
    if not rest: return True
    nm=names(root,mod)
    if nm is None or rest[0] not in nm: 
        # private/dunder names skipped by names(); accept leading underscore
        if rest[0].startswith('_') and nm is not None: pass
        else: return False
    return True
def member_exists(root,fqn,member):
    cls=fqn.split('.')[-1]
    # search class definitions anywhere with that name and the member
    import subprocess
    out=subprocess.run(['grep','-rlE',r'^class '+cls+r'\b',root,'--include=*.py'],capture_output=True,text=True).stdout.split()
    for f in out:
        t=ast.parse(open(f).read())
        for n in ast.walk(t):
            if isinstance(n,ast.ClassDef) and n.name==cls:
                src=ast.get_source_segment(open(f).read(),n) or ''
                if re.search(r'(def |^\s+)'+re.escape(member)+r'\b|self\.'+re.escape(member)+r'\b|"'+re.escape(member)+'"',src,re.M): return True
    return False
bcs=json.load(open('bc_final_list.json'))['breaking_changes']
for b in bcs:
    tg=b['Changed_object'].get('targets') or []
    rep=[]
    for t in tg:
        if t['member']: 
            o=resolve('src_old',t['fqn']); n_=resolve('src_new',t['fqn'])
            mo=member_exists('src_old',t['fqn'],t['member']); mn=member_exists('src_new',t['fqn'],t['member'])
            rep.append((t['fqn']+'#'+t['member'],o,n_,mo,mn))
        else:
            rep.append((t['fqn'],resolve('src_old',t['fqn']),resolve('src_new',t['fqn'])))
    bad=[r for r in rep if (not r[1]) or (len(r)==5 and not r[3])]
    still=[r for r in rep if len(r)==3 and r[2] and b['bc_type'] in('alias_removal','class_removal','method_removal','field_removal')]
    print(b['Id'],b['bc_type'],b['Changed_object']['type'],len(tg),'NOT-IN-OLD:',[r[0] for r in bad][:12],'STILL-IN-NEW:',[r[0] for r in still][:12])

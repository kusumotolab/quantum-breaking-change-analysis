import json, subprocess, re, sys
L='../library'
def lst(tag):
    return set(subprocess.check_output(['git','-C',L,'ls-tree','-r','--name-only',tag,'qiskit'],text=True).split())
cache={}
def txt(tag,p):
    k=(tag,p)
    if k not in cache:
        try: cache[k]=subprocess.check_output(['git','-C',L,'show',f'{tag}:{p}'],text=True,stderr=subprocess.DEVNULL)
        except Exception: cache[k]=''
    return cache[k]
def resolve(tag,files,fqn):
    parts=fqn.split('.')
    # longest module prefix
    mod=None;i=0
    for i in range(len(parts),0,-1):
        p='/'.join(parts[:i])
        if p+'.py' in files: mod=(p+'.py',i);break
        if p+'/__init__.py' in files: mod=(p+'/__init__.py',i);break
        if any(f.startswith(p+'/') for f in files): mod=(None,i);break   # namespace dir
    if not mod: return False
    f,i=mod
    if i==len(parts): return True
    if f is None: return False
    name=parts[i]
    t=txt(tag,f)
    return bool(re.search(r'\b'+re.escape(name)+r'\b',t))
bcs=json.load(open(sys.argv[1]))['breaking_changes']
o=lst('0.23.2'); n=lst('1.3.2')
for bc in bcs:
    for t in bc['Changed_object'].get('targets',[]):
        r_o=resolve('0.23.2',o,t['fqn']); r_n=resolve('1.3.2',n,t['fqn'])
        mem=t.get('member')
        flag=''
        if not r_o: flag+=' NOT-AT-OLD'
        if r_n and bc['bc_type'] not in ('default_value_change','optional_param_addition','optional_param_removal','var_keyword_removal','attribute_type_change','base_class_removal') and mem is None and bc['Changed_object']['type'] in ('reference',): flag+=' STILL-AT-NEW'
        if flag: print(bc['Id'],t['fqn'],mem,flag)

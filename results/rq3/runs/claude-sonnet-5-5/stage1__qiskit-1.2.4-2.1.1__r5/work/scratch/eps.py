import re,sys,os
root="src_old"
names=sys.argv[1:]
for n in names:
    defs=[];exps=[]
    for dp,_,fs in os.walk(root+"/qiskit"):
        for f in fs:
            if not f.endswith(".py"): continue
            p=os.path.join(dp,f); t=open(p).read()
            mod=p[len(root)+1:-3].replace("/",".")
            if mod.endswith(".__init__"): mod=mod[:-9]
            if re.search(r"^(class|def) %s\b"%n,t,re.M): defs.append(mod)
            elif f=="__init__.py" and re.search(r"(import|^\s+)[^\n#]*\b%s\b"%n,t,re.M) and re.search(r"^from .* import.*\b%s\b|^\s+%s,?$"%(n,n),t,re.M): exps.append(mod)
    print(n,"DEF",defs,"EXP",exps)

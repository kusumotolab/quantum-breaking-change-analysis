import json, subprocess, re, sys, functools
LIB="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.2__r5/library"
bcs=json.load(open("/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.2__r5/work/bc_final_list.json"))["breaking_changes"]
@functools.lru_cache(None)
def files(tag):
    return set(subprocess.check_output(["git","-C",LIB,"ls-tree","-r","--name-only",tag,"qiskit"],text=True).split())
@functools.lru_cache(None)
def src(tag,path):
    try: return subprocess.check_output(["git","-C",LIB,"show",f"{tag}:{path}"],text=True,stderr=subprocess.DEVNULL)
    except Exception: return None
def modfile(tag,parts):
    p="/".join(parts)
    if p+".py" in files(tag): return p+".py", False
    if p+"/__init__.py" in files(tag): return p+"/__init__.py", True
    if any(f.startswith(p+"/") for f in files(tag)): return None, True  # namespace dir
    return None, None
def defined(tag,path,name):
    s=src(tag,path)
    if s is None: return False
    return bool(re.search(rf"(^|\n)\s*(class|def)\s+{re.escape(name)}\b|(^|\n){re.escape(name)}\s*[:=]|\bimport\b[^\n]*\b{re.escape(name)}\b|(^|\n)\s+{re.escape(name)},|\bas {re.escape(name)}\b|\"{re.escape(name)}\"", s))
def resolve(tag,fqn):
    parts=fqn.split(".")
    # longest module prefix
    for i in range(len(parts),0,-1):
        mf,isp=modfile(tag,parts[:i])
        if isp is None: continue
        if i==len(parts): return "module" if (mf or isp) else None
        if mf is None: return None
        rest=parts[i:]
        if len(rest)==1:
            if defined(tag,mf,rest[0]): return "name"
            # submodule of package? handled above by longer prefix
            # check for package __init__ lazy import
            return None
        return None
    return None
def member_ok(tag,fqn,member):
    parts=fqn.split(".")
    # find the file that defines class: search name in __init__ chain
    cls=parts[-1]
    # candidate files: module of fqn, plus any file in tag defining class
    cands=[]
    for f in files(tag):
        s=src(tag,f) if f.endswith(".py") else None
    return None
def anywhere_member(tag,cls,member):
    out=subprocess.run(["git","-C",LIB,"grep","-lE",rf"class {cls}\b","{}".format(tag),"--","qiskit"],capture_output=True,text=True).stdout.split()
    for l in out:
        path=l.split(":",1)[1]
        s=src(tag,path)
        m=re.search(rf"class {cls}\b.*?(?=\nclass |\Z)",s,re.S)
        body=m.group(0) if m else ""
        if re.search(rf"def {re.escape(member)}\b|self\.{re.escape(member)}\s*=|\n    {re.escape(member)}\s*[:=]",body): return True
    return False
rows=[]
for bc in bcs:
    co=bc["Changed_object"]
    for t in co.get("targets") or []:
        fq,mem=t["fqn"],t.get("member")
        o=resolve("0.25.0",fq); n=resolve("1.0.2",fq)
        mo=mn=None
        if mem and mem!="__init__":
            cls=fq.split(".")[-1]
            mo=anywhere_member("0.25.0",cls,mem); mn=anywhere_member("1.0.2",cls,mem)
        rows.append((bc["Id"],fq,mem,o,n,mo,mn))
for r in rows: print(*r,sep=" | ")

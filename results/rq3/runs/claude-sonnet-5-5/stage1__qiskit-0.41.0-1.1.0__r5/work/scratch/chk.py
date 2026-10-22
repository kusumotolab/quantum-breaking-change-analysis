import subprocess,re,sys
LIB="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.41.0-1.1.0__r5/library"
def show(tag,path):
    r=subprocess.run(["git","-C",LIB,"show",f"{tag}:{path}"],capture_output=True,text=True)
    return r.stdout if r.returncode==0 else None
def resolve(tag,fqn):
    parts=fqn.split(".")
    mod=None;i=0
    # longest module prefix
    for k in range(len(parts),0,-1):
        p="/".join(parts[:k])
        for cand in (p+".py",p+"/__init__.py"):
            t=show(tag,cand)
            if t is not None: return cand,k,t
    return None,0,None
def exists(tag,fqn,member=None):
    parts=fqn.split(".")
    f,k,t=resolve(tag,fqn)
    if f is None: return "NOMOD"
    rest=parts[k:]
    if not rest:
        res="module"
    else:
        n=rest[0]
        pat=rf"(^\s*(def|class)\s+{n}\b|^{n}\s*[:=]|\bimport\b.*\b{n}\b|\bas\s+{n}\b|^\s+{n},?\s*$|\"{n}\"|'{n}')"
        if not re.search(pat,t,re.M): return f"NOATTR({f})"
        res=f"attr({f})"
        if len(rest)>1: res+="+deep?"
    if member:
        if not re.search(rf"(def\s+{member}\b|^\s*{member}\s*[:=]|self\.{member}\s*=)",t,re.M):
            # maybe other file - report
            res+=f" NOMEMBER-in-file"
        else: res+=" member-ok"
    return res
if __name__=="__main__":
    for line in sys.stdin:
        line=line.strip()
        if not line: continue
        fq,_,m=line.partition("#")
        print(f"{line:70} old={exists('0.23.1',fq,m or None):45} new={exists('1.1.0',fq,m or None)}")

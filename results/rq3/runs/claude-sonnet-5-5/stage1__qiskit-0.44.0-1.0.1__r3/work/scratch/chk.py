import json,subprocess,sys
LIB="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.44.0-1.0.1__r3/library"
def git(*a): return subprocess.run(["git","-C",LIB,*a],capture_output=True,text=True).stdout
def exists(tag,path): return bool(git("ls-tree","--name-only",tag,path).strip())
def modfile(tag,parts):
    p="/".join(parts)
    return exists(tag,p+".py") or exists(tag,p)
def resolve(tag,fqn):
    parts=fqn.split(".")
    # longest module prefix
    for i in range(len(parts),0,-1):
        if modfile(tag,parts[:i]):
            return i
    return 0
bl=json.load(open(sys.argv[1]))["breaking_changes"]
for b in bl:
    for t in b["Changed_object"].get("targets",[]):
        f=t["fqn"]; parts=f.split(".")
        if t.get("member"): # class presence check at new (should exist for change-in-member ones; skip)
            continue
        new_i=resolve("1.0.1",f); old_i=resolve("0.25.0",f)
        status=None
        if new_i==len(parts): status="MODULE STILL EXISTS at new"
        elif new_i==len(parts)-1:
            # name inside module/pkg: check textual presence
            modp="/".join(parts[:new_i]); name=parts[-1]
            for pth in (modp+".py", modp+"/__init__.py"):
                out=git("show",f"1.0.1:{pth}")
                if out and (name in out):
                    import re
                    if re.search(rf"(def|class)\s+{re.escape(name)}\b|\b{re.escape(name)}\s*=|import.*\b{re.escape(name)}\b|^\s+{re.escape(name)},",out,re.M):
                        status="NAME PRESENT at new in "+pth
        if status: print(b["Id"],f,status)

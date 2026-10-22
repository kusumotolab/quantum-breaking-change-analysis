import ast, subprocess, sys
L="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.2.0-2.0.0__r1/library"
def show(tag, path, name):
    try: src=subprocess.check_output(["git","-C",L,"show",f"{tag}:{path}"],stderr=subprocess.DEVNULL,text=True)
    except Exception: return "NOFILE"
    t=ast.parse(src); out=[]
    for n in ast.walk(t):
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
            if n.name==name.split(".")[-1]:
                if isinstance(n,ast.ClassDef):
                    out.append("class "+n.name)
                    for m in n.body:
                        if isinstance(m,ast.FunctionDef) and m.name=="__init__": out.append("  "+ast.unparse(m.args))
                else: out.append(n.name+"("+ast.unparse(n.args)+")")
    return "\n".join(out) or "NOTFOUND"
for spec in sys.argv[1:]:
    path,name=spec.split(":")
    for tag in ("1.2.0","2.0.0"):
        print(f"[{tag}] {path}:{name}\n{show(tag,path,name)}")

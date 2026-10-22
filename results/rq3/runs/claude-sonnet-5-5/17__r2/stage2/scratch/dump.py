import re,pickle,codecs,io
s=open("/w/test/test_circuit_cutting.py").read()
m=re.search(r'"circuit": "(gASV[^"]+)"',s)
raw=codecs.decode(m.group(1).replace("\\n","\n").encode(),"base64")
class Stub:
    def __init__(self,*a,**k): pass
    def __setstate__(self,st): self.st=st
made={}
class U(pickle.Unpickler):
    def find_class(self,mod,name):
        if mod.startswith(("qiskit","uuid")):
            return made.setdefault((mod,name),type(name,(Stub,),{}))
        if name=="load_basic": return lambda b: b
        return super().find_class(mod,name)
def pp(x):
    if not hasattr(x,"st"): return x
    st=x.st[1] if isinstance(x.st,tuple) else x.st
    import struct
    b=st["_symbol_expr"]; ds=[]
    for i in range(len(b)-7):
        v=struct.unpack("<d",b[i:i+8])[0]
        if v==v and 1e-3<abs(v)<1e3: ds.append((i,v))
    return ("PE", ds, b.hex(), [(k.st[1] if isinstance(k.st,tuple) else k.st) for k in st["_parameter_symbols"]][0].get("_name"), st["_parameter_symbols"].__len__()) if 0 else ("PE", ds, [(k.st[1] if isinstance(k.st,tuple) else k.st).get("_name") for k in st["_parameter_symbols"]] ) or ( [(k.st[1] if isinstance(k.st,tuple) else k.st).get("_name") for k in st["_parameter_symbols"]], len(st["_symbol_expr"]), st.get("_parameters") is not None, st.get("_names") )
o=U(io.BytesIO(raw)).load()
print(sorted(o.st.keys()))
for ci in o.st["_data"]:
    d=ci.st[1] if isinstance(ci.st,tuple) else ci.st
    op=d["operation"]; st=getattr(op,"st",None)
    st=st[1] if isinstance(st,tuple) else (st or {})
    print(type(op).__name__, [pp(x) for x in st.get("_params",[])], [q.st["_index"] if isinstance(q.st,dict) else q.st[1]["_index"] for q in d["qubits"]], [c.st["_index"] if isinstance(c.st,dict) else c.st[1]["_index"] for c in d["clbits"]])
for k in ("name","_base_name","global_phase","_global_phase"): print(k,o.st.get(k))

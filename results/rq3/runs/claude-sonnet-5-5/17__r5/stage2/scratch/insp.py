import re,codecs,pickle,pickletools,io,collections
src=open('/w/test/test_circuit_cutting.py').read()
m=re.search(r'"circuit": "(gAS[^"]*)"',src)
raw=codecs.decode(m.group(1).encode().decode('unicode_escape').encode(),'base64')
print(len(raw))
c=collections.Counter()
for op,arg,pos in pickletools.genops(raw):
    if op.name in('GLOBAL','STACK_GLOBAL'): pass
    if op.name=='SHORT_BINUNICODE' and arg.startswith('qiskit'): c[arg]+=1
print(c)
class Stub:
    def __init__(s,*a,**k): s.args=a
    def __setstate__(s,st): s.state=st
    def __repr__(s): return f"{type(s).__name__}"
reg={}
class U(pickle.Unpickler):
    def find_class(self,mod,name):
        if mod.startswith('qiskit'):
            return reg.setdefault((mod,name),type(name,(Stub,),{}))
        if mod.startswith('symengine'):
            return lambda *a: ('SYM',a)
        return super().find_class(mod,name)
o=U(io.BytesIO(raw)).load()
print(o.state.keys() if hasattr(o,'state') else o)
st=o.state
print({k:(v if k!='_data' else '...') for k,v in st.items() if k not in('_qubits','_clbits','_data','_parameter_table')})
for ci in st['_data']:
    s=ci.args if not hasattr(ci,'state') else ci.state
    print(type(ci).__name__, getattr(ci,'args',None) and [getattr(a,'state',a) if not isinstance(a,list) else len(a) for a in ci.args][:1], )
    break
print('----')
qs=st['_qubits']; cs=st['_clbits']
def d(x): return getattr(x,'state',None) or getattr(x,'args',None)
ci=st['_data'][0]
print(type(ci), ci.__dict__ if hasattr(ci,'__dict__') else ci)
print('====')
def gstate(g):
    s=g.state
    return s[1] if isinstance(s,tuple) else s
for ci in st['_data']:
    s=ci.state[1]; g=s['operation']; gs=gstate(g)
    ps=gs.get('_params')
    def pp(p):
        if hasattr(p,'state'):
            ss=p.state; ss=ss[1] if isinstance(ss,tuple) else ss
            return ('P',{k:str(v)[:60] for k,v in ss.items()})
        return p
    print(type(g).__name__, [pp(p) for p in (ps or [])], [qs.index(q) for q in s['qubits']], [cs.index(c) for c in s['clbits']])
print('####')
seen=set()
for ci in st['_data']:
    g=ci.state[1]['operation']
    if type(g).__name__=='RZGate':
        p=gstate(g)['_params'][0]; ss=p.state; ss=ss[1] if isinstance(ss,tuple) else ss
        e=ss['_symbol_expr']; print(e[1][0].hex() if isinstance(e,tuple) else e, ss['_name_map'].keys() if '_name_map' in ss else '')

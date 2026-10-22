import sys,subprocess,re
names=sys.argv[1:]
for n in names:
    out=subprocess.run(['git','grep','-n','-w','-E',n,'0.24.0','--','qiskit/**/__init__.py','qiskit/__init__.py'],capture_output=True,text=True).stdout.splitlines()
    out+=subprocess.run(['git','grep','-n','-E',r'^(class|def) '+n+r'\b','0.24.0','--','qiskit'],capture_output=True,text=True).stdout.splitlines()
    pk=set()
    for l in out:
        f=l.split(':')[1]
        txt=l.split(':',3)[3].strip()
        if re.match(r'^(from|import)\s',txt) or re.match(r'^\s+%s,?$'%n,txt) or txt.startswith(('class','def')):
            pk.add(f.replace('/__init__.py','').replace('.py','').replace('/','.'))
    print(n,sorted(pk))

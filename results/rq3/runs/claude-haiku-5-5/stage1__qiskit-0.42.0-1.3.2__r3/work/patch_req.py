import pathlib
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text()


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)


# BC 8: the 'i' pattern is de-uncertained by the precision pass
rep('''     src("qiskit/circuit/quantumcircuit.py", "def cnot/toffoli/fredkin/mct/i present", "absent")])''',
    '''     src("qiskit/circuit/quantumcircuit.py", "def cnot/toffoli/fredkin/mct/i present", "absent")],
    require="The 'i' pattern is receiver-traced only (generic name); calls on untraced QuantumCircuit receivers are not reported.")''')
# BC 22: the 'header' pattern is de-uncertained by the precision pass
rep('''     src("qiskit/circuit/quantumcircuit.py", "class attrs header/extension_lib at 222-223", "absent")])''',
    '''     src("qiskit/circuit/quantumcircuit.py", "class attrs header/extension_lib at 222-223", "absent")],
    require="The 'header' pattern is receiver-traced only (generic name); untraced receivers are not reported.")''')
# BC 26: the 'condition' pattern is de-uncertained by the precision pass
rep('''    [note("6110-709f"), src("qiskit/dagcircuit/dagdepnode.py", "condition kw/attr at 0.23.2:54/71", "absent")])''',
    '''    [note("6110-709f"), src("qiskit/dagcircuit/dagdepnode.py", "condition kw/attr at 0.23.2:54/71", "absent")],
    require="The 'condition' attribute pattern is receiver-traced only (generic name); nodes obtained from DAG methods are not reported.")''')
p.write_text(s)
print("requirements updated")

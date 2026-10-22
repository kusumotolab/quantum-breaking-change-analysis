import pathlib
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} got {n}: {old[:70]!r}")
    s = s.replace(old, new)


rep('add("write" and "null" if False else None,', 'add(None,')
rep('add("environment" and None,', 'add(None,', count=4)
rep('add("call" and None,', 'add(None,')
rep('add("alias_removal",\n    co("import", [m("qiskit.converters.circuit_to_dagdependency") ]) if False else\n'
    '    co("reference", [m("qiskit.Aer") ]) if False else\n    co("environment"),',
    'add(None,\n    co("environment"),')
rep('add("optional_param_removal",\n    co("call", [m("qiskit.quantum_info.random_pauli_list")]) if False else\n'
    '    co("call", [m("qiskit.visualization.plot_histogram")]) if False else\n'
    '    co("call", [m("qiskit.visualization.plot_histogram")]),',
    'add(None,\n    co("call", [m("qiskit.visualization.plot_histogram")]),')
rep('co("reference", [m("qiskit.quantum_info.process_fidelity", None)]) if False else\n    ', '')
rep('[note("remove-deprecated-circuit-methods") if False else\n     note("remove-deprecated-quantumcircuit-a8c6") if False else\n'
    '     "releasenotes/notes/1.0 (rollup-removals / remove-extensions notes list these methods)",',
    '[note("remove-extensions-ce52"),')
rep('note("singleton")', 'note("singletons-8378")', count=2)
rep('[note("latex-refactor-0745") if False else note("qasm2-new-api-4e1e"),',
    '[note("qasm2-new-api-4e1e"),')
rep('[note("qv-perf-be76"), note("add-qv-function-a899"),\n     note("fix-qpy-custom-gates-name-conflict-5c4c") if False else note("qv-perf-be76")],',
    '[note("qv-perf-be76"), note("add-qv-function-a899")],')
old_gate = ('co("write",\n    co("write", [m("qiskit.circuit.XGate", x, False) for x in ["label", "duration", "unit", "condition"]] +\n'
            '               [m("qiskit.circuit.YGate", x, False) for x in ["label", "duration", "unit", "condition"]] +\n')
rep('co("write", [m("qiskit.circuit.XGate", x, False) for x in ["label", "duration", "unit", "condition"]] +\n'
    '               [m("qiskit.circuit.YGate", x, False) for x in ["label", "duration", "unit", "condition"]] +\n',
    'co("write", [\n')
rep('[m("qiskit.circuit.Measure", x, False)', '[m("qiskit.circuit.measure.Measure", x, False)')
rep('[m("qiskit.circuit.Reset", x, False)', '[m("qiskit.circuit.reset.Reset", x, False)')
p.write_text(s)
print("patched")

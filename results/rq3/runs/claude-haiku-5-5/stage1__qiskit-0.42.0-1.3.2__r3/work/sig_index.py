import ast
import subprocess
import sys

LIB = sys.argv[1]


def show(rev, path):
    return subprocess.run(["git", "-C", LIB, "show", f"{rev}:{path}"],
                          capture_output=True, text=True, check=True).stdout


def params(src, name):
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return [a.arg for a in node.args.args]
    return None


old = params(show("0.23.2", "qiskit/transpiler/preset_passmanagers/__init__.py"),
             "generate_preset_pass_manager")
print("OLD generate_preset_pass_manager params:", old and old.index("approximation_degree"))
new = params(show("1.3.2", "qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py"),
             "generate_preset_pass_manager")
print("NEW generate_preset_pass_manager approximation_degree index:", new and new.index("approximation_degree"))
print("OLD convert_to_target:", params(show("0.23.2", "qiskit/providers/backend_compat.py"), "convert_to_target"))
print("OLD draw(QuantumCircuit):", params(show("0.23.2", "qiskit/circuit/quantumcircuit.py"), "draw"))
print("NEW draw(QuantumCircuit):", params(show("1.3.2", "qiskit/circuit/quantumcircuit.py"), "draw"))
print("OLD circuit_drawer:", params(show("0.23.2", "qiskit/visualization/circuit/circuit_visualization.py"), "circuit_drawer"))
print("NEW circuit_drawer:", params(show("1.3.2", "qiskit/visualization/circuit/circuit_visualization.py"), "circuit_drawer"))

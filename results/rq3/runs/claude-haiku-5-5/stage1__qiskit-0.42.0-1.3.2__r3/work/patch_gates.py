import pathlib
import re
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text()
start = s.index('add("write",\n    co("write", [\n')
end_marker = '[m("qiskit.circuit.reset.Reset", x, False) for x in ["label", "duration", "unit", "condition"]]),\n'
end = s.index(end_marker, start) + len(end_marker)
new_block = '''GATE_NAMES = [
    "XGate", "YGate", "ZGate", "HGate", "IGate", "SGate", "SdgGate", "TGate", "TdgGate", "SXGate",
    "SXdgGate", "SwapGate", "iSwapGate", "DCXGate", "ECRGate", "RCCXGate", "RC3XGate", "CHGate",
    "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate",
    "C4XGate", "CYGate", "CZGate",
]
CONTROLLED_NAMES = [g for g in GATE_NAMES if g.startswith("C") and g not in ("CCXGate",) or g == "CCXGate"]
GATE_FQNS = [f"qiskit.circuit.library.{g}" for g in GATE_NAMES] + [
    "qiskit.circuit.measure.Measure", "qiskit.circuit.reset.Reset"]
IMMUTABLE = ["label", "duration", "unit", "condition"]
add(None,
    co("write", [m(g, x, False) for g in GATE_FQNS for x in IMMUTABLE] +
       [m(f"qiskit.circuit.library.{g}", "ctrl_state", False) for g in CONTROLLED_NAMES]),
'''
s = s[:start] + new_block + s[end:]
p.write_text(s)
print("gate block replaced")

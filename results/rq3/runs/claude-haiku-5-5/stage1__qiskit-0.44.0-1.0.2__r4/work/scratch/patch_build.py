# One-off cleanup of build_bc.py: drop dead "... if False else None" statements and tidy target expressions.
import sys
path = sys.argv[1]
lines = open(path).read().split("\n")
out = []
i = 0
while i < len(lines):
    line = lines[i]
    if line.startswith("bcs.append(bc("):
        j = i + 1
        while not lines[j].strip().startswith("))"):
            j += 1
        if "if False" in lines[j]:
            i = j + 1
            continue
    out.append(line)
    i += 1
src = "\n".join(out)
subs = {
    'members(["qiskit.quantum_info"], None) and [': '[',
    '[{"fqn": "qiskit.quantum_info.pauli_basis", "member": None, "uncertain": None}][0:0] or mods(["qiskit.quantum_info.pauli_basis"]),':
        'mods(["qiskit.quantum_info.pauli_basis"]),',
    'members([], None) or mods(state_eps),': 'mods(state_eps),',
    'members(QC, name, name in ("uc", "diagonal") and False or True),': 'members(QC, name, True),',
    '    members(["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"],\n            None) and\n    [t for ep': '    [t for ep',
    "0.25.0: Pauli.__init__(self, data=None, x=None, z=None, *, label=None) (label is keyword-only); 1.0.2: Pauli.__init__(self, data=None).":
        "0.25.0: Pauli.__init__(self, data=None, x=None, z=None, *, label=None): x is positional-or-keyword, z and label are keyword-only; 1.0.2: Pauli.__init__(self, data=None).",
    "0.25.0: Pauli.__init__ has positional-or-keyword x and z; 1.0.2: Pauli.__init__(self, data=None) only.":
        "0.25.0: Pauli.__init__ has x positional-or-keyword and z keyword-only; 1.0.2: Pauli.__init__(self, data=None) only.",
    '"The name must no longer match a restricted pattern; 0.25.0: Register.name_format is defined (register.py:56). 1.0.2: not defined.",':
        '"Register names are no longer restricted by a regular expression (release note). 0.25.0: Register.name_format is defined (register.py:56); 1.0.2: not defined.",',
}
for old, new in subs.items():
    n = src.count(old)
    if n != 1:
        print("WARN count", n, "for:", old[:70])
    src = src.replace(old, new)
open(path, "w").write(src)
print("remaining 'if False':", src.count("if False"), "| lines:", src.count("\n"))

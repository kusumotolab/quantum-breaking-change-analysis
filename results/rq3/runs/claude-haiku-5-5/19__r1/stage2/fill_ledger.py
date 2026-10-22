import json, sys
path = sys.argv[1]
r = json.load(open(path))
bcs = {b["Id"]: b for b in json.load(open("stage1/bc_final_list.json"))["breaking_changes"]}
NOTE_NF = "No hit in the complete AST locate run (stage2/locate-run.json) and no text hit in the supplemental scan over every file (stage2/supplemental-run.json)."
special = {
 0: ("repaired", ["src/pqca/backend.py"],
     ["stage2/locations.json: src/pqca/backend.py:22 (call qiskit.execute)",
      "releasenotes/notes/1.0/remove-execute-699e9aca1662c174.yaml (BC evidence)"],
     "Replaced with backend.run(qskt.transpile(circuit, backend), shots=1).result(), the adaptation from the 1.0 note. Covered by test_aer_backend (runs the simulator end to end)."),
 2: ("repaired", ["src/pqca/backend.py", "setup.cfg", "docs/requirements.txt"],
     ["stage2/locations.json: src/pqca/backend.py:8 (qiskit.Aer.get_backend, a default argument evaluated at import)",
      "releasenotes/notes/1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml (BC evidence)"],
     "qiskit.Aer -> `from qiskit_aer import Aer` (drop-in per the 1.0 note), added next to `import qiskit as qskt`; the default argument and the docstring now use Aer. qiskit.IBMQ is not referenced by the client. The new dependency qiskit-aer==0.16.0 is declared in setup.cfg and docs/requirements.txt and installed through extra_install_commands."),
 21: ("repaired", ["src/pqca/update_frame.py"],
     ["stage2/supplemental-locations.json: src/pqca/update_frame.py:61 (read qiskit.circuit.Bit#index); the AST locator did not flag it",
      "releasenotes/notes/1.0/fixes_10744-83e5f33f5db74a22.yaml (BC evidence)"],
     "q.index -> circuit.find_bit(q).index, the adaptation in the BC list. The AST locator missed it because qargs comes from tuple-unpacking circuit.data (untraced receiver); it surfaced as 4 test errors on the unrepaired client and was then found by the supplemental scan. Caveat: 0.42 Bit.index was the index inside the bit's own register; find_bit gives the circuit-level index. The cell mapping is circuit-level already (len(circuit.qubits) check, single qreg), and this is the same for single-register cell circuits, which the tests use. Multi-register cell circuits are a behaviour change to review."),
 8: ("unaffected", [], ["stage2/supplemental-locations.json: src/pqca/tessellation.py:14 (text hit)"],
     "Only hit is the word 'validation' in a docstring. The client does not import qiskit.utils.validation."),
 9: ("unaffected", [], ["stage2/supplemental-locations.json: docs/source/conf.py:9, 32, 34 (text hits)"],
     "Only hits are Sphinx's own 'extensions' config name and comments. The client does not use qiskit.extensions."),
 28: ("unaffected", [], ["stage2/supplemental-locations.json: src/pqca/automaton.py:47; src/pqca/update_frame.py:62"],
      "automaton.py:47 calls append on update_circuit, which is QuantumCircuit(size) (automaton.py:45), not a PassManager. update_frame.py:62 is list.append. Neither uses PassManager.append's removed keyword arguments."),
 29: ("unaffected", [], ["stage2/supplemental-locations.json: src/pqca/automaton.py:47; src/pqca/update_frame.py:62"],
      "Same two calls as BC 28: QuantumCircuit.append and list.append, not PassManager.append."),
 48: ("unaffected", [], ["stage2/supplemental-locations.json: src/pqca/backend.py:31 (comment text)"],
      "Only hit is a comment mentioning Qasm; the client does not use qiskit.qasm.Qasm."),
 53: ("unaffected", [], ["stage2/supplemental-locations.json: 16 text hits on single-letter names (x, lambda x)"],
      "All hits match the bare identifier 'x' in circuit.x(qubit), list comprehensions and lambdas; none is qiskit.pulse.builder. Client code is not pulse-based."),
 60: ("not_found", [], ["grep for convert_to_target and add_delay over the workspace: no matches"],
      "The supplemental scan skipped its two filtered patterns for BC 60 (--allow-partial). Reviewed by grep instead: the client uses neither convert_to_target nor add_delay."),
 61: ("unaffected", [], ["stage2/locations.json and supplemental run: src/pqca/backend.py:23 (the new transpile call)"],
      "The only transpile call is the one added by the BC 0 repair: one circuit and one backend, no list-valued arguments."),
 62: ("unaffected", [], ["stage2/supplemental-locations.json: src/pqca/backend.py:23 (the new transpile call)"],
      "No backend_properties or faulty-qubit configuration is passed to transpile; the backend is the Aer simulator."),
 63: ("environment_checked", [], ["stage2/preflight.json; sandbox /venv: Python 3.10.22"],
      "Python 3.10 satisfies 1.3.2's >=3.9. setup.cfg still says python_requires = >=3.8, which the new qiskit does not support; not edited (outside the dependency policy). Flagged for the user."),
 64: ("environment_checked", [], ["sandbox: fresh uv venv (--clear); qiskit==1.3.2 installed from the locks file"],
      "No qiskit-terra dependency in setup.cfg or setup.py. docs/requirements.txt still pins legacy qiskit-terra==0.18.3 and other old qiskit-* packages; that docs freeze is not installed in validation, and it is flagged for the user rather than rebuilt."),
 65: ("environment_checked", [], ["sandbox: symengine 0.13.0 (>=0.11,<0.14), rustworkx 0.16.0 (>=0.15.0), psutil 6.1.1 (from qiskit-aer)"],
      "Runtime requirements are met. The client does not use parallel_map, so the default process-count change does not affect it."),
 66: ("environment_checked", [], ["sandbox install log: qiskit, qiskit-aer and psutil installed from wheels, with no build step"],
      "No source build occurred. The pqca editable install is pure Python."),
}
for e in r["entries"]:
    bid = e["bc_id"]
    if bid in special:
        st, files, ev, note = special[bid]
    else:
        st, files, ev, note = "not_found", [], [f"stage2/locate-run.json: {e['hit_count']} hits"], NOTE_NF
        if bcs[bid]["Changed_object"]["type"] == "environment":
            st, ev, note = "environment_checked", ["stage2/preflight.json"], "Environment BC; no client code to locate."
    e.update(status=st, changed_files=files, evidence=ev, notes=note)
r["extra_install_commands"] = ["uv pip install --no-deps --exclude-newer 2025-02-06T15:16:41+00:00 qiskit-aer==0.16.0 psutil==6.1.1"]
cmds = [
 'cd /w && python -c "import pqca.automaton"',
 'cd /w && python -c "import pqca.backend"',
 'cd /w && python -c "import pqca.update_frame"',
 'cd /w && python -m pytest -q -p no:cacheprovider',
]
seqs = [30, 31, 32, 33]
r["validation"] = {"overall": "passed", "commands": [{"command": c, "status": "passed", "exec_seq": s} for c, s in zip(cmds, seqs)]}
json.dump(r, open(path, "w"), indent=2)
print("entries", len(r["entries"]), {s: sum(1 for e in r["entries"] if e["status"] == s) for s in set(e["status"] for e in r["entries"])})

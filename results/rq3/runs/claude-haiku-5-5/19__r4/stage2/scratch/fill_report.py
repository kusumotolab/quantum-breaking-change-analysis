import json
import sys

REPORT = sys.argv[1]
r = json.load(open(REPORT))

LOC = "py_locate (stage2/locate-run.json, complete): "
SUP = "grep_locate --scope all (stage2/supplemental-run.json): "
ENV_EVID = "sandbox seq 36 (installed versions/requirements)"
NO_CAND = "no AST-locator hit and no supplemental text candidate for this API"
NO_AST_SUP_NOISE = "no AST-locator hit; supplemental text candidates were unrelated tokens"

fill = {}
fill[0] = dict(
    status="repaired", hit_count=1, changed_files=["src/pqca/backend.py"],
    evidence=[LOC + "pattern 'ref qiskit.execute' hit src/pqca/backend.py:22 (high, via import)",
              "pre-edit sandbox run seq 6-9: import/collection fail on qiskit.Aer, see BC 2",
              "post-edit validation seq 32-35 passed"],
    notes="qiskit.execute(circuit, backend, shots=1).result() replaced by "
          "backend.run(qskt.transpile(circuit, backend), shots=1).result(), the Adaptation_method "
          "(transpile, then backend.run). Same result object, so .success/.get_counts are unchanged. "
          "Single-circuit call, so BC 57 (list broadcast) does not apply.")
fill[2] = dict(
    status="repaired", hit_count=1, changed_files=["src/pqca/backend.py", "setup.cfg", "docs/requirements.txt"],
    evidence=[LOC + "pattern 'ref qiskit.Aer' hit src/pqca/backend.py:8 (high, default argument, evaluated at import)",
              "pre-edit sandbox run seq 6-9: AttributeError: module 'qiskit' has no attribute 'Aer'",
              "post-edit validation seq 32-35 passed"],
    notes="'from qiskit import Aer' replaced by 'from qiskit_aer import Aer' (new import placed next to "
          "'import qiskit as qskt'; the name Aer does not clash with anything in backend.py). The default "
          "argument and the docstring now reference qiskit_aer.Aer. qiskit-aer==0.15.1 is declared in setup.cfg "
          "(install_requires) and docs/requirements.txt and installed in the sandbox as an extra install "
          "(psutil==6.1.1 as its own dependency; it is not a direct client requirement). Version pick: the "
          "newest qiskit-aer that resolves against qiskit 1.3.2 under the 2025-02-06 exclude-newer cutoff and "
          "is released as stable.")
fill[11] = dict(
    status="repaired", hit_count=1, changed_files=["src/pqca/update_frame.py"],
    evidence=[SUP + "pattern 'read qiskit.circuit.Qubit#index' (pattern_index 32) at src/pqca/update_frame.py:61 (low, text)",
              LOC + "0 hits: receiver 'q' is an untraced loop variable over circuit.data, so the AST locator could not resolve it",
              "pre-edit validation seq 23-24: AttributeError: 'Qubit' object has no attribute 'index' (update_frame.py:61)",
              "qiskit 1.3.2 sandbox: Qubit has no 'index' attribute; QuantumCircuit.find_bit exists (seq 25)",
              "post-edit validation seq 32-35 passed"],
    notes="'cell[q.index]' replaced by 'cell[circuit.find_bit(q).index]' (the Adaptation_method). Equivalent "
          "for this function: it already uses circuit.qregs[0] as the only register, so the circuit-wide "
          "index equals the per-register index the old Bit.index returned. Locator recall gap: the AST locator "
          "did not trace this receiver; the supplemental text scan found it.")
fill[61] = dict(status="environment_checked", hit_count=0, changed_files=[],
    evidence=[ENV_EVID], notes="Python 3.10.22 in the sandbox (image pybd-py:3.10) is at or above the 3.9 "
    "minimum for qiskit 1.3.2. Nothing to change.")
fill[62] = dict(status="environment_checked", hit_count=0, changed_files=[],
    evidence=[ENV_EVID], notes="qiskit 1.3.2 requires symengine>=0.11,<0.14 (no platform marker); the environment "
    "installs symengine==0.13.0 from /locks/new.txt, which satisfies it. Nothing to change.")
fill[63] = dict(status="environment_checked", hit_count=0, changed_files=[],
    evidence=[ENV_EVID], notes="qiskit 1.3.2 requires rustworkx>=0.15.0; the environment installs rustworkx==0.16.0. "
    "Nothing to change.")
fill[64] = dict(status="environment_checked", hit_count=0, changed_files=[],
    evidence=[ENV_EVID, "sandbox grep of /w/src and /w/test for psutil: no matches"],
    notes="qiskit 1.3.2 does not require psutil. psutil==6.1.1 is present only because qiskit-aer==0.15.1 "
    "requires psutil>=5 (added as an extra install). The client does not import psutil, so no change.")
fill[65] = dict(status="environment_checked", hit_count=0, changed_files=[],
    evidence=[ENV_EVID, "sandbox grep of /w/src and /w/test for plot_/visualization/circuit_drawer: no matches"],
    notes="The client does not call any of the graphviz-backed plotting functions, so graphviz is not needed. "
    "Nothing to change.")

# Everything else: no locator hit; check whether the supplemental candidates relate to it.
SUP_NOISE_BCS = {5, 25, 43, 49, 57}
for b in r["entries"]:
    i = b["bc_id"]
    if i in fill:
        b.update(fill[i])
        continue
    if i in SUP_NOISE_BCS:
        b.update(status="not_found", hit_count=0, changed_files=[],
                 evidence=[LOC + "0 hits", SUP + "only text candidates, none on the named API"],
                 notes=NO_AST_SUP_NOISE + " (text matches on unrelated tokens, e.g. 'cx', 'append', lambda expressions, the word 'extensions' in docs/source/conf.py; reviewed, not affected)")
    else:
        b.update(status="not_found", hit_count=0, changed_files=[],
                 evidence=[LOC + "0 hits", SUP + "no candidates"],
                 notes=NO_CAND)

r["extra_install_commands"] = [
    "uv pip install --no-deps --exclude-newer 2025-02-06T15:16:41+00:00 --find-links /tools/wheelhouse qiskit-aer==0.15.1 psutil==6.1.1"
]

CMDS = [
    'cd /w && python -c "import pqca.automaton"',
    'cd /w && python -c "import pqca.backend"',
    'cd /w && python -c "import pqca.update_frame"',
    'cd /w && python -m pytest -q -p no:cacheprovider',
]
SEQ = [32, 33, 34, 35]
r["validation"] = {
    "overall": "passed",
    "commands": [{"command": c, "status": "passed", "exec_seq": s} for c, s in zip(CMDS, SEQ)],
}
json.dump(r, open(REPORT, "w"), indent=2)
print("entries:", len(r["entries"]))

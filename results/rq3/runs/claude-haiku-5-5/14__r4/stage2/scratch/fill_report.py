import json, sys

report_path, = sys.argv[1:]
with open(report_path, encoding="utf-8") as fh:
    report = json.load(fh)

NB0 = "examples/pennylane/0_Getting_started/0_Getting_started.ipynb"
NB3 = "examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb"
NB4 = "examples/pennylane/4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane/4_Simulation_of_noisy_quantum_circuits_on_Amazon_Braket_with_PennyLane.ipynb"
VALIDATION = ("cd /w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE && python /tools/nb2py.py "
              "/w/examples/pennylane/3_Hydrogen_Molecule_geometry_with_VQE/3_Hydrogen_Molecule_geometry_with_VQE.ipynb "
              "/tmp/nb.py && python /tmp/nb.py")

LOCATE = "pylocate complete run (locate-run.json): no location for this BC's patterns"
TEXT = "text check of client .py/.ipynb: no occurrence of {}"

def not_found(bc, names):
    return {
        "bc_id": bc, "status": "not_found", "hit_count": 0, "changed_files": [],
        "evidence": [LOCATE, TEXT.format(names)],
        "notes": "No affected use in the client; nothing edited.",
    }

entries = {
    0: {
        "bc_id": 0, "status": "repaired", "hit_count": 4,
        "changed_files": [NB0, NB4],
        "evidence": [
            "pylocate: " + NB0 + " cell 21 line 18: qml.draw(circuit)(params)",
            "pylocate: " + NB4 + " cell 9 lines 13-14 and cell 15 line 4: qml.draw(...)",
            "changelog-0.31.0 #3920 and v0.31.0 signature: qml.draw(..., show_matrices=True) (checked in sandbox seq 8)",
        ],
        "notes": ("Adaptation: pass show_matrices=False at each of the four call sites so the output "
                  "matches the 0.30.0 behaviour (drop-in per the BC's Adaptation_method). Only the call "
                  "arguments changed; outputs were not cleared. The declared validation command does not "
                  "execute these two notebooks, so the edits are verified by signature inspection, not by running them."),
    },
    11: {
        "bc_id": 11, "status": "repaired", "hit_count": 1,
        "changed_files": [NB3],
        "evidence": [
            "pylocate: " + NB3 + " cell 40 line 84: qml.grouping.group_observables(h.ops, h.coeffs)",
            "baseline validation (exec seq 5, exit 1): AttributeError: module 'pennylane' has no attribute 'grouping'",
            "sandbox seq 6 at pennylane 0.31.0: qml.pauli.group_observables and qml.pauli.optimize_measurements exist; hasattr(qml, 'grouping') is False",
            "BC reference: v0.31.0 pennylane/pauli/__init__.py exports group_observables",
        ],
        "notes": "Adaptation: qml.grouping.group_observables -> qml.pauli.group_observables (same name, same signature per BC evidence). Validated by exec seq 7.",
    },
    18: {
        "bc_id": 18, "status": "environment_checked", "hit_count": 0,
        "changed_files": [],
        "evidence": [
            "environment.yml line 36: scipy==1.9.3 (within the 0.31.0 bound <=1.10)",
            "environment.yml and test/integ_tests/requirements.txt: autograd not declared",
            "sandbox seq 1-2 install: scipy 1.9.3 and autograd 1.5 from /locks/new.txt (both satisfy the tightened bounds)",
        ],
        "notes": "Config/environment BC: no edit needed for this BC. The pennylane pin in environment.yml was moved by the dependency update, not by this BC.",
    },
}

entries[1] = not_found(1, "Operator/Tensor .data reads in pennylane examples (only torch/custom .data in examples/hybrid_jobs)")
for bc in (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17):
    entries[bc] = not_found(bc, "the removed or changed names for this BC")

entries[16]["notes"] = ("qml.grad(circuit, argnum=0) in 6_Adjoint_gradient_computation uses the default "
                        "autograd interface (no JAX) and qml.grad is not a BC 16 target: not affected.")
entries[13]["notes"] = "Only 'from collections import Counter' (stdlib) matched; pennylane.collections is not imported."
entries[14]["notes"] = "qml.map absent at 0.31.0 (sandbox seq 8); no client use."
entries[15]["notes"] = "qml.QNodeCollection absent at 0.31.0 (sandbox seq 8); no client use."
entries[10]["notes"] = "qml.op_sum absent at 0.31.0 (sandbox seq 8); no client use."
entries[12]["notes"] = "qml.utils.sparse_hamiltonian absent at 0.31.0 (sandbox seq 8); no client use."

report["entries"] = [entries[i] for i in range(19)]
report["extra_install_commands"] = []
report["validation"] = {
    "overall": "passed",
    "commands": [{"command": VALIDATION, "status": "passed", "exec_seq": 7}],
}

with open(report_path, "w", encoding="utf-8") as fh:
    json.dump(report, fh, indent=2)
    fh.write("\n")
print("entries", len(report["entries"]))

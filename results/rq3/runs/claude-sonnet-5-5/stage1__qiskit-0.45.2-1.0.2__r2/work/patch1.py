s = open('gen_bc.py').read()


def rep(a, b):
    global s
    assert a in s, a[:40]
    s = s.replace(a, b)


rep(' (Break depends on each argument being omitted; the filter matches calls omitting either-or via one `omits` entry for add_delay, filter_faulty positions are not given in the note.)', ' No argFilters: a call omitting either argument is affected.')
rep('"reference" if False else "call"', '"call"')
rep('Qiskit 1.0.0 removes QuantumCircuit.metadata = None, Register.name_format and ScheduleBlock-style hooks per the rollup.', 'Qiskit 1.0.0 removes Register.name_format (deprecated 0.40).')
rep('"Register.name_format had no restriction in 1.0 (regex was [a-z][a-zA-Z0-9_]*); drop usage. For metadata use {} instead of None."', '"Drop usage: there is no restriction on register names any more; the former regular expression was [a-z][a-zA-Z0-9_]*."')
rep('Verified: circuit metadata setter at 1.0.2 raises TypeError for non-dict values; Register name_format (2 hits at 0.45.2) absent at 1.0.2.', 'Verified: `name_format` appears twice in register.py at 0.45.2 and not at 1.0.2.')
rep("Pass style='clifford' (the 0.45 default) explicitly to keep the previous look (value taken from general knowledge, not confirmed in this run).\",True,\"Old default style name and the exact parameter location were not verified against source.\"", "Pass style='clifford' explicitly to keep the previous look (0.45.2 qcstyle.py load_style: default style 'default', with a warning naming style='clifford' as the current default).\",False,\"\"")
rep('changes the default matplotlib circuit drawer style to', 'changes the default matplotlib circuit drawer style (verified: 1.0.2 qcstyle.py loads styles/iqp.json by default) to')
rep(' Source of the default was not traced.', '')
rep('"base_class_removal","write",\n    [T("qiskit.circuit.Measure"', 'None,"write",\n    [T("qiskit.circuit.Measure"')
rep('[T("qiskit.synthesis.TwoQubitBasisDecomposer","__call__"),T("qiskit.quantum_info.TwoQubitBasisDecomposer","__call__")]', '[T("qiskit.quantum_info.TwoQubitBasisDecomposer","__call__"),T("qiskit.quantum_info.synthesis.TwoQubitBasisDecomposer","__call__")]')
rep('the keyword `target` alias when calling a TwoQubitBasisDecomposer instance is removed (deprecated 0.40); the argument is `unitary`.', 'the keyword `target` alias when calling a TwoQubitBasisDecomposer instance is removed (verified: @deprecate_arg("target", new_alias="unitary") on __call__ at 0.45.2, absent from the 1.0.2 signature); the argument is `unitary`. The class itself moved to qiskit.synthesis (see the quantum_info.synthesis BC). Instance calls `decomp(...)` are only matched when the receiver is traced.')
i = s.index('add("Qiskit 1.0.0: passing a PauliList')
j = s.index('add("Qiskit 1.0.0: DAGCircuit')
s = s[:i] + '''add("Release note: passing a PauliList as the observable of Estimator.run is no longer supported (upgrade_quantum_info note). Not confirmed in source: base_estimator/utils at 0.45.2 do not mention PauliList and 1.0.2 only registers PauliList as a list type in ObservablesArray, so the exact failing call shape is unknown. Recorded as non-locatable.",
    R("1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"),None,"environment",None,
    "Before: estimator.run(circ, pauli_list)\\nAfter (from the note): estimator.run(circ, SparsePauliOp(pauli_list))",True,"Source change not confirmed; only the release note supports it, so no locatable pattern is emitted.")
''' + s[j:]
rep('Remove calls: jobs are started on creation by the primitive; use job.result()/status().', 'Remove explicit submit()/wait_for_final_state() calls (public submit() at 0.45.2 became private _submit() at 1.0.2); the release note gives no replacement.')
open('gen_bc.py', 'w').write(s)

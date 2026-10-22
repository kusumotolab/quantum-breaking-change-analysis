import re
s=open('build_bc.py').read()
s=s.replace('{"name": "idle_wires", "position": 10}','{"name": "idle_wires", "position": None}')
a=s.index('bc("Changed in 2.0.0: the timeline drawer')
b=s.index('# 12 QuantumCircuit internals')
new='''bc("Changed in 2.0.0: the timeline drawer needs the target argument, because instructions no longer carry durations (Instruction.duration removed). Signature at 2.0.0 (qiskit/visualization/timeline/interface.py): draw(program, style, time_range, disable_bits, show_clbits, idle_wires, plot_barriers, show_delays, show_labels, plotter, axis, filename, target=None, *, ...); the docstring says target 'needs to be specified in Qiskit 2.0 in order to get the instruction durations' (parameter added in 1.3, still defaults to None, so omission does not raise at the signature level).",
   "call", [T("qiskit.visualization.timeline_drawer"), T("qiskit.visualization.timeline.draw"), T("qiskit.visualization.timeline.interface.draw")],
   "Before: timeline_drawer(circ). After: timeline_drawer(circ, target=backend.target).",
   [R20+"remove-instruction-duration-*.yaml (upgrade_circuits)", "git show 2.0.0:qiskit/visualization/timeline/interface.py:34-60"], "optional_param_addition",
   filt={"omits": [{"name": "target", "position": 12}]})
'''
s=s[:a]+new+s[b:]
# real references
M={
"remove-assemble-*.yaml":"notes/2.0/remove-assemble-2d5d9cea4ca504f5.yaml",
"remove-qobj-*.yaml":"notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",
"remove-backend-v1-*.yaml":"notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",
"deprecate-backendv1-*.yaml":"notes/1.2/backendv1-d0d0642ed38fed3c.yaml",
"remove-fake-backends-v1-*.yaml":"notes/2.0/remove-fake-v1-backends-b66bc47886702904.yaml",
"remove-providers-*.yaml":"notes/2.0/remove_provider_abc-87b611c223311a40.yaml",
"remove-primitives-v1-*.yaml":"notes/2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml",
"remove-pulse-*.yaml":"notes/2.0/remove-pulse-eb43f66499092489.yaml, notes/2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml, notes/2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml, notes/2.0/remove-pulse-qpy-07a96673c8f10e38.yaml, notes/2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",
"remove-result-mitigation-*.yaml":"notes/2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml",
"remove-classicalfunction-*.yaml":"notes/2.0/remove_classical_function-7d9057bc5c77d268.yaml, notes/2.0/boolean_expression_update-39c19edbbe71ba0d.yaml",
"remove-stochastic-swap-*.yaml":"notes/2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml",
"remove-cxcancellation-*.yaml":"notes/2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",
"remove-legacy-scheduling-*.yaml":"notes/2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",
"remove-condition-*.yaml":"notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",
"remove-instruction-duration-*.yaml":"notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml",
"remove-quantumcircuit-internal-*.yaml":"notes/2.0/remove-circuit-cruft-30740668cf2f04e0.yaml, notes/1.2/deprecate-circuit-internal-helpers-ee65fbac455de47c.yaml",
"fix-measure-active-*.yaml":"notes/2.0/closes_12345-2356fd2d919e3f4a.yaml",
"remove-backend-properties-*.yaml, remove-transpile-args-*.yaml":"notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml, notes/2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",
"remove-backend-properties-*.yaml":"notes/2.0/remove-backend-props-transpiler-64aa771784084313.yaml",
"transpile-default-opt-level-*.yaml":"notes/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml",
"directionality-*.yaml":"notes/2.0/translation-direction-40059e267f77e178.yaml",
"remove-dagnode-dag-*.yaml, remove-sort-key-*.yaml":"notes/2.0/removal_13022-13f237b337e3d5fb.yaml",
"remove-sort-key-*.yaml":"notes/2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml",
"remove-deprecate-function-*.yaml":"notes/2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml",
"remove-add-control-*.yaml":"notes/2.0/private-add_control-2367872c0f7136c4.yaml",
"remove-basicsimulator-config-*.yaml":"notes/2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",
"control-flow-op-nodes-*.yaml":"notes/2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml",
"fix-blueprint-copy-empty-like-*.yaml":"notes/2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml",
"idle-wires-auto-*.yaml":"notes/2.0/closes_12361-d3ea2c442a4a74a7.yaml",
"bit-register-rust-*.yaml":"notes/2.0/add-bit-register-rust-979dd113aefb3563.yaml",
"remove-result-*":"",
}
def rep(m):
    return m.group(0)
# patterns of form R20+"<key> (<sect>)" or R20+"<key>"
def sub(m):
    key=m.group(1); sect=m.group(2) or ''
    return '"releasenotes/'+M.get(key,'UNMAPPED:'+key).replace(', notes/','; releasenotes/notes/')+sect+'"'
s=re.sub(r'R20\+"([^"\(]*?\.yaml(?:, [^"\(]*?\.yaml)?)( \([^"]*\))?"',sub,s)
open('build_bc.py','w').write(s)

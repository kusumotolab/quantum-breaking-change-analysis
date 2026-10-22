import json, sys
src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src))
extra = {
    0: [("cirq.ops.QFT", None), ("cirq.ops.fourier_transform.QFT", None)],
    1: [("cirq.sim.final_wavefunction", None), ("cirq.sim.mux.final_wavefunction", None)],
    2: [("cirq.linalg.subwavefunction", None), ("cirq.linalg.transformations.subwavefunction", None)],
    3: [("cirq.linalg.wavefunction_partial_trace_as_mixture", None), ("cirq.linalg.transformations.wavefunction_partial_trace_as_mixture", None)],
    4: [("cirq.qis.validate_normalized_state", None), ("cirq.qis.states.validate_normalized_state", None), ("cirq.sim.validate_normalized_state", None)],
    5: [("cirq.protocols.has_mixture_channel", None)],
    6: [("cirq.protocols.mixture_channel", None)],
    7: [("cirq.sim.SimulatesIntermediateWaveFunction", None)],
    8: [("cirq.sim.WaveFunctionSimulatorState", None)],
    9: [("cirq.sim.WaveFunctionStepResult", None)],
    10: [("cirq.sim.WaveFunctionTrialResult", None)],
    11: [("cirq.study.trial_result.TrialResult", None)],
    12: [("cirq.protocols.channel", None)],
    13: [("cirq.protocols.has_channel", None)],
    14: [("cirq.protocols.SupportsChannel", None)],
    17: [("cirq.optimizers.two_qubit_to_fsim.decompose_two_qubit_interaction_into_four_fsim_gates_via_b", None)],
    18: [("cirq.protocols.measurement_key", None)],
    19: [("cirq.sim.CliffordState", "stabilizers"), ("cirq.sim.CliffordState", "destabilizers"), ("cirq.sim.clifford.CliffordState", "stabilizers"), ("cirq.sim.clifford.CliffordState", "destabilizers")],
    20: [("cirq.sim.CliffordState", "perform_measurement"), ("cirq.sim.clifford.CliffordState", "perform_measurement")],
    21: [("cirq.experiments.random_quantum_circuit_generation.random_rotations_between_grid_interaction_layers_circuit", None)],
    24: [("cirq.contrib.quantum_volume.quantum_volume.calculate_quantum_volume", None)],
    25: [("cirq.contrib.routing.device.xmon_device_to_graph", None)],
}
for bc in d["breaking_changes"]:
    for fqn, member in extra.get(bc["Id"], []):
        t = {"fqn": fqn, "member": member}
        if member is not None:
            t["uncertain"] = True
        bc["Changed_object"]["targets"].append(t)
json.dump(d, open(dst, "w"), indent=2)
open(dst, "a").write("\n")
print("wrote", dst, len(d["breaking_changes"]), "BCs")

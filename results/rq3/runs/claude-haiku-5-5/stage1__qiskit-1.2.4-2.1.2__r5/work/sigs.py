import json, sys
snap = json.load(open("api_snapshot.json"))
def show(mod, name, member=None):
    for tag in ("old", "new"):
        mods = snap[tag]
        if mod not in mods or name not in mods[mod]["names"]:
            print(f"  {tag}: MISSING {mod}.{name}")
            continue
        e = mods[mod]["names"][name]
        if member is None:
            s = e.get("sig")
        else:
            s = e.get("members", {}).get(member, {}).get("sig")
        if s is None:
            print(f"  {tag}: {mod}.{name}{'.'+member if member else ''} kind={e.get('kind')} (no sig)")
            continue
        pos = s["positional"]; d = set(s["defaults"])
        rendered = ", ".join(p + ("=" if p in d else "") for p in pos)
        kw = ("*" + s["vararg"]) if s["vararg"] else ("*" if s["kwonly"] else "")
        ko = ", ".join(k + ("=" if k in d else "") for k in s["kwonly"])
        kwa = ("**" + s["kwarg"]) if s["kwarg"] else ""
        print(f"  {tag}: ({rendered}{', ' + kw if kw else ''}{', ' + ko if ko else ''}{', ' + kwa if kwa else ''})")
targets = [
 ("qiskit.compiler.transpiler", "transpile", None),
 ("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "generate_preset_pass_manager", None),
 ("qiskit.transpiler.preset_passmanagers.common", "generate_routing_passmanager", None),
 ("qiskit.transpiler.preset_passmanagers.common", "generate_scheduling", None),
 ("qiskit.transpiler.passmanager", "PassManager", "run"),
 ("qiskit.transpiler.passmanager", "StagedPassManager", "run"),
 ("qiskit.qpy.interface", "dump", None),
 ("qiskit.qpy.interface", "load", None),
 ("qiskit.transpiler.target", "Target", "from_configuration"),
 ("qiskit.transpiler.preset_passmanagers.common", "generate_translation_passmanager", None),
 ("qiskit.transpiler.preset_passmanagers.common", "generate_unroll_3q", None),
 ("qiskit.transpiler.passes.layout.vf2_utils", "build_average_error_map", None),
 ("qiskit.dagcircuit.collect_blocks", "BlockCollector", "collect_all_matching_blocks"),
 ("qiskit.providers.basic_provider.basic_simulator", "BasicSimulator", "run"),
 ("qiskit.providers.basic_provider.basic_provider", "BasicProvider", "backends"),
 ("qiskit.circuit.library.phase_oracle", "PhaseOracle", "__init__"),
 ("qiskit.circuit.library.generalized_gates.uc", "UCGate", "__init__"),
 ("qiskit.result.result", "Result", "__init__"),
 ("qiskit.circuit.quantumcircuit", "QuantumCircuit", "draw"),
 ("qiskit.visualization.timeline.interface", "draw", None),
]
for mod, name, mem in targets:
    print(f"{mod}.{name}" + (f".{mem}" if mem else ""))
    show(mod, name, mem)

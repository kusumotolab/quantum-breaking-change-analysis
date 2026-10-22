"""Build bc_candidate_list.json / bc_final_list.json for qiskit 1.2.0 -> 2.0.0.

Entry points are computed from the 1.2.0 static surface (surf_1.2.0.json): every
package-level module that binds the name, plus its defining module. Each BC's
evidence is recorded in Reference; the source checks it rests on were run with
api_surface.py / check_api.py and git grep at both tags.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = json.load(open(os.path.join(HERE, "surf_1.2.0.json")))

PACKAGES = {m for m in OLD if any(k.startswith(m + ".") for k in OLD)} | {"qiskit"}


def entry_points(name, defining=None):
    """Public entry points for `name` as bound in the 1.2.0 tree."""
    out = set()
    for mod, info in OLD.items():
        if "names" not in info or "pulse" in mod:
            continue
        if any(seg.startswith("_") for seg in mod.split(".")):
            continue
        ent = info["names"].get(name)
        if not ent or ent["kind"] not in ("class", "function", "import"):
            continue
        if mod in PACKAGES:
            out.add(f"{mod}.{name}")
        elif ent["kind"] in ("class", "function"):
            out.add(f"{mod}.{name}")
    if defining:
        out.add(defining)
    return sorted(out)


def members(cls_fqns, names):
    """Member targets for class entry points (receiver-based access)."""
    out = []
    for fqn in cls_fqns:
        for m in names:
            out.append({"fqn": fqn, "member": m})
    return out


def tgt(fqns, member=None, uncertain=None):
    out = []
    for f in fqns:
        t = {"fqn": f, "member": member}
        if uncertain is not None:
            t["uncertain"] = uncertain
        out.append(t)
    return out


def ref_module(fqn):
    return {"fqn": fqn, "member": None}


def ctor(fqns):
    return [{"fqn": f, "member": "__init__"} for f in fqns]


def kw(names):
    return {"keywords": list(names)}


def omits(name, pos):
    return {"omits": [{"name": name, "position": pos}]}


BCS = []


def add(bc_type, ctype, targets, description, adaptation, refs, require=None, arg_filters=None):
    entry = {
        "bc_type": bc_type,
        "Changed_object": {"type": ctype},
        "BC_description": description,
        "Adaptation_method": adaptation,
        "Reference": refs,
        "RequireInfoFlag": bool(require),
        "RequireInfo": require or "",
    }
    if targets is not None:
        entry["Changed_object"]["targets"] = targets
    if arg_filters:
        entry["Changed_object"]["argFilters"] = arg_filters
    BCS.append(entry)


NOTE_PULSE = "notes/2.0/remove-pulse-eb43f66499092489.yaml"
RN = "releasenotes/notes/"
MG = "https://quantum.cloud.ibm.com/docs/guides/qiskit-2.0 (migration guide)"
NO_PULSE_REPL = ("No Qiskit 2.0 replacement exists for pulse-level code (migration guide: pulse "
                 "removed, no in-Qiskit alternative); the fix depends on how the client used it: "
                 "remove the use, or pin Qiskit 1.x for that code path.")

# ---------------------------------------------------------------- pulse ----
add(None, "reference", [ref_module("qiskit.pulse")],
    "The `qiskit.pulse` package is removed in 2.0.0 (deprecated in 1.3.0). Every module under it "
    "(`qiskit/pulse/**`, 1.2.0) is deleted, so `import qiskit.pulse` and any name below it fail. "
    "Source: `git diff --diff-filter=D 1.2.0 2.0.0 -- qiskit/pulse` lists 37+ removed pulse files; "
    "`qiskit.pulse` is not importable at 2.0.0.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-eb43f66499092489.yaml (upgrade)", f"{RN}1.3/deprecate-pulse-package-07a621be1db7fa30.yaml",
     "commit 056f2865c (deprecate pulse, #13164); fdd5e96d6 (remove pulse module files, #13872)",
     "source: 1.2.0 qiskit/pulse/__init__.py present; 2.0.0 absent", MG],
    require="No in-Qiskit replacement; the adaptation depends on the client's pulse usage.")

add("method_removal", "reference",
    tgt(entry_points("pulse_drawer")) + [ref_module("qiskit.visualization.pulse_v2")],
    "Pulse drawing is removed: `qiskit.visualization.pulse_drawer` (a function, 1.2.0 signature "
    "`pulse_drawer(program, style=, backend=, ...)`) and the `qiskit.visualization.pulse_v2` package "
    "are deleted in 2.0.0. Source: 1.2.0 visualization/__init__ exports `pulse_drawer`; 2.0.0 does not.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-eb43f66499092489.yaml (upgrade_visualization)",
     "source: git diff 1.2.0 2.0.0 -- qiskit/visualization/__init__.py removes `pulse_v2 import draw as pulse_drawer`"],
    require="No replacement; pulse drawing has no Qiskit 2.0 equivalent.")

add("field_removal", "reference",
    tgt(["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"], "calibrations") +
    tgt(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"], "calibrations") +
    tgt(["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"], "calibrations"),
    "The `calibrations` property (pulse calibrations) is removed from `QuantumCircuit`, `DAGCircuit` "
    "and `DAGDependency` in 2.0.0. Source: 1.2.0 `QuantumCircuit#calibrations` (method/property) and "
    "`dagdependency.DAGDependency#calibrations` exist; absent at 2.0.0 (AST surface), and no "
    "`calibrations` in 2.0.0 `qiskit/dagcircuit/` or `crates/circuit/src/dag_circuit.rs`.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_circuits)",
     "commit 5184ca43d (Remove calibrations APIs and related functionality #13861)"],
    require="Pulse-only API; no replacement. Fix depends on client use of calibrations.")

add("method_removal", "reference",
    tgt(["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"],
        None) and
    members(["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"],
            ["has_calibration_for", "add_calibration"]) +
    members(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"],
            ["has_calibration_for", "add_calibration"]),
    "`QuantumCircuit.has_calibration_for`, `QuantumCircuit.add_calibration`, `DAGCircuit.has_calibration_for` "
    "and `DAGCircuit.add_calibration` are removed in 2.0.0 (pulse calibrations). Source: all four exist at "
    "1.2.0 (`quantumcircuit.py`, `dagcircuit.py`); absent at 2.0.0.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_circuits)",
     "commit 5184ca43d (#13861)"],
    require="Pulse-only API; no replacement.")

add("method_removal", "reference",
    members(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"],
            ["has_calibration", "get_calibration", "instruction_schedule_map",
             "update_from_instruction_schedule_map"]),
    "`Target.has_calibration`, `Target.get_calibration`, `Target.instruction_schedule_map` and "
    "`Target.update_from_instruction_schedule_map` are removed in 2.0.0. Source: present in 1.2.0 "
    "`transpiler/target.py`; absent in 2.0.0.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],
    require="Pulse-only API; no replacement.")

add("field_removal", "reference",
    members(["qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"],
            ["calibration"]),
    "The `calibration` attribute of `InstructionProperties` is removed in 2.0.0 (pulse). Source: "
    "1.2.0 `InstructionProperties.__init__(duration=, error=, calibration=)` and a `calibration` attribute; "
    "2.0.0 `__init__(duration=, error=)` only.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],
    require="Pulse-only attribute; no replacement.")

add("optional_param_removal", "call",
    ctor(["qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"]),
    "The `calibration=` keyword of `InstructionProperties(...)` is removed in 2.0.0. Source: 1.2.0 "
    "signature `(duration=None, error=None, calibration=None)`; 2.0.0 `(duration=None, error=None)`.",
    "Drop the `calibration=` argument. No replacement (pulse-only).",
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)",
     "source: qiskit/transpiler/target.py 1.2.0 vs 2.0.0"],
    require="Pulse-only argument; no replacement.",
    arg_filters=kw(["calibration"]))

PULSE_PASSES = ["PulseGates", "ValidatePulseGates", "RXCalibrationBuilder", "RZXCalibrationBuilder",
                "RZXCalibrationBuilderNoEcho", "EchoRZXWeylDecomposition", "NormalizeRXAngle"]
add("class_removal", "reference",
    [ref_module(f"qiskit.transpiler.passes.{n}") for n in PULSE_PASSES] +
    [ref_module(f"qiskit.transpiler.passes.calibration.{n}") for n in
     ["PulseGates", "RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho", "RXCalibrationBuilder"]] +
    [ref_module(f"qiskit.transpiler.passes.optimization.{n}") for n in
     ["EchoRZXWeylDecomposition", "NormalizeRXAngle"]] +
    [ref_module(f"qiskit.transpiler.passes.scheduling.{n}") for n in ["ValidatePulseGates"]],
    "Pulse/calibration transpiler passes are removed in 2.0.0: " + ", ".join(PULSE_PASSES) +
    " (and the `qiskit.transpiler.passes.calibration` package). Source: exported from `qiskit.transpiler.passes` "
    "in 1.2.0; absent in 2.0.0 (`qiskit/transpiler/passes/calibration/` deleted).",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)",
     "commit 4ae023a32 (Remove pulse-related passes #13798)"],
    require="Pulse-only passes; no replacement.")

add("method_removal", "reference",
    [ref_module("qiskit.transpiler.passes.calibration.rzx_templates.rzx_templates"),
     ref_module("qiskit.transpiler.passes.calibration.rzx_templates")],
    "The function `rzx_templates()` (transpiler pulse templates) is removed with the pulse passes in 2.0.0. "
    "Source: 1.2.0 `transpiler/passes/calibration/rzx_templates.py` present; deleted in 2.0.0.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)"],
    require="Pulse-only function; no replacement.")

add("optional_param_removal", "call",
    ctor(["qiskit.transpiler.passes.DenseLayout", "qiskit.transpiler.passes.layout.dense_layout.DenseLayout"]) +
    ctor(["qiskit.transpiler.passes.VF2Layout", "qiskit.transpiler.passes.layout.vf2_layout.VF2Layout"]) +
    ctor(["qiskit.transpiler.passes.VF2PostLayout", "qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout"]) +
    ctor(["qiskit.transpiler.passes.UnitarySynthesis", "qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis"]),
    "BackendV1-properties arguments of layout and synthesis passes are removed in 2.0.0: "
    "`DenseLayout(backend_prop=)`, `VF2Layout(properties=)`, `VF2PostLayout(properties=, coupling_map=)`, "
    "`UnitarySynthesis(backend_props=)`. Source: 1.2.0 __init__ signatures carry these; 2.0.0 do not.",
    "Replace the properties argument with a `target=` that carries the gate errors/durations, e.g. "
    "`DenseLayout(target=target)` instead of `DenseLayout(backend_prop=props)` (migration guide §3).",
    [f"{RN}2.0/remove-backend-props-transpiler-64aa771784084313.yaml (upgrade_transpiler)",
     "commit d9b8a186e (#13722), f2234fcfa (#13706)", MG],
    require=None,
    arg_filters=None)

# ------------------------------------------------- transpile / pipeline ---
TRANSPILE_EP = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
GEN_PM_EP = ["qiskit.transpiler.generate_preset_pass_manager",
             "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"]
PM_CONFIG_EP = ["qiskit.transpiler.PassManagerConfig", "qiskit.transpiler.passmanager_config.PassManagerConfig"]
TARGET_EP = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
ROUTING_EP = ["qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"]
TRANSL_EP = ["qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"]

add("optional_param_removal", "call",
    ctor([]) or [{"fqn": f, "member": None} for f in TRANSPILE_EP + GEN_PM_EP] +
    [{"fqn": "qiskit.transpiler.Target", "member": "from_configuration"},
     {"fqn": "qiskit.transpiler.target.Target", "member": "from_configuration"}] +
    [{"fqn": f, "member": "__init__"} for f in PM_CONFIG_EP],
    "The `inst_map` argument is removed (pulse instruction map) from `transpile`, "
    "`generate_preset_pass_manager`, `Target.from_configuration`, and `PassManagerConfig(...)` in 2.0.0. "
    "Source: 1.2.0 signatures contain `inst_map=`; 2.0.0 signatures do not.",
    "Remove `inst_map=`. Pulse-only, no replacement (migration guide §3/§4 says inst_map has no replacement).",
    [f"{RN}2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (upgrade_transpiler)",
     "source: qiskit/compiler/transpiler.py 1.2.0 vs 2.0.0", MG],
    require="Pulse-only argument, no replacement. Positional use of the removed slot is not matched by this keyword filter.",
    arg_filters=kw(["inst_map"]))

add("optional_param_removal", "call",
    [{"fqn": f, "member": None} for f in TRANSPILE_EP + GEN_PM_EP + ROUTING_EP + TRANSL_EP] +
    [{"fqn": f, "member": "__init__"} for f in PM_CONFIG_EP] +
    [{"fqn": f, "member": "from_configuration"} for f in TARGET_EP],
    "`backend_properties=` is removed from `transpile`, `generate_preset_pass_manager`, "
    "`generate_routing_passmanager`, `generate_translation_passmanager`, `PassManagerConfig` and "
    "`Target.from_configuration` in 2.0.0. Source: 1.2.0 signatures contain it; 2.0.0 do not "
    "(e.g. `common.generate_routing_passmanager` 1.2.0 `backend_properties=None`).",
    "Build a `Target` that carries the errors/durations and pass `target=` (migration guide §3):\n"
    "  Before: `transpile(qc, backend=b, backend_properties=props)`\n"
    "  After:  `transpile(qc, target=target)` where `target` has `InstructionProperties(error=..., duration=...)` "
    "per gate, or simply `transpile(qc, backend=b)` if the backend's own target is used.",
    [f"{RN}2.0/remove-backend-props-transpiler-64aa771784084313.yaml (upgrade_transpiler)",
     "commit d9b8a186e (#13722)", MG],
    require=None,
    arg_filters=kw(["backend_properties"]))

add("optional_param_removal", "call",
    [{"fqn": f, "member": None} for f in TRANSPILE_EP + GEN_PM_EP],
    "`instruction_durations=` is removed from `transpile` and `generate_preset_pass_manager` in 2.0.0 "
    "(deprecated in 1.3). Durations must now come from a `Target`. Source: 1.2.0 signatures contain "
    "`instruction_durations=`; 2.0.0 do not.",
    "Before: `transpile(qc, instruction_durations=durs, dt=dt)`\n"
    "After:  `target = Target.from_configuration(..., instruction_durations=durs, dt=dt)`; "
    "`transpile(qc, target=target)` (release note code).",
    [f"{RN}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (upgrade_transpiler)",
     f"{RN}1.3/fixes_13306-f9883a733491a72f.yaml", "commit 2d0e28f31 (#13338)"],
    require=None,
    arg_filters=kw(["instruction_durations"]))

add("optional_param_removal", "call",
    [{"fqn": f, "member": None} for f in TRANSPILE_EP + GEN_PM_EP],
    "`timing_constraints=` is removed from `transpile` and `generate_preset_pass_manager` in 2.0.0 "
    "(deprecated in 1.3). Source: 1.2.0 signatures contain it; 2.0.0 do not. "
    "`Target.from_configuration(timing_constraints=...)` still accepts it.",
    "Before: `transpile(qc, timing_constraints=tc)`\nAfter:  `target = Target.from_configuration(..., timing_constraints=tc)`; `transpile(qc, target=target)` (release note code).",
    [f"{RN}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (upgrade_transpiler)",
     f"{RN}1.3/fixes_13306-f9883a733491a72f.yaml"],
    require=None,
    arg_filters=kw(["timing_constraints"]))

add("null_placeholder", "call", None, "", "", [])  # placeholder removed below
BCS.pop()

add(None, "call",
    [{"fqn": f, "member": None} for f in TRANSPILE_EP + GEN_PM_EP],
    "Custom (non-standard) gates passed through `basis_gates=` are rejected in 2.0.0 with `ValueError` "
    "(deprecated in 1.3). Also in 2.0.0: `coupling_map` together with `basis_gates` or `backend` "
    "containing a gate on 3+ qubits raises `ValueError`, and `backend` together with `coupling_map` or "
    "`basis_gates` emits a `UserWarning`. Source: 2.0.0 "
    "`transpiler/preset_passmanagers/generate_preset_pass_manager.py` lines ~211-228 and ~338-362 "
    "(`Providing non-standard gates ... through the basis_gates argument is not allowed`).",
    "Before: `transpile(qc, basis_gates=['my_x', 'cx'])` with a custom gate\n"
    "After:  `target = Target.from_configuration(basis_gates=['my_x','cx'], num_qubits=n, "
    "custom_name_mapping={'my_x': XGate()})`; `transpile(qc, target=target)` (migration guide §3).",
    [f"{RN}1.3/deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml",
     f"{RN}2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (upgrade_transpiler)", MG,
     "source: generate_preset_pass_manager.py 2.0.0 lines 200-362"],
    require=None)

add("default_value_change", "call",
    [{"fqn": f, "member": None} for f in TRANSPILE_EP],
    "The implicit default `optimization_level` of `transpile` changes from 1 to 2 (the fallback when "
    "neither the argument nor the user config `transpile_optimization_level` is set). Source: "
    "1.2.0 `qiskit/compiler/transpiler.py` line ~312: `config.get(\"transpile_optimization_level\", 1)`; "
    "2.0.0 line ~254: `..., 2)`. Commit c8c53cc6f (\"Add a default optimization level to "
    "generate_preset_pass_manager (#12150)\") is in 1.2.0..2.0.0 (`git log -S`). Code that does not pass "
    "`optimization_level` gets different passes; trivial-layout assumptions may no longer hold.",
    "Pass `optimization_level=1` explicitly to keep the old behaviour (release note: \"you can simply set "
    "optimization_level=1\"); or set `transpile_optimization_level` in the user config.",
    [f"{RN}1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml (upgrade_transpiler; "
     "added after the 1.2.0 tag, describes this change)",
     "commit c8c53cc6f (#12150)", "source: compiler/transpiler.py 1.2.0 vs 2.0.0"],
    require=None,
    arg_filters=omits("optimization_level", 16))

add("default_value_change", "call",
    [{"fqn": f, "member": None} for f in TRANSPILE_EP],
    "`transpile` now assumes the qubits start in |0>: new argument `qubits_initially_zero=True` (1.3, "
    "2.0 signature). Passing circuits whose qubits are not in |0> without `qubits_initially_zero=False` "
    "gives different results. Source: 2.0.0 transpile "
    "signature `qubits_initially_zero=True`; `HighLevelSynthesis(qubits_initially_zero=)` added.",
    "Pass `qubits_initially_zero=False` when the circuit's initial state is not |0...0>.",
    [f"{RN}1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml (upgrade_transpiler)",
     "source: compiler/transpiler.py 2.0.0 signature"],
    require="Behavioural: whether a given circuit needs the flag depends on its initial state, which the locator cannot see.")

add("default_value_change", "call",
    [{"fqn": f, "member": None} for f in ROUTING_EP],
    "`generate_routing_passmanager` default `seed_transpiler` changes from `None` to `-1` (VF2PostLayout is "
    "no longer randomised by default). Its `backend_properties` argument is also removed. Source: "
    "1.2.0 `common.py` signature `seed_transpiler=None, backend_properties=None`; 2.0.0 `seed_transpiler=-1` and "
    "no `backend_properties`.",
    "To restore the old behaviour pass `seed_transpiler=None` explicitly.",
    [f"{RN}2.0/vf2-order-3ef2b4ca5ebd0588.yaml (upgrade_transpiler)", "source: preset_passmanagers/common.py 1.2.0 vs 2.0.0"],
    require=None,
    arg_filters=omits("seed_transpiler", 5))

add("null_placeholder", "call", None, "", "", []) if False else None

add(None, "subclass",
    [{"fqn": "qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin", "member": None}],
    "Translation-stage plugins must now emit directionality-respecting circuits; the preset pass managers no "
    "longer add the fix-up `GateDirection` pass to the translation stage (2.0.0). Source: "
    "2.0.0 release note; `generate_pre_op_passmanager` is deprecated (1.2.0 → 2.0.0 keeps it, unused by presets).",
    "Append `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the custom "
    "translation pass manager (release note code).",
    [f"{RN}2.0/translation-direction-40059e267f77e178.yaml (upgrade_transpiler)"],
    require=None)

# -------------------------------------------------------- transpile removed names
add("class_removal", "reference",
    [ref_module(f"qiskit.transpiler.passes.{n}") for n in ["StochasticSwap"]] +
    [ref_module("qiskit.transpiler.passes.routing.StochasticSwap"),
     ref_module("qiskit.transpiler.passes.routing.stochastic_swap.StochasticSwap")],
    "The `StochasticSwap` pass and the `\"stochastic\"` routing plugin are removed in 2.0.0 (deprecated 1.3). "
    "Source: 1.2.0 `transpiler/passes/routing/stochastic_swap.py` exports StochasticSwap; absent at 2.0.0. "
    "`transpile(..., routing_method=\"stochastic\")` now fails with a ValueError (routing plugin not present).",
    "Before: `transpile(qc, routing_method=\"stochastic\", layout_method=\"dense\", seed_transpiler=s, target=t)`\n"
    "After:  `transpile(qc, routing_method=\"sabre\", layout_method=\"dense\", seed_transpiler=s, target=t)` "
    "(release note code). For a direct pass: `StochasticSwap(coupling_map, ...)` -> `SabreSwap(coupling_map, heuristic=\"basic\")` "
    "(2.0.0 SabreSwap signature `coupling_map, heuristic, seed, fake_run, trials`). Note: the 1.3 deprecation "
    "note's pass example passes `backend.target` as the first argument, which does not match the 2.0.0 "
    "signature, so use the coupling map.",
    [f"{RN}2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml (upgrade_transpiler)",
     f"{RN}1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml", "commit 682e2d31 (#13791)",
     "source: routing/sabre_swap.py 2.0.0 SabreSwap signature"])

add("class_removal", "reference",
    [ref_module(f"qiskit.transpiler.passes.{n}") for n in ["CXCancellation"]] +
    [ref_module("qiskit.transpiler.passes.optimization.CXCancellation"),
     ref_module("qiskit.transpiler.passes.optimization.cx_cancellation.CXCancellation")],
    "`CXCancellation` is removed in 2.0.0 (deprecated 1.1). Source: 1.2.0 `passes/optimization/cx_cancellation.py`; "
    "absent at 2.0.0.",
    "Before: `pm.append(CXCancellation())`\nAfter:  `pm.append(InverseCancellation([CXGate()]))` "
    "(release note: \"fully semantically equivalent\"; `CXGate` from `qiskit.circuit.library`).",
    [f"{RN}2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml (upgrade_transpiler)",
     "commit 76e68ffd1 (#13426)", "source: InverseCancellation signature 2.0.0 `gates_to_cancel`"])

add("class_removal", "reference",
    [ref_module(f"qiskit.transpiler.passes.{n}") for n in ["ALAPSchedule", "ASAPSchedule", "DynamicalDecoupling", "AlignMeasures"]] +
    [ref_module("qiskit.transpiler.passes.scheduling.alap.ALAPSchedule"),
     ref_module("qiskit.transpiler.passes.scheduling.asap.ASAPSchedule"),
     ref_module("qiskit.transpiler.passes.scheduling.dynamical_decoupling.DynamicalDecoupling"),
     ref_module("qiskit.transpiler.passes.scheduling.alignments.align_measures.AlignMeasures")],
    "The legacy scheduling passes `ASAPSchedule`, `ALAPSchedule`, `DynamicalDecoupling` and `AlignMeasures` are "
    "removed in 2.0.0 (deprecated 1.1). Source: all four exported from `qiskit.transpiler.passes` in 1.2.0; absent in 2.0.0.",
    "Replacements named by the release note: `ASAPSchedule`->`ASAPScheduleAnalysis`, `ALAPSchedule`->`ALAPScheduleAnalysis`, "
    "`DynamicalDecoupling`->`PadDynamicalDecoupling`, `AlignMeasures`->`ConstrainedReschedule`. The "
    "replacements exist in 2.0.0 source, but they are analysis+padding passes with different wiring (and "
    "PadDynamicalDecoupling needs `target=` or `durations=`), so write the Before->After against the client's own pass manager.",
    [f"{RN}2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (upgrade_transpiler)",
     "commit bd30693331 (#13876)"],
    require="Replacement names confirmed in source, but no migration example for this client's pipeline exists; "
            "the replacement is not a drop-in (analysis + padding wiring, PadDynamicalDecoupling needs target/durations).")

add("class_removal", "reference",
    [ref_module(f"qiskit.transpiler.passes.{n}") for n in ["ConvertConditionsToIfOps"]] +
    [ref_module("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
     ref_module("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops.ConvertConditionsToIfOps")],
    "`ConvertConditionsToIfOps` is removed in 2.0.0 (deprecated 1.3) together with `Instruction.condition`. "
    "Source: 1.2.0 `passes/utils/convert_conditions_to_if_ops.py`; absent at 2.0.0.",
    "No conversion is needed once conditions are gone: write the classical control as `IfElseOp` "
    "(`with qc.if_test((cr[0], True)): qc.x(0)`), per the migration guide.",
    [f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_transpiler)", "commit 6c7ee8fbc (#13506)", MG])

add("class_removal", "reference",
    [ref_module("qiskit.transpiler.passes.Pass")] * 0 + [],
    "placeholder", "", [], None) if False else None

# ----------------------------------------------------- instruction / circuit
add("method_removal", "reference",
    members(["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"],
            ["cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion"]),
    "Five accidentally public `QuantumCircuit` helpers are removed in 2.0.0 (deprecated 1.2): `cast`, "
    "`cbit_argument_conversion`, `cls_instances`, `cls_prefix`, `qbit_argument_conversion`. Source: 1.2.0 "
    "`quantumcircuit.py` defines them; absent at 2.0.0 (AST surface). Commit 589b33892 (#13893).",
    "No replacement (internal helpers, never public). Remove the calls.",
    [f"{RN}2.0/remove-circuit-cruft-30740668cf2f04e0.yaml (upgrade_circuits)", "commit 589b33892 (#13893)"],
    require=None)

add("method_removal", "reference",
    [ref_module("qiskit.circuit.add_control.add_control"), ref_module("qiskit.circuit._add_control.add_control")] * 0 +
    [ref_module("qiskit.circuit.add_control.add_control")],
    "The internal `qiskit.circuit.add_control.add_control` function is removed (the module is renamed to the "
    "private `qiskit.circuit._add_control`). Source: 1.2.0 `circuit/add_control.py` exists; 2.0.0 has "
    "`circuit/_add_control.py` only (rename R062).",
    "Before: `add_control(SomeGate(...), num_ctrl_qubits, label, ctrl_state)`\n"
    "After:  `SomeGate(...).control(num_ctrl_qubits, label=label, ctrl_state=ctrl_state)` (release note).",
    [f"{RN}2.0/private-add_control-2367872c0f7136c4.yaml (upgrade_circuits)", "commit 63445e9236 (#13177)"],
    require=None)

add("field_removal", "reference",
    members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["condition"]),
    "`Instruction.condition` (the classical-condition attribute) is removed in 2.0.0 (deprecated 1.3). Source: "
    "1.2.0 `circuit/instruction.py` defines `condition`; 2.0.0 does not (AST surface).",
    "Before: `qc.x(0).c_if(cr, 3)`\nAfter:  `with qc.if_test((cr, 3)):\\n    qc.x(0)` (migration guide §1). "
    "For code that must run on both versions: `getattr(operation, \"condition\", None)`.",
    [f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)", "commit 6c7ee8fbc (#13506)", MG])

add("method_removal", "reference",
    members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["c_if", "condition_bits"]) +
    members(["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"], ["c_if"]),
    "`Instruction.c_if`, `Instruction.condition_bits` and `InstructionSet.c_if` are removed in 2.0.0 (deprecated "
    "1.3). Source: present in 1.2.0 `instruction.py` / `instructionset.py`; absent at 2.0.0. Chained "
    "`qc.x(0).c_if(...)` no longer works either.",
    "Before: `qc.x(0).c_if(cr, 3)`\nAfter:  `with qc.if_test((cr, 3)):\\n    qc.x(0)` (migration guide §1).",
    [f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)", "commit 6c7ee8fbc (#13506)", MG])

for name in ["duration", "unit"]:
    add("optional_param_removal", "call",
        ctor(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction",
              "qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"]),
        f"The `{name}=` keyword of `Instruction(...)` / `Gate(...)` constructors is removed in 2.0.0 (the "
        f"`duration`/`unit` attributes were deprecated in 1.3). Source: 1.2.0 `Instruction.__init__(name, num_qubits, "
        f"num_clbits, params, duration=None, unit='dt', label=None)`; 2.0.0 `(name, num_qubits, num_clbits, params, label=None)`.",
        "Remove the argument. Set durations on the backend `Target` instead: `target[\"cx\"][(0, 1)].duration = ...` "
        "(migration guide §2).",
        [f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)", "commit e3f5c25b22 (#13224)", MG],
        require=None,
        arg_filters=kw([name]))

add("field_removal", "reference",
    members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["duration", "unit"]),
    "The `duration` and `unit` attributes of `Instruction` (and `Gate`) are removed in 2.0.0 (deprecated 1.3). "
    "Source: 1.2.0 `instruction.py` defines both as properties; 2.0.0 does not. `QuantumCircuit.duration`/`unit` "
    "are NOT removed in 2.0.0 (deprecation extended to 3.0.0, see extend-deprecation-duration), so they are excluded.",
    "Read durations from the backend target: `properties = target[\"cx\"][(2, 4)]; duration = None if properties is None else properties.duration` (migration guide §2).",
    [f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_circuits)",
     f"{RN}2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml", "commit 6c7ee8fbc (#13506)", MG])

add("field_removal", "reference",
    members(["qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.dagcircuit.DAGNode"], ["sort_key"]),
    "The `DAGNode.sort_key` attribute is removed in 2.0.0 (deprecated 1.4). Source: 2.0.0 `dagcircuit/dagnode.py` "
    "keeps only a local `sort_key(bits)` helper; the node attribute is gone (commit 75436a485).",
    "Re-create the key from the node, as in the release note: for in/out nodes `str(node.wire)`, for op nodes "
    "`\",\".join(f\"{dag.find_bit(q).index:04d}\" for q in chain(node.qargs, node.cargs))`.",
    [f"{RN}2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml (upgrade_transpiler)", "commit 75436a485 (#13736)"],
    require=None)

add("optional_param_removal", "call",
    ctor(["qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.DAGInNode",
          "qiskit.dagcircuit.DAGOutNode"]),
    "The unused `dag` argument of the `DAGNode`, `DAGOpNode`, `DAGInNode`, `DAGOutNode` constructors is removed in 2.0.0. "
    "Source: release note removal_13022 and commit cc64dd72d (#13863). The 1.2.0 nodes are Rust-backed, so the "
    "constructor signature could not be read with the AST surface; the release note and commit are the evidence.",
    "Drop the `dag=` keyword.",
    [f"{RN}2.0/removal_13022-13f237b337e3d5fb.yaml (upgrade_circuits)", "commit cc64dd72d (#13863)"],
    require="Evidence is the release note and commit; constructor signature not confirmed in source (Rust-backed nodes).",
    arg_filters=kw(["dag"]))

add("default_value_change", "call",
    [{"fqn": f, "member": None} for f in ["qiskit.circuit.QuantumCircuit"]] * 0 +
    members(["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"], ["draw"]),
    "The effective default of `idle_wires` in circuit drawing changes from `True` (show all wires) to `\"auto\"` "
    "(hide idle wires only when the circuit has no layout) in 2.0.0. The signature default is still `None`; "
    "the resolved default changed in `visualization/circuit/circuit_visualization.py`: 1.2.0 "
    "`default_idle_wires = config.get(\"circuit_idle_wires\", True)`, 2.0.0 `..., \"auto\")`. Source: both tags.",
    "Pass `idle_wires=True` to keep showing every wire.",
    [f"{RN}2.0/closes_12361-d3ea2c442a4a74a7.yaml (upgrade_visualization)",
     "source: circuit_visualization.py 1.2.0 line ~206 vs 2.0.0 line ~210"],
    require=None,
    arg_filters=omits("idle_wires", 9))

add("default_value_change", "call",
    [{"fqn": "qiskit.visualization.circuit_drawer", "member": None},
     {"fqn": "qiskit.visualization.circuit.circuit_visualization.circuit_drawer", "member": None}],
    "The effective default of `idle_wires` in `circuit_drawer` changes from `True` to `\"auto\"` in 2.0.0 (see the "
    "QuantumCircuit.draw entry). Source: `visualization/circuit/circuit_visualization.py` 1.2.0 vs 2.0.0.",
    "Pass `idle_wires=True` to keep showing every wire.",
    [f"{RN}2.0/closes_12361-d3ea2c442a4a74a7.yaml (upgrade_visualization)",
     "source: circuit_visualization.py 1.2.0 vs 2.0.0"],
    require=None,
    arg_filters=omits("idle_wires", 10))

add("default_value_change", "call",
    [{"fqn": "qiskit.qpy.dump", "member": None}, {"fqn": "qiskit.qpy.serialization.dump", "member": None}] * 0 +
    [{"fqn": "qiskit.qpy.dump", "member": None}],
    "`qpy.dump(..., use_symengine=...)` defaults to `True` in 1.2.0 and `False` in 2.0.0, so the ParameterExpression "
    "payload is encoded with sympy instead of symengine by default. Source: 1.2.0 `qiskit/qpy/__init__.py` "
    "`dump(programs, file_obj, metadata_serializer=None, use_symengine=True, version=...)`; 2.0.0 "
    "`use_symengine=False`.",
    "Pass `use_symengine=True` explicitly if the payload must match 1.x encoding (requires symengine installed).",
    [f"{RN}2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (upgrade_qpy)", "source: qpy signatures 1.2.0 vs 2.0.0"],
    require=None,
    arg_filters=omits("use_symengine", 3))

add(None, "call",
    [{"fqn": "qiskit.qpy.dump", "member": None}],
    "QPY compatibility floor raised: `qpy.dump` can only emit QPY version 13 or 14 in 2.0.0 "
    "(`QPY_COMPATIBILITY_VERSION` 10 -> 13). A `version=` below 13 now fails, and payloads from 2.0 with QPY 13 "
    "load only in Qiskit >= 1.3. Also QPY files containing `ScheduleBlock` cannot be written in 2.0.0. "
    "Source: 2.0.0 `qiskit/qpy/common.py` line 26 `QPY_COMPATIBILITY_VERSION = 13` (1.2.0: 10).",
    "Drop `version=` below 13, or keep the writer on Qiskit 1.x for older-reader compatibility.",
    [f"{RN}2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (upgrade_qpy)", f"{RN}1.3/add-qpy-v13-3b22ae33045af6c1.yaml",
     "source: qiskit/qpy/common.py 1.2.0 vs 2.0.0"],
    require=None)

add(None, "call",
    [{"fqn": "qiskit.circuit.library.QuantumVolume", "member": "__init__"},
     {"fqn": "qiskit.circuit.library.quantum_volume.QuantumVolume", "member": "__init__"}],
    "`QuantumVolume` draws circuits from a different random generator (1.3): for the same seed the unitaries and "
    "permutations differ from 1.2.0. Source: `git diff 1.2.0 2.0.0 -- qiskit/circuit/library/quantum_volume.py` "
    "replaces the Haar-random SU(4) generation.",
    "If the exact circuit matters, generate it on 1.2.0 with `flatten=True`, export with `qpy.dump`, and load it here (release note).",
    [f"{RN}1.3/add-qv-function-a8990e248d5e7e1a.yaml (upgrade_circuits)", "source: quantum_volume.py diff 1.2.0..2.0.0"],
    require=None)

add(None, "call",
    [{"fqn": "qiskit.synthesis.ProductFormula", "member": "__init__"},
     {"fqn": "qiskit.synthesis.evolution.ProductFormula", "member": "__init__"},
     {"fqn": "qiskit.synthesis.LieTrotter", "member": "__init__"},
     {"fqn": "qiskit.synthesis.evolution.LieTrotter", "member": "__init__"},
     {"fqn": "qiskit.synthesis.SuzukiTrotter", "member": "__init__"},
     {"fqn": "qiskit.synthesis.evolution.SuzukiTrotter", "member": "__init__"},
     {"fqn": "qiskit.synthesis.QDrift", "member": "__init__"},
     {"fqn": "qiskit.synthesis.evolution.QDrift", "member": "__init__"}],
    "A custom `atomic_evolution` callable must take the circuit to append to: 2.0.0 calls "
    "`atomic_evolution(circuit, operator, time)` in place (1.2.0: `atomic_evolution(pauli_op, time) -> QuantumCircuit`). "
    "Source: 2.0.0 `synthesis/evolution/product_formula.py` lines ~103, ~187 and `wrap_custom_atomic_evolution`.",
    "Before: `def evo(pauli_op, time): ...; return circ`\nAfter:  `def evo(evol_circuit, pauli_op, time): ...` appending to `evol_circuit` in place (release note code).",
    [f"{RN}2.0/fixes_13858-2dacfc0431c1a6ea.yaml (upgrade_synthesis)", "source: product_formula.py 2.0.0"],
    require=None)

add(None, "read",
    members(["qiskit.circuit.CircuitInstruction", "qiskit.circuit.quantumcircuitdata.CircuitInstruction"], ["params"]),
    "For a `CircuitInstruction` holding a `UnitaryGate`, `.params` no longer includes the unitary matrix (2.0.0). "
    "Read the matrix from `CircuitInstruction.matrix` or `UnitaryGate.params` instead. Source: release note "
    "unitary-gate-rs; not reproducible from the AST surface (CircuitInstruction is Rust-backed in 2.0.0).",
    "Use `instr.matrix` or `instr.operation.params` for the matrix.",
    [f"{RN}2.0/unitary-gate-rs-e51f0928d053accd.yaml (upgrade_circuits)"],
    require="Behaviour evidenced by the release note only; the affected reads are not identifiable by name.")

add(None, "write",
    members(["qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.dagcircuit.DAGOpNode"], ["op"]),
    "DAG op nodes returned by `DAGCircuit` are fresh Python objects in 2.0.0: assigning `node.op = new_op` no longer "
    "changes the DAG (silently). Use `DAGCircuit.substitute_node` (1.3 note; 2.0.0 source Rust-backed). Source: "
    "1.3 release note dag-oxide; 2.0.0 `dag_circuit.rs`.",
    "Before: `for node in dag.op_nodes():\\n    node.op = new_op`\nAfter:  `for node in dag.op_nodes():\\n    dag.substitute_node(node, new_op)` (release note code).",
    [f"{RN}1.3/dag-oxide-60b3d7219cb21703.yaml (upgrade_transpiler)", f"{RN}2.0/unitary-gate-rs-e51f0928d053accd.yaml"],
    require="Behavioural (silent no-op); locator matches attribute writes on receivers it can trace to DAGOpNode only.")

add("default_value_change", "call",
    [{"fqn": "qiskit.dagcircuit.DAGCircuit", "member": "control_flow_op_nodes"}] * 0 +
    members(["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"], ["control_flow_op_nodes"]),
    "`DAGCircuit.control_flow_op_nodes()` returns an empty list instead of `None` when there are none (2.0.0). "
    "Source: 2.0.0 `crates/circuit/src/dag_circuit.rs` `fn control_flow_op_nodes -> Vec` (1.2.0 returned None).",
    "Before: `if dag.control_flow_op_nodes() is None:`\nAfter:  `if not dag.control_flow_op_nodes():` (release note).",
    [f"{RN}2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml (upgrade_circuits)"],
    require=None)

add("default_value_change", "call",
    members(["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit", "qiskit.QuantumCircuit"],
            ["measure_active"]),
    "`QuantumCircuit.measure_active()` names the classical register `meas` instead of `measure` (2.0.0; `measure` "
    "clashed with an OpenQASM keyword). Source: release note closes_12345; 2.0.0 `quantumcircuit.py` measure_active.",
    "Refer to the register as `meas`, or rename it explicitly after the call.",
    [f"{RN}2.0/closes_12345-2356fd2d919e3f4a.yaml (upgrade_circuits)"],
    require=None)

add(None, "call",
    members(["qiskit.circuit.library.BlueprintCircuit", "qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"],
            ["copy_empty_like"]),
    "`BlueprintCircuit.copy_empty_like()` (and so `NLocal`, `ZZFeatureMap`, ...) now returns a plain "
    "`QuantumCircuit` rather than a blueprint (2.0.0). Source: release note fix-blueprint-copy-empty; 2.0.0 "
    "returns `QuantumCircuit`.",
    "Code that relies on the result being a blueprint (e.g. calling `.reps` or `.ansatz` setters) must be changed.",
    [f"{RN}2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml (upgrade_circuits)"],
    require=None)

add(None, "call",
    [{"fqn": "qiskit.visualization.timeline.draw", "member": None}],
    "`timeline.draw` needs a `target=` in 2.0.0 to know instruction durations (instructions no longer carry durations). "
    "Source: 2.0.0 signature adds `target=None` (1.2.0 has none); the function reads durations from the target.",
    "Pass `target=backend.target` to `timeline.draw`.",
    [f"{RN}2.0/closes_12361-d3ea2c442a4a74a7.yaml (upgrade_visualization)", f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade_visualization)"],
    require=None)

add(None, "call",
    [{"fqn": "qiskit.result.Result", "member": "__init__"}, {"fqn": "qiskit.result.result.Result", "member": "__init__"}],
    "`Result` is keyword-only in 2.0.0 (`def __init__(self, *, backend_name=None, ...)`): any positional argument raises "
    "TypeError. `qobj_id` is no longer a named parameter (it lands in **kwargs). Source: 1.2.0 `Result.__init__(backend_name, backend_version, qobj_id, job_id, success, results, ...)` "
    "accepts positionals; 2.0.0 `qiskit/result/result.py` line 44-56 is keyword-only.",
    "Pass every argument by keyword: `Result(backend_name=..., backend_version=..., job_id=..., success=..., results=...)`.",
    [f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)", "source: result/result.py 1.2.0 vs 2.0.0"],
    require=None)

# ------------------------------------------------------------ 2.0 removals
add("class_removal", "reference",
    [ref_module(f"qiskit.providers.{n}") for n in ["Provider", "ProviderV1"]] +
    [ref_module("qiskit.providers.provider.Provider"), ref_module("qiskit.providers.provider.ProviderV1")],
    "The `Provider` and `ProviderV1` abstract base classes are removed in 2.0.0 (deprecated 1.1). Source: 1.2.0 "
    "`qiskit/providers/provider.py` present; deleted at 2.0.0.",
    "Remove `ProviderV1` as the parent. Keep a `get_backend(name=None, **kwargs)` method if callers use it; the release note gives a `backends(name, **kwargs)` implementation.",
    [f"{RN}2.0/remove_provider_abc-87b611c223311a40.yaml (upgrade_providers)", "commit b89dd7ff7 (#13435)"],
    require=None)

add("class_removal", "reference",
    [ref_module("qiskit.providers.BackendV1"), ref_module("qiskit.providers.backend.BackendV1")],
    "The `BackendV1` model is removed in 2.0.0 (deprecated 1.2): the `BackendV1` base class and everything "
    "built on it. Source: 1.2.0 `qiskit/providers/backend.py` `class BackendV1`; absent at 2.0.0.",
    "Move the backend to `BackendV2` (subclass `BackendV2` and provide `target`, `run`, `max_circuits`), or use `GenericBackendV2` for tests. A client-side migration is required; no mechanical rewrite.",
    [f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)", "commit 9c00a936d (#13793)", MG],
    require="The V1->V2 rewrite depends on the client's backend class; no mechanical Before->After is in the sources.")

add("class_removal", "reference",
    [ref_module("qiskit.providers.BackendV2Converter"), ref_module("qiskit.providers.backend_compat.BackendV2Converter")],
    "`BackendV2Converter` (V1 to V2 converter) is removed in 2.0.0. Source: 1.2.0 `providers/backend_compat.py`; "
    "absent at 2.0.0 (module deleted).",
    "No converter: build the `Target` directly (`Target.from_configuration(...)`) or use `GenericBackendV2`.",
    [f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)"],
    require="No direct replacement for a converted V1 backend; the Target must be rebuilt by hand.")

add("method_removal", "reference",
    [ref_module("qiskit.providers.convert_to_target"), ref_module("qiskit.providers.backend_compat.convert_to_target")],
    "The `convert_to_target` function (builds a `Target` from V1 configuration/properties) is removed in 2.0.0. "
    "Source: 1.2.0 `providers/backend_compat.py`; absent at 2.0.0.",
    "Use `Target.from_configuration(...)` or `GenericBackendV2`.",
    [f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)"],
    require="No direct replacement for V1 properties input; target must be rebuilt.")

add("class_removal", "reference",
    [ref_module("qiskit.providers.BackendPropertyError"), ref_module("qiskit.providers.exceptions.BackendPropertyError"),
     ref_module("qiskit.providers.BackendConfigurationError"),
     ref_module("qiskit.providers.exceptions.BackendConfigurationError")],
    "The exceptions `BackendPropertyError` and `BackendConfigurationError` are removed in 2.0.0 with the V1 model. "
    "Source: 1.2.0 `providers/exceptions.py`; absent at 2.0.0.",
    "Remove the `except` clauses that catch them along with the V1 code.",
    [f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)"],
    require=None)

add(None, "reference",
    [ref_module("qiskit.providers.models")],
    "The `qiskit.providers.models` package (`BackendConfiguration`, `BackendProperties`, `BackendStatus`, `PulseDefaults`, "
    "`JobStatus` and the others of the V1 model) is removed in 2.0.0. Source: 1.2.0 `providers/models/__init__.py` present; "
    "deleted at 2.0.0 (commit 9c00a936d). The `JobStatus` model is replaced by `qiskit.providers.JobStatus`.",
    "Use `BackendV2` attributes (`backend.name`, `backend.num_qubits`, `backend.target`) instead of `backend.configuration()`; "
    "see the 1.3 deprecation table in the release note.",
    [f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers)",
     f"{RN}1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml (BackendV1 -> BackendV2 table)"],
    require="Client-specific: depends which BackendConfiguration fields the client reads.")

add("method_removal", "reference",
    members(["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"],
            ["configuration", "run_experiment"]),
    "`BasicSimulator.configuration()` and `BasicSimulator.run_experiment()` are removed in 2.0.0 (both deprecated before). "
    "Source: 1.2.0 `basic_simulator.py` defines both; 2.0.0 does not.",
    "Before: `backend.configuration().n_qubits`\nAfter:  `backend.num_qubits` (table in the 1.3 release note: `backend.name`, "
    "`backend.num_qubits`, `backend.target.operation_names`, `backend.target.build_coupling_map()`).",
    [f"{RN}2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml (upgrade_providers)",
     f"{RN}1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"],
    require=None)

FAKE_V1 = ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q",
           "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]
add("class_removal", "reference",
    [ref_module(f"qiskit.providers.fake_provider.{n}") for n in FAKE_V1] +
    [ref_module("qiskit.providers.fake_provider.backends_v1.fake_5q.fake_5q_v1.Fake5QV1")],
    "All fake backends built on the V1 model are removed in 2.0.0: " + ", ".join(FAKE_V1) +
    " (and their `backends_v1` and `fake_pulse_backend` modules). Source: names exported from "
    "`qiskit.providers.fake_provider` in 1.2.0; absent at 2.0.0 (the package keeps `GenericBackendV2`).",
    "Use `GenericBackendV2(num_qubits=..., coupling_map=..., basis_gates=...)`, which simulates `run()` (release note).",
    [f"{RN}2.0/remove-fake-v1-backends-b66bc47886702904.yaml (upgrade_providers)", "commit fcb5d29c6 (#13805)"],
    require="GenericBackendV2 is the named replacement, but it is not a drop-in: configuration (props, errors, pulse) differs and the client's test expectations must be re-checked.")

add("optional_param_removal", "call",
    ctor(["qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"]),
    "`GenericBackendV2(calibrate_instructions=...)` is removed in 2.0.0 (pulse). Source: 1.2.0 __init__ "
    "`(num_qubits, basis_gates, coupling_map, control_flow, calibrate_instructions, dtm, seed, pulse_channels, noise_info)`; "
    "2.0.0 has no `calibrate_instructions` or `pulse_channels` (adds `dt`).",
    "Remove the argument. Pulse calibrations have no replacement.",
    [f"{RN}2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (upgrade_providers)"],
    require="Pulse-only argument; no replacement.",
    arg_filters=kw(["calibrate_instructions"]))

add("optional_param_removal", "call",
    ctor(["qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2"]),
    "`GenericBackendV2(pulse_channels=...)` is removed in 2.0.0 (pulse). Source: 1.2.0 __init__ has `pulse_channels=True`; 2.0.0 does not.",
    "Remove the argument. Pulse channel attributes have no replacement.",
    [f"{RN}2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (upgrade_providers)"],
    require="Pulse-only argument; no replacement.",
    arg_filters=kw(["pulse_channels"]))

add("method_removal", "reference",
    members(["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2",
             "qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2",
             "qiskit.providers.basic_provider.BasicSimulator"],
            ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"]),
    "The pulse-channel members of `BackendV2` are removed in 2.0.0 (deprecated 1.3): `instruction_schedule_map`, "
    "`drive_channel`, `measure_channel`, `acquire_channel`, `control_channel`. Source: all five defined on "
    "`providers/backend.py` `BackendV2` in 1.2.0; absent in 2.0.0.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-pulse-eb43f66499092489.yaml (upgrade_providers)",
     f"{RN}1.3/deprecate-pulse-package-07a621be1db7fa30.yaml (deprecations_providers)"],
    require="Pulse-only API; no replacement.")

add("class_removal", "reference",
    [ref_module("qiskit.primitives.Estimator"), ref_module("qiskit.primitives.Sampler"),
     ref_module("qiskit.primitives.BackendEstimator"), ref_module("qiskit.primitives.BackendSampler"),
     ref_module("qiskit.primitives.estimator.Estimator"), ref_module("qiskit.primitives.sampler.Sampler"),
     ref_module("qiskit.primitives.backend_estimator.BackendEstimator"),
     ref_module("qiskit.primitives.backend_sampler.BackendSampler")],
    "The Primitives V1 implementations are removed in 2.0.0: `Estimator`, `Sampler`, `BackendEstimator`, "
    "`BackendSampler` (deprecated 1.2). Source: exported from `qiskit.primitives` in 1.2.0; absent at 2.0.0.",
    "Replace with the V2 classes: `Estimator` -> `StatevectorEstimator`, `Sampler` -> `StatevectorSampler`, "
    "`BackendEstimator` -> `BackendEstimatorV2`, `BackendSampler` -> `BackendSamplerV2` (release note). The V2 "
    "interface takes PUBs (`estimator.run([(circuit, observables, params)])`) and returns `PrimitiveResult`, so the calls must be rewritten.",
    [f"{RN}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (upgrade_primitives)", "commit af52fd978 (#13877)"],
    require="V2 replacements exist (source-checked), but the call sites must change (PUB-based run and result shape); not a drop-in.")

add("alias_removal", "reference",
    [ref_module("qiskit.primitives.BaseEstimator"), ref_module("qiskit.primitives.BaseSampler"),
     ref_module("qiskit.primitives.base.BaseEstimator"), ref_module("qiskit.primitives.base.BaseSampler")],
    "The non-versioned aliases `BaseEstimator` and `BaseSampler` are removed in 2.0.0 (they aliased "
    "`BaseEstimatorV1` / `BaseSamplerV1`). Source: 1.2.0 `primitives/__init__.py` exports them; absent at 2.0.0.",
    "Before: `from qiskit.primitives import BaseEstimator`\nAfter:  `from qiskit.primitives import BaseEstimatorV1` (release note).",
    [f"{RN}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (upgrade_primitives)"],
    require=None)

add("method_removal", "reference",
    [ref_module("qiskit.primitives.utils.init_circuit"), ref_module("qiskit.primitives.utils.init_observable")],
    "The primitives utilities `init_circuit` and `init_observable` are removed in 2.0.0 (used only by V1 primitives). "
    "Source: 1.2.0 `primitives/utils.py`; absent at 2.0.0.",
    "`init_circuit(state)` -> `qc = QuantumCircuit(n); qc.initialize(state)`; `init_observable(obs)` -> `SparsePauliOp(obs)` (release note).",
    [f"{RN}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (upgrade_primitives)"],
    require=None)

add("method_removal", "reference",
    [ref_module("qiskit.primitives.utils.final_measurement_mapping")],
    "The primitives utility `final_measurement_mapping` is removed in 2.0.0. Source: 1.2.0 `primitives/utils.py`; absent at 2.0.0.",
    "Release note: use `QuantumCircuit.layout` and `SparsePauliOp.apply_layout` to adjust an operator for a layout, "
    "or `mthree.utils.final_measurement_mapping` (external package).",
    [f"{RN}2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (upgrade_primitives)"],
    require="Two alternatives named; which one matches the client's measurement mapping is not determinable from the library.")

add("class_removal", "reference",
    [ref_module("qiskit.result.LocalReadoutMitigator"), ref_module("qiskit.result.CorrelatedReadoutMitigator"),
     ref_module("qiskit.result.BaseReadoutMitigator"),
     ref_module("qiskit.result.mitigation.LocalReadoutMitigator"),
     ref_module("qiskit.result.mitigation.local_readout_mitigator.LocalReadoutMitigator"),
     ref_module("qiskit.result.mitigation.correlated_readout_mitigator.CorrelatedReadoutMitigator"),
     ref_module("qiskit.result.mitigation.base_readout_mitigator.BaseReadoutMitigator")],
    "The readout mitigators `LocalReadoutMitigator`, `CorrelatedReadoutMitigator` and `BaseReadoutMitigator`, and "
    "the `qiskit.result.mitigation` package, are removed in 2.0.0 (deprecated 1.3). Source: 1.2.0 exported from "
    "`qiskit.result`; absent at 2.0.0.",
    "No Qiskit replacement; the release note points to the `mthree` addon (qiskit-addon-mthree).",
    [f"{RN}2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml (upgrade_misc)", f"{RN}1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml"],
    require="External replacement (mthree); the port is a rewrite, not a rename.")

add(None, "reference",
    [ref_module("qiskit.result.mitigation")],
    "The `qiskit.result.mitigation` module is removed in 2.0.0. Source: 1.2.0 `result/mitigation/` present; absent at 2.0.0.",
    "See the mitigator entry: use `mthree`.",
    [f"{RN}2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml (upgrade_misc)"],
    require="External replacement (mthree).")

add("class_removal", "reference",
    [ref_module("qiskit.circuit.classicalfunction.ClassicalFunction"),
     ref_module("qiskit.circuit.classicalfunction.classicalfunction.ClassicalFunction"),
     ref_module("qiskit.circuit.classicalfunction.BooleanExpression"),
     ref_module("qiskit.circuit.classicalfunction.boolean_expression.BooleanExpression")],
    "The classical-function compiler is removed in 2.0.0 (the `tweedledum` dependency is dropped): `ClassicalFunction` "
    "and `BooleanExpression`, and the `qiskit.circuit.classicalfunction` package. Source: 1.2.0 package exports both; absent at 2.0.0.",
    "Release note: `PhaseOracleGate` or `BitFlipOracleGate` (both exist at 2.0.0 source, `qiskit.circuit.library`) generate circuits from boolean expressions. `ClassicalFunction.synth()` has no one-to-one replacement.",
    [f"{RN}2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (upgrade_circuits)", f"{RN}2.0/remove_classical_function-7d9057bc5c77d268.yaml",
     "commit b83298bdf (#13815)", "commit d59e0c22c (#13769)"],
    require="Only the boolean-expression route has a named replacement; `ClassicalFunction` synthesis does not.")

add("method_removal", "reference",
    [ref_module("qiskit.circuit.classicalfunction.classical_function")],
    "The decorator `classical_function` is removed in 2.0.0 with the classical-function compiler. Source: 1.2.0 `classicalfunction/__init__.py` defines it; absent at 2.0.0.",
    "Use `PhaseOracleGate(expression)` / `BitFlipOracleGate(expression)` (release note).",
    [f"{RN}2.0/remove_classical_function-7d9057bc5c77d268.yaml (upgrade_circuits)"],
    require="Only a boolean-expression replacement is named; decorator-based synthesis has none.")

add("optional_param_removal", "call",
    ctor(["qiskit.circuit.library.PhaseOracle", "qiskit.circuit.library.phase_oracle.PhaseOracle"]),
    "`PhaseOracle(..., synthesizer=...)` is removed in 2.0.0, and `expression` must be a string (a `ClassicalFunction` is no "
    "longer accepted). Source: 1.2.0 `PhaseOracle(expression, synthesizer=None, var_order=None)`; 2.0.0 "
    "`PhaseOracle(expression, var_order=None)` building `BooleanExpression(expression)`.",
    "Drop `synthesizer=`; pass a string expression. Before: `PhaseOracle(expr, synthesizer=s)`; After: `PhaseOracle(expr)`.",
    [f"{RN}2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (upgrade_circuits)", "source: circuit/library/phase_oracle.py 1.2.0 vs 2.0.0"],
    require=None,
    arg_filters=kw(["synthesizer"]))

add("method_removal", "reference",
    [ref_module("qiskit.circuit.random_circuit"), ref_module("qiskit.circuit.random_clifford_circuit")],
    "`random_circuit` and `random_clifford_circuit` are no longer exported from `qiskit.circuit` (2.0.0). They remain in "
    "`qiskit.circuit.random`. Source: 1.2.0 `circuit/__init__.py` `from .random import random_circuit, random_clifford_circuit`; "
    "2.0.0 removes that line.",
    "Before: `from qiskit.circuit import random_circuit`\nAfter:  `from qiskit.circuit.random import random_circuit` (source: qiskit/circuit/random still exports it).",
    ["source: git diff 1.2.0 2.0.0 -- qiskit/circuit/__init__.py", "source: qiskit/circuit/random 2.0.0"],
    require=None)

add("method_removal", "reference",
    [ref_module("qiskit.circuit.library.standard_gates.mcrx"), ref_module("qiskit.circuit.library.standard_gates.mcry"),
     ref_module("qiskit.circuit.library.standard_gates.mcrz"),
     ref_module("qiskit.circuit.library.standard_gates.multi_control_rotation_gates.mcrx"),
     ref_module("qiskit.circuit.library.standard_gates.multi_control_rotation_gates.mcry"),
     ref_module("qiskit.circuit.library.standard_gates.multi_control_rotation_gates.mcrz")],
    "The module-level functions `mcrx`, `mcry`, `mcrz` (`qiskit.circuit.library.standard_gates`) are removed in 2.0.0 and "
    "the `multi_control_rotation_gates` module with them. Source: 1.2.0 `standard_gates/__init__.py` re-exports them; "
    "2.0.0 defines `mcrx`/`mcry`/`mcrz` as `QuantumCircuit` methods (quantumcircuit.py ~4736-4883) and the module is deleted.",
    "Before: `mcrx(theta, q_controls, q_target)` (a function that takes a circuit as `self`)\n"
    "After:  `qc.mcrx(theta, q_controls, q_target)`.",
    ["source: 1.2.0 standard_gates/multi_control_rotation_gates.py; 2.0.0 qiskit/circuit/quantumcircuit.py"],
    require=None)

add("method_removal", "reference",
    [ref_module("qiskit.assemble"), ref_module("qiskit.compiler.assemble"), ref_module("qiskit.compiler.assembler.assemble"),
     ref_module("qiskit.assembler.assemble_circuits.assemble_circuits"),
     ref_module("qiskit.assembler.assemble_schedules.assemble_schedules"),
     ref_module("qiskit.assembler.disassemble.disassemble")] +
    members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["assemble"]) * 0 +
    members(["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction"], ["assemble"]),
    "`qiskit.assemble` (and `qiskit.compiler.assemble`), the `qiskit.assembler` package (`assemble_circuits`, "
    "`assemble_schedules`, `disassemble`, `RunConfig`) and `Instruction.assemble()` are removed in 2.0.0 (deprecated 1.2). "
    "Source: 1.2.0 exports them; absent at 2.0.0 (AST surface).",
    "No replacement: Qobj is not needed; pass circuits directly to `transpile` and the primitives (release note).",
    [f"{RN}2.0/remove-assemble-2d5d9cea4ca504f5.yaml (upgrade_misc)", "commit 69bb4391b (#13748)"],
    require="No Qiskit 2.0 replacement; the call sites depend on the BackendV1 execution path they were feeding.")

add("method_removal", "reference",
    [ref_module("qiskit.schedule"), ref_module("qiskit.sequence"), ref_module("qiskit.compiler.schedule"),
     ref_module("qiskit.compiler.sequence")],
    "`schedule` and `sequence` (pulse scheduling of circuits, `qiskit` and `qiskit.compiler`) are removed in 2.0.0 "
    "(deprecated 1.3). Source: 1.2.0 exports them; absent at 2.0.0.",
    NO_PULSE_REPL,
    [f"{RN}2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (upgrade)", "commit 9ae0a808b (#13809)"],
    require="Pulse-only; no replacement.")

add(None, "reference",
    [ref_module("qiskit.scheduler"), ref_module("qiskit.compiler.scheduler"), ref_module("qiskit.compiler.sequencer"),
     ref_module("qiskit.compiler.assembler"), ref_module("qiskit.assembler"), ref_module("qiskit.qobj")],
    "Whole packages removed in 2.0.0: `qiskit.scheduler` (ASAP/ALAP scheduling methods and `ScheduleConfig`), "
    "`qiskit.compiler.scheduler`, `qiskit.compiler.sequencer`, `qiskit.compiler.assembler`, `qiskit.assembler` and `qiskit.qobj` "
    "(the Qobj classes, incl. `QasmQobj`, `PulseQobj`). `MeasLevel`/`MeasReturnType` moved to `qiskit.result`. Source: 1.2.0 "
    "packages present; deleted at 2.0.0.",
    "`from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> `from qiskit.result import MeasLevel, MeasReturnType` (release note). "
    "The other packages have no replacement.",
    [f"{RN}2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", f"{RN}2.0/remove-assemble-2d5d9cea4ca504f5.yaml (upgrade_misc)",
     f"{RN}2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_misc)", "commit 9c00a936d (#13793)"],
    require="Qobj/scheduler packages have no replacement; client uses determine the fix.")

add("method_removal", "reference",
    [ref_module("qiskit.utils.deprecate_function"), ref_module("qiskit.utils.deprecate_arguments"),
     ref_module("qiskit.utils.deprecation.deprecate_function"), ref_module("qiskit.utils.deprecation.deprecate_arguments")],
    "The `deprecate_function` and `deprecate_arguments` decorators are removed from `qiskit.utils` in 2.0.0 (deprecated since 0.24). "
    "Source: 1.2.0 `qiskit/utils/deprecation.py` defines them; absent at 2.0.0 (`deprecate_func`, `deprecate_arg` remain).",
    "Before: `@deprecate_function(\"msg\", ...)`\nAfter:  `@deprecate_func(since=..., additional_msg=..., ...)` (release note).",
    [f"{RN}2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (upgrade_misc)", "commit 1ae287bd9 (#13448)"],
    require=None)

add(None, "reference",
    [ref_module("qiskit.utils.multiprocessing"), ref_module("qiskit.circuit.bit"), ref_module("qiskit.circuit.register"),
     ref_module("qiskit.circuit.classicalregister"), ref_module("qiskit.circuit.quantumregister"),
     ref_module("qiskit.circuit.library.standard_gates.multi_control_rotation_gates"),
     ref_module("qiskit.circuit.library.data_preparation.zz_feature_map"),
     ref_module("qiskit.circuit.library.data_preparation.z_feature_map"),
     ref_module("qiskit.synthesis.two_qubit.weyl"), ref_module("qiskit.primitives.base.base_primitive")],
    "Deep module paths removed in 2.0.0 (the names remain importable from their package unless stated): "
    "`qiskit.circuit.bit`, `qiskit.circuit.register`, `qiskit.circuit.classicalregister`, `qiskit.circuit.quantumregister` "
    "(Rust-backed now; `Bit`, `Qubit`, `Clbit`, `Register`, `QuantumRegister`, `ClassicalRegister` still exported from `qiskit.circuit`); "
    "`qiskit.circuit.library.standard_gates.multi_control_rotation_gates`; `qiskit.circuit.library.data_preparation.zz_feature_map` and "
    "`z_feature_map` (renamed private, `ZZFeatureMap`/`ZFeatureMap` still exported from `qiskit.circuit.library`); "
    "`qiskit.synthesis.two_qubit.weyl` (`TwoQubitWeylDecomposition` still exported from `qiskit.synthesis`); "
    "`qiskit.utils.multiprocessing` (`local_hardware_info`, `is_main_process` still exported from `qiskit.utils`); "
    "`qiskit.primitives.base.base_primitive` (renamed to `base_primitive_v1`). Source: 1.2.0 files present; 2.0.0 absent (git diff --diff-filter=D and R).",
    "Import the name from the package instead, e.g. `from qiskit.circuit import QuantumRegister` (source-confirmed exports). "
    "`base_primitive` has no 2.0.0 module of that name; `BaseEstimatorV1` now inherits `BasePrimitiveV1`.",
    ["source: git diff --name-status 1.2.0 2.0.0 -- qiskit (D/R entries)", "source: qiskit/circuit/__init__.py 2.0.0 exports"],
    require=None)

add(None, "environment", None,
    "Platform: 2.0.0 requires a 64-bit platform (Linux i686 and 32-bit Windows wheels are no longer published). "
    "Source: release note 64-bit-only (upgrade); no 32-bit wheels in 2.0.0 release.",
    "Run on 64-bit Python only.",
    [f"{RN}2.0/64-bit-only-4132f330ec7804b3.yaml (upgrade)"],
    require=None)

add(None, "environment", None,
    "Build requirement: building Qiskit from source needs Rust 1.79 or newer (raised from 1.70 in 1.x). Source: "
    "release note bump-msrv; `rust-toolchain.toml` and Cargo.toml at 2.0.0.",
    "Install a Rust toolchain >= 1.79 to build from source.",
    [f"{RN}2.0/bump-msrv-f655886d03b493f2.yaml (upgrade)"],
    require=None)

add(None, "environment", None,
    "Python: the minimum supported version is 3.9 (raised from 3.8 in 1.3, release note py3.9-min-now). "
    "Source: `pyproject.toml` `requires-python = \">=3.9\"` at 2.0.0 (1.2.0: `>=3.8`).",
    "Run on Python 3.9 or newer.",
    [f"{RN}1.3/py3.9-min-now-c9781484a0eb288e.yaml (upgrade)", "source: pyproject.toml 2.0.0 requires-python"],
    require=None)

add(None, "environment", None,
    "Optional dependency: `sympy` and `symengine` are no longer hard requirements in 2.0.0. "
    "`ParameterExpression.sympify()`, `Operator.draw()` (LaTeX), `array_to_latex`, and `qpy.load` of QPY v10-12 payloads now "
    "raise `MissingOptionalLibrary` when `sympy` / `symengine` are missing. Source: release notes qpy-missing-symengine; "
    "2.0.0 `qiskit/circuit/parameterexpression.py` `sympify`.",
    "Install `sympy` (and `symengine` for QPY v10-12 payloads) where these code paths are used.",
    [f"{RN}2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (upgrade_qpy/upgrade_circuits/upgrade_visualization)"],
    require=None)

add(None, "environment", None,
    "Platform/QPY: `qpy.load` of `ScheduleBlock` payloads raises `QpyError` in 2.0.0 (pulse-gate payloads load as opaque custom instructions). "
    "Source: release note remove-pulse-qpy (upgrade_qpy).",
    "Re-generate such payloads on 1.x or drop them.",
    [f"{RN}2.0/remove-pulse-qpy-07a96673c8f10e38.yaml (upgrade_qpy)"],
    require="Payload-dependent; not determinable from client code.")

add("class_removal", "reference",
    [ref_module("qiskit.primitives.base.base_primitive.BasePrimitive")] * 0 +
    [ref_module("qiskit.primitives.base.base_primitive")],
    "placeholder", "", [], "placeholder") if False else None

BCS = [b for b in BCS if b is not None]

for i, b in enumerate(BCS):
    b["Id"] = i
    if b["bc_type"] is None:
        del b["bc_type"]
        b["bc_type"] = None
    else:
        pass

# `?` (uncertain) only for library-specific member names that clients may reach through
# untraced receivers; generic names stay exact (locator-language.md, precision pass).
SPECIFIC = {"calibrations", "has_calibration_for", "add_calibration", "has_calibration", "get_calibration",
            "update_from_instruction_schedule_map", "instruction_schedule_map", "calibration", "c_if",
            "condition_bits", "sort_key", "drive_channel", "measure_channel", "acquire_channel",
            "control_channel", "cls_instances", "cls_prefix", "qbit_argument_conversion",
            "cbit_argument_conversion", "run_experiment", "copy_empty_like", "control_flow_op_nodes"}


def _set_uncertain(targets):
    for t in targets:
        if t.get("member") is not None:
            t["uncertain"] = t["member"] in SPECIFIC
    return targets


for b in BCS:
    if b["Changed_object"].get("targets"):
        _set_uncertain(b["Changed_object"]["targets"])

# Behaviour changes with no signature-level default change are not one of the 16 categories
# (bc-extraction.md: "a changed default inside a function body" is invisible to a signature diff).
NULLIFY_PREFIXES = (
    "The effective default of `idle_wires`",
    "`transpile` now assumes the qubits start",
    "The implicit default `optimization_level`",
    "`QuantumCircuit.measure_active()` names",
    "`DAGCircuit.control_flow_op_nodes()` returns",
)
for b in BCS:
    if b["BC_description"].startswith(NULLIFY_PREFIXES):
        b["bc_type"] = None

ORDER = ["Id", "Reference", "BC_description", "bc_type", "Changed_object", "Adaptation_method", "RequireInfo", "RequireInfoFlag"]
out = {"breaking_changes": [{k: b[k] for k in ORDER} for b in BCS]}
path = sys.argv[1]
with open(path, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
print(len(BCS), "BCs ->", path)

import json, sys
W = sys.argv[1]
REL = "GitHub release notes dwavesystems/dimod 0.8.0"
def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(uncertain)
    return d
BQMS = ["dimod.BinaryQuadraticModel", "dimod.binary_quadratic_model.BinaryQuadraticModel"]
RESP = ["dimod.Response", "dimod.response.Response"]
bcs = []
def add(desc, ref, bc_type, typ, targets, adapt, flag=False, info="", filters=None):
    co = {"type": typ, "targets": targets}
    if filters: co["argFilters"] = filters
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": flag, "RequireInfo": info})

add("0.8.0 removed the dimod.embedding subpackage (chain_breaks, transforms, utils): embed_bqm, embed_ising, embed_qubo, unembed_response, chain_break_frequency, broken_chains, discard, majority_vote, weighted_random, MinimizeEnergy, target_to_source, chain_to_quadratic, edgelist_to_adjacency. dimod/embedding is absent at tag 0.8.4 with no shim; the top-level re-exports in dimod/__init__.py were deleted too.",
    [REL, "commit d67dc8cd Remove embedding subpackage", "git diff 0.7.4 0.8.4 -- dimod/__init__.py"],
    "method_removal", "reference",
    [T("dimod.embedding")] + [T("dimod." + n) for n in ["embed_bqm", "embed_ising", "embed_qubo", "unembed_response", "chain_break_frequency"]],
    "Before: `from dimod import embed_bqm` / `import dimod.embedding` -> After: use the `dwave.embedding` namespace from the dwave-system package (e.g. `from dwave.embedding import embed_bqm`), per the 0.8.0 release note.",
    True, "Release note names dwave.embedding in dwave-system as the new home, but that package is outside the library clone: function signatures and behaviour there were not checked against dimod.embedding.")

add("0.8.0 moved the dimod.io package (bson, coo, json, bqm_json_schema.json) to dimod.serialization (pure rename, commit 1448b2a9). dimod/io is absent at 0.8.4 with no compatibility shim.",
    [REL, "commit 1448b2a9 Move dimod/io namespace under dimod/serialization"],
    "alias_removal", "reference",
    [T("dimod.io")],
    "Before: `from dimod.io import coo` / `import dimod.io.json` -> After: `from dimod.serialization import coo` / `import dimod.serialization.json`.")

add("In the moved json module the constant bqm_json_schema_version was renamed json_schema_version (0.8.0; it now versions both the BQM and sample set schema). bqm_json_schema still exists.",
    ["git diff 0.7.4 0.8.4 -M -- dimod/io/json.py dimod/serialization/json.py"],
    "alias_removal", "reference",
    [T("dimod.io.json.bqm_json_schema_version"), T("dimod.serialization.json.bqm_json_schema_version")],
    "Before: `dimod.io.json.bqm_json_schema_version` -> After: `dimod.serialization.json.json_schema_version`.")

add("0.8.0 removed OrderedBinaryQuadraticModel (commit bbea4365); the name is gone from dimod/__init__.py and dimod.binary_quadratic_model at 0.8.4.",
    [REL, "commit bbea4365 Remove OrderedBQM object"],
    "class_removal", "reference",
    [T("dimod.OrderedBinaryQuadraticModel"), T("dimod.binary_quadratic_model.OrderedBinaryQuadraticModel")],
    "Use dimod.BinaryQuadraticModel instead; no official migration exists.",
    True, "Neither the release note nor the commit states a replacement or whether BinaryQuadraticModel preserves the insertion ordering the removed class guaranteed. The fix depends on how the client used the ordering.")

add("0.8.0 removed BinaryQuadraticModel.to_json, from_json, to_bson and from_bson (commit bebaa830). At 0.7.11 each emitted a DeprecationWarning naming its replacement.",
    ["commit bebaa830 Remove BQM.to_/from_json and .to_/from_bson", "git show bebaa830^:dimod/binary_quadratic_model.py (deprecation messages)"],
    "method_removal", "reference",
    [T(b, m, m in ("to_json", "to_bson")) for b in BQMS for m in ("to_json", "from_json", "to_bson", "from_bson")],
    "Before: `bqm.to_json()` -> After: `json.dumps(bqm.to_serializable())`. Before: `BinaryQuadraticModel.from_json(s)` -> After: `BinaryQuadraticModel.from_serializable(json.loads(s))`. Before: `bqm.to_bson()` -> After: `bson.BSON.encode(bqm.to_serializable(use_bytes=True))`. Before: `BinaryQuadraticModel.from_bson(b)` -> After: `BinaryQuadraticModel.from_serializable(bson.BSON.decode(b))`. to_serializable and from_serializable exist at 0.8.4. Note to_json sorted keys (sort_keys=True); the replacement shown in the deprecation message does not.")

add("0.8.0 removed the deprecated properties Response.samples_matrix (getter and setter) and Response.data_vectors (commit 866537b0). Reference samplers return SampleSet since 0.8.0, which never had these properties.",
    ["commit 866537b0 Remove deprecated functions/methods", "git show 0.7.4:dimod/response.py (deprecation messages)"],
    "field_removal", "reference",
    [T(c, m, True) for c in RESP for m in ("samples_matrix", "data_vectors")],
    "Before: `response.samples_matrix` -> After: `response.record.sample`. Before: `response.data_vectors` -> After: `{f: response.record[f] for f in response.record.dtype.fields if f != 'sample'}` (the old implementation; record is available on Response and SampleSet). Before: `response.samples_matrix = m` -> After: `response.record.sample[:] = m`.")

add("0.8.0 removed the deprecated testing helper assert_response_correct_energy (commit 866537b0); it was a wrapper around assert_response_energies.",
    ["commit 866537b0 Remove deprecated functions/methods", "git show 0.7.4:dimod/testing/asserts.py"],
    "method_removal", "reference",
    [T("dimod.testing.assert_response_correct_energy"), T("dimod.testing.asserts.assert_response_correct_energy")],
    "Before: `assert_response_correct_energy(response, bqm)` -> After: `assert_response_energies(response, bqm)`; the function exists at 0.8.4 with signature (response, bqm, precision=7).")

add("Top-level names that 0.7.4 exported through the star import of dimod.response (the module had no __all__) are no longer exported: dimod.SampleView, dimod.SampleItemsView, dimod.SampleValuesView and dimod.data_struct_array. At 0.8.4 dimod.response has __all__ = ['Response']. SampleItemsView and SampleValuesView no longer exist anywhere (views.py has IndexItemsView and IndexValuesView); dimod.response.SampleView and dimod.response.data_struct_array are still importable.",
    ["git diff 0.7.4 0.8.4 -- dimod/__init__.py dimod/response.py", "commit 4e706c8c, release 0.8.0 (views refactor, undocumented)"],
    "alias_removal", "reference",
    [T("dimod.SampleView"), T("dimod.SampleItemsView"), T("dimod.SampleValuesView"), T("dimod.data_struct_array"),
     T("dimod.response.SampleItemsView"), T("dimod.response.SampleValuesView")],
    "Before: `dimod.data_struct_array(...)` -> After: `dimod.response.data_struct_array(...)`. Before: `dimod.SampleView` -> After: `dimod.views.SampleView` (but see the constructor change). SampleItemsView / SampleValuesView: use `dimod.views.IndexItemsView` / `IndexValuesView` or avoid them; they are internal helper views and no migration is documented.",
    True, "No upstream document describes this change; it was derived from the source diff. Replacement for SampleItemsView/SampleValuesView is not backed by a guide.")

add("The SampleView constructor changed from SampleView(idx, response) to SampleView(variables, data) when it moved to dimod.views (it now derives from IndexView). Code that builds SampleView objects by hand breaks.",
    ["git show 0.7.4:dimod/response.py (class SampleView)", "git show 0.8.4:dimod/views.py (IndexView, SampleView)", "commit 4e706c8c"],
    None, "call",
    [T("dimod.response.SampleView"), T("dimod.views.SampleView")],
    "Before: `SampleView(row_idx, response)` -> After: `SampleView(response.variables, response.record.sample[row_idx, :])`, derived from the SampleSet.data implementation at 0.8.4.")

add("BinaryQuadraticModel.linear, .quadratic and .adj are no longer plain dicts (0.8.0, 'change the way the BinaryQuadraticModel stores the biases'). At 0.8.4 they are LinearView and QuadraticView (MutableMapping) and AdjacencyView (read-only Mapping whose NeighbourView allows item assignment); at 0.7.4 they were dicts. Code relying on dict-only behaviour (json.dumps, isinstance(x, dict), dict-only methods, deleting from adj) fails or differs. 0.8.2 made to_ising/to_qubo return dicts again, but the attributes stay views.",
    [REL, "commit 60a859ba Store BQM biases in a single data structure", "git show 0.8.4:dimod/views.py", "git show 0.8.4:dimod/binary_quadratic_model.py (__init__)"],
    "attribute_type_change", "read",
    [T(b, m) for b in BQMS for m in ("linear", "quadratic", "adj")],
    "Before: `json.dumps(bqm.linear)` / `isinstance(bqm.linear, dict)` -> After: `dict(bqm.linear)` (copy into a dict) wherever a real dict is needed. Read and item assignment work unchanged for linear and quadratic.",
    False, "")

add("Reference samplers and composites (ExactSolver, RandomSampler, SimulatedAnnealingSampler, SpinReversalTransformComposite, StructureComposite) return a SampleSet instead of a Response since 0.8.0 (release note: 'Updated reference samples and composites to use SampleSet'). Response is now a deprecated subclass of SampleSet that warns on construction and is slated for removal in 0.9.0. Code that checks isinstance(x, dimod.Response) or uses Response-only members on these results breaks (SampleSet has `variables` rather than variable_labels / label_to_idx; see the related BC). The result of SampleSet.data()/samples() now yields plain dicts for samples by default (sample_dict_cast defaults to True in code) instead of SampleView objects.",
    [REL, "git diff 0.7.4 0.8.4 -- dimod/reference", "git show 0.8.4:dimod/response.py", "git show 0.8.4:dimod/sampleset.py (data)"],
    None, "call",
    [T(c, m) for c in ("dimod.ExactSolver", "dimod.RandomSampler", "dimod.SimulatedAnnealingSampler", "dimod.SpinReversalTransformComposite", "dimod.StructureComposite") for m in ("sample", "sample_ising", "sample_qubo")]
    + [T("dimod.reference.samplers.exact_solver.ExactSolver", "sample"), T("dimod.reference.samplers.random_sampler.RandomSampler", "sample"),
       T("dimod.reference.samplers.simulated_annealing.SimulatedAnnealingSampler", "sample")],
    "Before: `isinstance(r, dimod.Response)`, `dimod.Response.from_samples(samples, {'energy': e}, {}, vartype)` -> After: `isinstance(r, dimod.SampleSet)`, `dimod.SampleSet.from_samples(samples, vartype, energy)`; signature (samples_like, vartype, energy, info=None, ...) read from sampleset.py at 0.8.4, vartype and energy are positional and the vectors dict is replaced by keyword arguments.",
    False, "")

add("Sampler results at 0.8.x are SampleSet objects, which have no `variable_labels` or `label_to_idx` (only the deprecated Response subclass keeps them, as aliases of `variables`). Client code reading them from a reference sampler's result therefore breaks. SampleSet exposes `variables` (a Variables view; label_to_idx is variables.index).",
    ["git show 0.8.4:dimod/response.py (variable_labels, label_to_idx)", "git show 0.8.4:dimod/sampleset.py", "commit 4e706c8c"],
    None, "reference",
    [T(c, m, True) for c in RESP for m in ("variable_labels", "label_to_idx")],
    "Before: `r.variable_labels` -> After: `r.variables`. Before: `r.label_to_idx[v]` -> After: `r.variables.index[v]` (as used by dimod's own spin_transform change).",
    False, "")

json.dump({"breaking_changes": bcs}, open(W + "/bc_final_list.json", "w"), indent=2)

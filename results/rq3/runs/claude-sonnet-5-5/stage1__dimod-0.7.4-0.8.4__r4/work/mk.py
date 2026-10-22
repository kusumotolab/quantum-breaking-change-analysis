import json
def T(fqn,member=None,u=False):
    d={"fqn":fqn,"member":member}
    if member: d["uncertain"]=bool(u)
    return d
BQMS=["dimod.BinaryQuadraticModel","dimod.binary_quadratic_model.BinaryQuadraticModel","dimod.BQM","dimod.binary_quadratic_model.BQM"]
RESP=["dimod.Response","dimod.response.Response"]
bcs=[]
def add(desc,ref,bt,typ,targets,adapt,flag=False,info="",extra=None):
    co={"type":typ}
    if targets: co["targets"]=targets
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag})
add("Between 0.7.4 and 0.8.4 the dimod.embedding subpackage (chain_breaks: broken_chains, discard, majority_vote, weighted_random, MinimizeEnergy; transforms: embed_bqm, embed_ising, embed_qubo, unembed_response; utils: target_to_source, chain_to_quadratic, chain_break_frequency, edgelist_to_adjacency) was removed, and the top-level re-exports dimod.embed_bqm, embed_ising, embed_qubo, chain_break_frequency, unembed_response no longer exist. dimod/embedding does not exist at tag 0.8.4 and docs/reference/embedding.rst was deleted.",
 ["commit d67dc8cd Remove embedding subpackage","PR #337 (dwavesystems/dimod): 'This package has been moved into the dwave.embedding namespace in dwave-system; see dwave-system PR #134'","git diff 0.7.4 0.8.4 -- dimod/embedding dimod/__init__.py"],
 "method_removal","reference",[T("dimod.embedding")]+[T("dimod."+n) for n in ["embed_bqm","embed_ising","embed_qubo","chain_break_frequency","unembed_response"]],
 "Before: from dimod.embedding import embed_bqm, unembed_response / dimod.embed_bqm(...)  After (per PR #337): the code now lives in the dwave-system package: from dwave.embedding import embed_bqm, unembed_response (add dwave-system as a dependency).",
 True,"PR #337 only states the package moved to dwave.embedding in dwave-system; signatures and behaviour of the dwave-system versions were not read here, and the dwave-system version to depend on is not established.")
add("The dimod.io package was renamed dimod.serialization (to avoid clashing with the builtin io). dimod/io does not exist at 0.8.4; modules io.bson, io.coo, io.json now live at serialization.bson, serialization.coo, serialization.json with the same public functions (bqm_bson_encoder, bqm_bson_decoder, dump, dumps, load, loads, DimodEncoder, bqm_decode_hook). In json, the module constant bqm_json_schema_version was renamed json_schema_version.",
 ["commit 1448b2a9 Move dimod/io namespace under dimod/serialization","git diff -M 0.7.4 0.8.4 -- dimod/io dimod/serialization"],
 "alias_removal","reference",[T("dimod.io")],
 "Before: import dimod.io.coo as coo; from dimod.io.json import DimodEncoder; dimod.io.json.bqm_json_schema_version  After: import dimod.serialization.coo as coo; from dimod.serialization.json import DimodEncoder; dimod.serialization.json.json_schema_version")
add("BinaryQuadraticModel.to_json, from_json, to_bson and from_bson (deprecated in 0.7.x) were removed between 0.7.4 and 0.8.4; they are absent from the class at 0.8.4.",
 ["commit bebaa830 Remove BQM.to_/from_json and .to_/from_bson","PR #340","0.7.4 dimod/binary_quadratic_model.py deprecation warnings (lines ~1679-1760)"],
 "method_removal","reference",[T(c,m,u) for c in BQMS[:3] for m,u in [("to_json",False),("from_json",False),("to_bson",True),("from_bson",True)]],
 "Before: s = bqm.to_json(); bqm = BinaryQuadraticModel.from_json(s); b = bqm.to_bson(); BinaryQuadraticModel.from_bson(b)  After (from the 0.7.4 deprecation messages): s = json.dumps(bqm.to_serializable()); bqm = BinaryQuadraticModel.from_serializable(json.loads(s)); b = bson.BSON.encode(bqm.to_serializable(use_bytes=True)); bqm = BinaryQuadraticModel.from_serializable(bson.BSON.decode(b)).")
add("OrderedBinaryQuadraticModel (and its top-level dimod.OrderedBinaryQuadraticModel export) was removed; the class does not exist at 0.8.4.",
 ["commit bbea4365 Remove OrderedBQM object","git diff 0.7.4 0.8.4 -- dimod/binary_quadratic_model.py"],
 "class_removal","reference",[T("dimod.OrderedBinaryQuadraticModel"),T("dimod.binary_quadratic_model.OrderedBinaryQuadraticModel")],
 "No official replacement was found in the commit, PR or tests.",True,"The commit message carries no migration. The old class kept linear/quadratic in OrderedDict; the fix depends on how the client used the ordering (e.g. pass variable_order= to to_numpy_vectors, or use BinaryQuadraticModel).")
add("Response.samples_matrix (getter and setter) and Response.data_vectors, deprecated properties, were removed (commit 866537b0). Response now subclasses SampleSet and neither name exists at 0.8.4.",
 ["commit 866537b0 Remove deprecated functions/methods","0.7.4 dimod/response.py deprecation messages"],
 "field_removal","reference",[T(c,m,True) for c in RESP for m in ["samples_matrix","data_vectors"]],
 "Before: response.samples_matrix / response.data_vectors  After (from the 0.7.4 deprecation text): response.record.sample for samples_matrix; response.record (fields other than 'sample') for data_vectors, e.g. {f: response.record[f] for f in response.record.dtype.fields if f != 'sample'}.")
add("dimod.Response is deprecated: it is now a thin subclass of dimod.SampleSet and its constructor emits a DeprecationWarning on every construction. Its __init__ went from (record, labels, info, vartype) to (*args, **kwargs) forwarded to SampleSet.__init__(record, variables, info, vartype), so passing labels= by keyword now raises TypeError.",
 ["commit afbacd03 Add deprecation warning to Response","git show 0.8.4:dimod/response.py","git show 0.8.4:dimod/sampleset.py (SampleSet.__init__)"],
 None,"call",[T(c,"__init__") for c in RESP],
 "Before: dimod.Response(record, labels, info, vartype)  After: dimod.SampleSet(record, variables, info, vartype) (rename a labels= keyword to variables=). Response.from_samples(samples_like, vectors, info, vartype) still exists; SampleSet.from_samples(samples_like, vartype, energy, info=None, ...) has a different signature.")
add("Samplers and composites shipped with dimod (ExactSolver, RandomSampler, SimulatedAnnealingSampler, SpinReversalTransformComposite, Structured/Sampler defaults) now return dimod.SampleSet rather than dimod.Response. SampleSet lacks Response.variable_labels and Response.label_to_idx (replaced by SampleSet.variables), and results are no longer instances of Response.",
 ["git diff 0.7.4 0.8.4 -- dimod/reference dimod/core","spin_transform.py diff: flipped_response.label_to_idx[v] for v in flipped_response.variable_labels -> flipped_response.variables.index[v] for v in flipped_response.variables","git show 0.8.4:dimod/sampleset.py (no variable_labels/label_to_idx)"],
 None,"reference",[T(c,m,True) for c in RESP for m in ["variable_labels","label_to_idx"]],
 "Before: response.variable_labels; response.label_to_idx[v]  After: response.variables; response.variables.index[v]. isinstance(x, dimod.Response) -> isinstance(x, dimod.SampleSet).")
add("dimod.response.SampleItemsView and SampleValuesView were removed and the names SampleView/SampleItemsView/SampleValuesView are no longer exported at dimod top level (dimod.response.__all__ is now ['Response']). dimod.response still binds SampleView only because it imports it from dimod.sampleset; it is now dimod.views.SampleView.",
 ["git diff 0.7.4 0.8.4 -- dimod/response.py dimod/views.py","dimod/__init__.py at both tags"],
 "class_removal","reference",[T("dimod.SampleView"),T("dimod.SampleItemsView"),T("dimod.SampleValuesView"),T("dimod.response.SampleItemsView"),T("dimod.response.SampleValuesView")],
 "SampleView lives at dimod.views.SampleView; the items/values views became dimod.views.IndexItemsView / IndexValuesView (internal helpers returned by SampleView.items()/values()). Clients should not instantiate them; use sample.items() / sample.values().")
add("SampleView constructor changed from (idx, response) to (variables, data): the view is now built over a Variables object and a data row, not a Response index.",
 ["git show 0.7.4:dimod/response.py (class SampleView)","git show 0.8.4:dimod/views.py (IndexView, SampleView)"],
 None,"call",[T("dimod.response.SampleView","__init__"),T("dimod.sampleset.SampleView","__init__")],
 "Before: SampleView(idx, response)  After: SampleView(variables, data) e.g. SampleView(sampleset.variables, sampleset.record.sample[idx, :]) (as in SampleSet.data).")
add("dimod.testing.assert_response_correct_energy (deprecated wrapper) was removed.",
 ["commit 866537b0 Remove deprecated functions/methods","0.7.4 dimod/testing/asserts.py"],
 "method_removal","reference",[T("dimod.testing.assert_response_correct_energy"),T("dimod.testing.asserts.assert_response_correct_energy")],
 "Before: assert_response_correct_energy(response, bqm)  After: dimod.testing.assert_response_energies(response, bqm) (exists at 0.8.4 with signature (response, bqm, precision=7)).")
add("BinaryQuadraticModel.to_numpy_vectors defaults changed: dtype None -> np.float and index_dtype None -> np.int64. Previously dtype None let numpy infer from the biases; now results are float arrays and the offset is returned as a numpy scalar of that dtype (ldata.dtype.type(offset)) rather than the python value.",
 ["git diff 0.7.4 0.8.4 -- dimod/binary_quadratic_model.py (to_numpy_vectors)"],
 "default_value_change","call",[T(c,"to_numpy_vectors") for c in BQMS[:3]],
 "Pass dtype=/index_dtype= explicitly when the previous inferred dtype matters, e.g. bqm.to_numpy_vectors(dtype=None, index_dtype=None).",
 False,"")
add("BinaryQuadraticModel.linear, .quadratic and .adj are no longer plain dict/OrderedDict objects: they are LinearView, QuadraticView and AdjacencyView (collections.abc.MutableMapping / Mapping, in dimod/views.py) backed by internal storage. Code relying on dict-specific behaviour (isinstance dict, json.dumps, copy semantics, dict-only methods) changes behaviour.",
 ["git diff 0.7.4 0.8.4 -- dimod/binary_quadratic_model.py (__init__)","git show 0.8.4:dimod/views.py"],
 "attribute_type_change","read",[T(c,m) for c in BQMS[:3] for m in ["linear","quadratic","adj"]],
 "Wrap in dict(...) where a real dict is needed: dict(bqm.linear), dict(bqm.quadratic). Mutation through the views still works.")
add("The serialized BQM bson layout changed: to_serializable(use_bytes=True) now records 'index_dtype' (uint16 or uint32) and from_serializable/bqm_bson_decoder reads doc['index_dtype'] unconditionally, so documents produced by 0.7.x (no index_dtype key, always uint16) fail to decode with KeyError.",
 ["commit 26e66859 Fix complete indexing in bson serialization and remove <= 2^16 variable restriction","git diff -M 0.7.4 0.8.4 -- dimod/io/bson.py dimod/serialization/bson.py"],
 None,"call",[T(c,"from_serializable") for c in BQMS[:3]],
 "No migration is provided; re-serialize stored 0.7.x bson documents before upgrading, or add the 'index_dtype' key ('<u2') to old docs.",
 True,"Only affects previously stored bytes-format documents; whether a client stores any is not knowable from the library.")
add("Environment: dimod 0.8.4 evaluates np.float as a default argument value at import time (to_numpy_vectors, energies), so importing dimod needs a numpy in which np.float still exists (removed from numpy in 1.24; deprecated since 1.20). Not locatable.",
 ["git show 0.8.4:dimod/binary_quadratic_model.py (def to_numpy_vectors / energies)","import of dimod 0.8.4 under a current numpy fails with the np.float deprecation AttributeError message (observed locally)"],
 None,"environment",None,"Pin numpy<1.24 in the environment that runs dimod 0.8.4.",False,"")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)

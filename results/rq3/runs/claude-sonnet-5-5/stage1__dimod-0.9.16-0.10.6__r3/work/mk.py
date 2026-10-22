import json
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=unc
    return d
bcs=[]
def add(desc,ref,bt,typ,targets,adapt,flag,req,filt=None):
    co={"type":typ}
    if targets: co["targets"]=targets
    if filt: co["argFilters"]=filt
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bt,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":req})
add("0.10.0.dev3 dropped AdjArrayBQM and AdjMapBQM. At 0.9.16 dimod/bqm/adjarraybqm.pyx and adjmapbqm.pyx exist and dimod.bqm/dimod export both classes; at 0.10.6 the files are deleted and dimod/bqm/__init__.py exports only AdjVectorBQM, as_bqm and AdjDictBQM. Importing or using either name now fails.",
 ["GitHub release 0.10.0.dev3 ('Drop AdjMapBQM and AdjArrayBQM #788')","git diff 0.9.16 0.10.6 -- dimod/bqm/ (D adjarraybqm.pyx/.pxd, adjmapbqm.pyx/.pxd)"],
 "class_removal","reference",
 [T(f"{m}.{c}") for c in("AdjArrayBQM","AdjMapBQM") for m in("dimod","dimod.bqm")]+[T("dimod.bqm.adjarraybqm"),T("dimod.bqm.adjmapbqm")],
 "No upstream migration is stated. Source shows the remaining BQM types are dimod.BinaryQuadraticModel (the new C++-backed class; dtype float32/float64/object), AdjVectorBQM and AdjDictBQM (both deprecated in 0.10.0.dev8). Before: `bqm = dimod.AdjMapBQM(...)`; After (client must choose): `bqm = dimod.BinaryQuadraticModel(..., dtype=np.float64)`.",
 True,"The release note only says the classes were dropped; no official replacement is documented. Which replacement fits depends on how the client used the class.")
add("The legacy dimod.binary_quadratic_model.BinaryQuadraticModel was removed (dev6, #847, commit dd3cbfa0) and replaced by the reimplemented dimod.binary.BinaryQuadraticModel. The new class has no `to_serializable` / `from_serializable` methods (present at 0.9.16, absent at 0.10.6 in dimod/binary/binary_quadratic_model.py; `BinaryQuadraticModel.copy` also gained a `deep` parameter). The module dimod.binary_quadratic_model remains only as a compatibility namespace re-exporting BinaryQuadraticModel and BQM. Note dimod/serialization/json.py at 0.10.6 still calls BinaryQuadraticModel.from_serializable / obj.to_serializable for BQMs, so DimodEncoder/DimodDecoder with BQMs is also affected.",
 ["GitHub release 0.10.0.dev6 (#847)","commit dd3cbfa0 Remove dimod.binary_quadratic_model.BinaryQuadraticModel","git grep to_serializable 0.10.6 -- dimod/binary (no definition)"],
 "method_removal","reference",
 [T(f"{m}.BinaryQuadraticModel",k) for m in("dimod","dimod.binary","dimod.binary_quadratic_model","dimod.binary.binary_quadratic_model") for k in("to_serializable","from_serializable")]+[T("dimod.BQM",k) for k in("to_serializable","from_serializable")],
 "No upstream migration is documented. The new class has `to_file()`/`from_file()` (dimod/binary/binary_quadratic_model.py) but the sources do not state that these replace the serializable form, and their output differs (bytes file object vs JSON-able dict).",
 True,"No official replacement for BinaryQuadraticModel.to_serializable/from_serializable is documented; to_file/from_file exist but equivalence is not confirmed.")
add("The `dimod.meta` module was removed in 0.10.x (commit 8b396a85; reno note remove-dimod-meta, release 0.10.5). Its contents `SamplerABCMeta` and `samplemixinmethod` now live in `dimod.core.sampler` (confirmed present at 0.10.6; dimod/meta.py absent).",
 ["releasenotes/notes/remove-dimod-meta-610179e374ab9058.yaml (upgrade)","GitHub release 0.10.5","commit 8b396a85"],
 "alias_removal","reference",
 [T("dimod.meta"),T("dimod.meta.SamplerABCMeta"),T("dimod.meta.samplemixinmethod")],
 "Before: `from dimod.meta import SamplerABCMeta, samplemixinmethod` -> After: `from dimod.core.sampler import SamplerABCMeta, samplemixinmethod`.",
 False,"")
add("0.10.0.dev8 removed `dimod.utils.LockableDict` and `dimod.decorators.lockable_method` (the notes' `dimod.utils` is `dimod.utilities` in the source). At 0.9.16 `LockableDict` is defined in dimod/utilities.py and `lockable_method` in dimod/decorators.py (listed in decorators.__all__); at 0.10.6 neither exists anywhere in dimod/.",
 ["releasenotes/notes/deprecate-writeable-848e70cddeb43d67.yaml (upgrade)","GitHub release 0.10.0.dev8","commit 9fd86aad"],
 "class_removal","reference",
 [T("dimod.utilities.LockableDict"),T("dimod.utilities.lockable_method"),T("dimod.decorators.lockable_method"),T("dimod.lockable_method")],
 "No migration is documented; the locking functionality was removed outright. Remove use of LockableDict / @lockable_method, or implement a local equivalent in the client.",
 True,"Upstream gives no replacement; the fix depends on how the client used locking.")
add("`SampleSet.is_writeable` is deprecated in 0.10.0.dev8 and now always returns True (emits a DeprecationWarning); the setter raises ValueError when set to False (dimod/sampleset.py 0.10.6 lines ~891-899, versus a working lock at 0.9.16). `SampleSet.info` is no longer a LockableDict. The 0.9.x `Variables.is_writeable` property (already deprecated) was removed with Variables relabel/index compat code (see the Variables BC).",
 ["releasenotes/notes/deprecate-writeable-848e70cddeb43d67.yaml (upgrade, deprecations)","git show 0.10.6:dimod/sampleset.py"],
 "field_removal","write",
 [T("dimod.sampleset.SampleSet","is_writeable",True),T("dimod.SampleSet","is_writeable",True)],
 "Before: `sampleset.is_writeable = False` -> After: remove it; samples are always writeable. Reading `sampleset.is_writeable` now warns and returns True.",
 False,"")
add("`dimod.variables.Variables` (0.9.16: pure Python) lost its deprecated compatibility API, commit 429609f5 'Remove deprecated features from Variables', verified in range: `Variables.relabel(...)` (deprecated; told users to use `._relabel()`), `Variables.is_writeable`, and treating `Variables.index` as a mapping (`variables.index[v]`). At 0.10.6 Variables derives from cyVariables, whose `index` is a method (`index(v, permissive=False)`) and which has no `relabel` or `is_writeable`.",
 ["commit 429609f5","git show 0.9.16:dimod/variables.py (relabel at line 277; is_writeable at 186)","git grep 'def relabel' 0.10.6 -- dimod/variables.py dimod/cyvariables.pyx (none)"],
 "method_removal","reference",
 [T("dimod.variables.Variables","relabel",True),T("dimod.variables.Variables","is_writeable",True)],
 "Before: `bqm.variables.relabel(mapping)` -> After: `bqm.relabel_variables(mapping)` on the owning object (the 0.9.16 deprecation message says users should treat Variables as static; the specific replacement for each owner is not stated upstream). Before: `variables.index[v]` -> After: `variables.index(v)` (from the 0.9.16 deprecation message).",
 False,"")
add("`dimod.vartypes.ExtendedVartype` is now a deprecated alias of `Vartype` (0.10.0.dev7). At 0.9.16 `ExtendedVartype` was a separate enum with a single member `DISCRETE = int`; at 0.10.6 `ExtendedVartype = Vartype`, `Vartype.DISCRETE` is an alias of `Vartype.INTEGER` (value an `Integers` container) and `dimod.DISCRETE` is `Vartype.DISCRETE`. Code that checks `isinstance(x, ExtendedVartype)`, compares against `ExtendedVartype.DISCRETE`, or relies on `DISCRETE.value is int` changes behaviour. The note also says `ExtendedVartypeLike` was removed from dimod.vartypes and dimod.typing, but it is not present in either module at 0.9.16, so that part is not confirmed and no pattern is emitted for it.",
 ["GitHub release 0.10.0.dev7 (Upgrade Notes)","git show 0.9.16:dimod/vartypes.py","git show 0.10.6:dimod/vartypes.py"],
 None,"reference",
 [T("dimod.vartypes.ExtendedVartype"),T("dimod.ExtendedVartype"),T("dimod.vartypes.DISCRETE"),T("dimod.DISCRETE")],
 "Not documented upstream beyond the alias. Likely After: use `Vartype` / `Vartype.INTEGER` (DISCRETE is its alias), but the note does not give a mapping for DISCRETE-valued code.",
 True,"The sources do not specify how code that relied on the old ExtendedVartype.DISCRETE (value `int`) should change. ExtendedVartypeLike removal could not be confirmed at 0.9.16.")
add("`gnp_random_bqm` default `cls` changed from `AdjVectorBQM` (0.9.16) to `BinaryQuadraticModel` (0.10.6): calls that omit `cls` now return a different type (dimod/generators/random.py).",
 ["git diff 0.9.16 0.10.6 -- dimod/generators/random.py","GitHub release 0.10.0.dev5/dev8 (AdjVectorBQM deprecation)"],
 "default_value_change","call",
 [T("dimod.generators.random.gnp_random_bqm"),T("dimod.generators.gnp_random_bqm")],
 "Before: `dimod.generators.gnp_random_bqm(n, p, vartype)` returns an AdjVectorBQM -> After: returns BinaryQuadraticModel; to keep the old type pass `cls=dimod.AdjVectorBQM` (deprecated, removal planned for 0.11.0).",
 False,"",{"omits":[{"name":"cls","position":3}]})
add("`from_networkx_graph` default `cls` changed from `AdjDictBQM` (0.9.16) to `None` and a `dtype=object` parameter was added: calls omitting `cls` now return a `BinaryQuadraticModel` with object dtype; passing `cls` emits a DeprecationWarning ('cls keyword argument is deprecated as of 0.10.0', dimod/converters.py).",
 ["git diff 0.9.16 0.10.6 -- dimod/converters.py"],
 "default_value_change","call",
 [T("dimod.converters.from_networkx_graph"),T("dimod.from_networkx_graph")],
 "Before: `from_networkx_graph(G)` returned AdjDictBQM -> After: returns BinaryQuadraticModel(dtype=object); pass `dtype=` to choose another dtype instead of `cls`.",
 False,"",{"omits":[{"name":"cls","position":4}]})
add("`FixedVariableComposite.__init__` first parameter renamed from `child_sampler` to `child` (dimod/reference/composites/fixedvariable.py; at 0.10.6 the class subclasses dwave.preprocessing.FixedVariableComposite). Callers passing `child_sampler=` as a keyword fail with TypeError. Positional calls are unaffected.",
 ["git diff 0.9.16 0.10.6 -- dimod/reference/composites/fixedvariable.py"],
 "required_param_removal","call",
 [T("dimod.reference.composites.fixedvariable.FixedVariableComposite"),T("dimod.reference.composites.FixedVariableComposite"),T("dimod.reference.FixedVariableComposite"),T("dimod.FixedVariableComposite")],
 "Before: `FixedVariableComposite(child_sampler=sampler)` -> After: `FixedVariableComposite(child=sampler)` or pass positionally.",
 False,"",{"keywords":["child_sampler"]})
add("`resolve_label_conflict(mapping, old_labels=None, new_labels=None)` gained a required second parameter: 0.10.6 signature is `resolve_label_conflict(mapping, existing, old_labels=None, new_labels=None)` (`existing`: set-like of existing labels). Old positional calls passing `old_labels` second now bind it to `existing`; calls with only `mapping` raise TypeError.",
 ["git diff 0.9.16 0.10.6 -- dimod/utilities.py (lines 290-382)"],
 "required_param_addition","call",
 [T("dimod.utilities.resolve_label_conflict")],
 "Before: `resolve_label_conflict(mapping, old_labels, new_labels)` -> After: `resolve_label_conflict(mapping, existing, old_labels, new_labels)` where `existing` is the set of labels currently in use (internal caller passes `existing` from the Variables being relabelled).",
 False,"")
add("Six composites moved to dwave-preprocessing (0.10.0rc1): ClipComposite, ConnectedComponentsComposite, FixedVariableComposite, RoofDualityComposite, ScaleComposite, SpinReversalTransformComposite. At 0.10.6 the dimod classes are thin subclasses of the dwave.preprocessing classes (via DeprecatedToPreprocessing) and emit a DeprecationWarning on construction, to be removed in 0.11.0; using them requires dwave-preprocessing to be installed. Names remain importable.",
 ["releasenotes/notes/move-preprocessing-composites-32800c78827f40c9.yaml (deprecations)","GitHub release 0.10.0rc1","git show 0.10.6:dimod/reference/composites/_preprocessing.py"],
 None,"reference",
 [T(f"dimod.reference.composites.{c}") for c in("ClipComposite","ConnectedComponentsComposite","FixedVariableComposite","RoofDualityComposite","ScaleComposite","SpinReversalTransformComposite")]+[T(f"dimod.{c}") for c in("ClipComposite","ConnectedComponentsComposite","FixedVariableComposite","RoofDualityComposite","ScaleComposite","SpinReversalTransformComposite")],
 "Before: `from dimod import ScaleComposite` -> After: `from dwave.preprocessing import ScaleComposite` (the warning text names this import form).",
 False,"")
add("dwave-preprocessing became a full (required) dependency of dimod (0.10.5; 0.9.16 already backported it) and the `preprocessing` extra (`pip install dimod[preprocessing]`, introduced in 0.10.0rc1) was removed, so `dimod[preprocessing]` in client requirements is no longer a defined extra.",
 ["releasenotes/notes/preprocessing-extras-install-7f0cbed8a24c195e.yaml","releasenotes/notes/preprocessing-full-dependency-2a62f62e36d5ace6.yaml","git diff 0.9.16 0.10.6 -- requirements.txt (dwave-preprocessing 0.2.0 -> 0.3.0)"],
 None,"environment",None,
 "Replace `dimod[preprocessing]` with `dimod` in dependency declarations; dwave-preprocessing is installed automatically.",
 False,"")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)

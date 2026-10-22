"""Write bc_candidate_list.json: the mined list before refinement.

The confirmed BCs are copied from bc_final_list.json. Candidates that the
source checks did not confirm as breaking for 0.9.16 -> 0.10.6 are kept here
with their reason, so the drop decisions can be audited. They are not in the
final list and produce no patterns.

Usage: make_candidates.py <bc_final_list.json> <out.json>
"""
import json
import sys

final_path, out_path = sys.argv[1], sys.argv[2]
final = json.load(open(final_path))["breaking_changes"]

DROPPED = [
    ("AdjVectorBQM and AdjDictBQM are deprecated, not removed.",
     "Still present at 0.10.6 (bqm/adjdictbqm.py has DeprecationWarning; adjvectorbqm.pyx present; both exported). Removal is scheduled for 0.11.0 per releasenotes/notes/deprecate-adjvector-adjdict-6363b61fc68a2725.yaml. Pure deprecation, so not a break in this range."),
    ("ExtendedVartypeLike and dimod.typing were removed.",
     "Neither exists at 0.9.16 (no ExtendedVartypeLike match at the old tag; dimod/typing.py absent). Not a change relative to the old version."),
    ("symbolic() context and symbolic BQM arithmetic.",
     "Added and removed inside 0.9.16..0.10.6 (commits 57468839, 076092b1). At 0.9.16 there is no 'symbolic' name and no BQM arithmetic dunder, so the net change for this client is nil."),
    ("QuadraticModel, ConstrainedQuadraticModel and the QuadraticModel.objective notes.",
     "New classes in this range; QuadraticModel does not exist at 0.9.16, so the upgrade notes describe additions, not breaks for a 0.9.16 client."),
    ("Top-level dimod.fix_variables binding.",
     "At 0.9.16 the top-level name is roof_duality.fix_variables only when the compiled _fix_variables extension imports; otherwise higherordercomposites.fix_variables(poly, fixed_variables) is bound. Standard builds give fix_variables(bqm, sampling_mode=True) at both tags (roof_duality/fix_variables.py:19 and :20). Environment-dependent; not counted."),
    ("dimod/bqm/make.py removed.",
     "Build helper that generates shapeable BQM sources from shapeablebqm.pyx.src. Not client API."),
    ("Initialized.parse_initial_states and as_samples copy/mutation fixes (issue #861, PRs #965).",
     "Bug fixes: the library stops mutating caller data and honours copy. No client evidence of reliance on mutation. Not counted; noted in the summary."),
    ("SampleSet / BQM energies accept a superset of variables.",
     "Relaxation: previously an error for some dtypes, now accepted. Not breaking."),
    ("Spin, Binary and Integer labels are optional.",
     "Relaxation (unique_variable_label_feature note). Not breaking."),
    ("Optional parameters added (copy(deep), from_networkx_graph(dtype), DQM offset arguments, parse_initial_states(copy_always), VariablesSection **kwargs).",
     "Additive keyword/optional arguments found in the AST comparison. Existing calls still bind."),
    ("Deprecated numpy aliases (np.int, np.float, np.complex) replaced internally.",
     "Library-internal fix (numpy-dtype-deprecation note). No client-facing signature change."),
    ("cimport of cyBQM / cyQM fused types.",
     "Cython compile-time surface, out of Python scope (references/bc-extraction.md: compiled internals are ignored)."),
    ("DQM uses the C++ BQM internally.",
     "Internal implementation change per dqm-use-stable-c++-bqm note. No Python-visible signature change found in the AST comparison; not verified beyond the note."),
    ("BQM.shapeable() and to_networkx_graph deprecations.",
     "Deprecation-only in the 0.10.6 source (warnings present). Not counted as breaks in this range."),
]

out = {"breaking_changes": list(final)}
next_id = len(final)
for description, reason in DROPPED:
    out["breaking_changes"].append({
        "Id": next_id,
        "BC_description": description,
        "Reference": [],
        "bc_type": None,
        "Changed_object": {"type": "environment"},
        "Adaptation_method": "",
        "RequireInfoFlag": True,
        "RequireInfo": "DROPPED (not a breaking change for 0.9.16 -> 0.10.6): " + reason,
    })
    next_id += 1

with open(out_path, "w") as f:
    json.dump(out, f, indent=2)
    f.write("\n")
print("candidates:", len(out["breaking_changes"]), "final:", len(final), "dropped:", len(DROPPED))

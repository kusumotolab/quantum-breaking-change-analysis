import sys
path = sys.argv[1]
src = open(path, encoding="utf-8").read()
reps = [
    ("Only the direct-instantiation part is kept (BC 47).", "Only the direct-instantiation part is kept (BC 49)."),
    ("Recorded in BC 13.", "Recorded in BC 15."),
    ("BC 38 is `RequireInfoFlag: true`.", "BC 40 is `RequireInfoFlag: true`."),
    ("BCs 39 and 40 are `RequireInfoFlag: true`.", "BCs 41 and 42 are `RequireInfoFlag: true`."),
    ("BC 27 uses that fqn.", "BC 28 uses that fqn."),
    ("`recursion_degree` 3 -> 5 (BC 42)", "`recursion_degree` 3 -> 5 (BC 43)"),
    ("(mentioned inside BC 28)", "(mentioned inside BC 30)"),
    ("`annotated` default discussed in BC 45.", "`annotated` default discussed in BC 50."),
    ("- 36 entries still carry `RequireInfoFlag: true`. The most important: BackendV1 port (BC 0), pulse removal (BCs 4-7, 25, 27, 73), `ClassicalFunction` replacement (BC 13), Primitive V1 (BC 19), `final_measurement_mapping` (BC 21), `Target.from_configuration` `inst_map` (BC 28), `Gate.control` behaviour (BC 51), the `qpy.dump` `use_symengine` default (BC 45).",
     "- 36 entries still carry `RequireInfoFlag: true`. The most important: BackendV1 port (BC 0), pulse removal (BCs 4-7, 26, 28, 67), `ClassicalFunction` replacement (BC 15), Primitive V1 (BC 20), `final_measurement_mapping` (BC 22), `Target.from_configuration` `inst_map` (BC 29), `Gate.control` behaviour (BC 52), the `qpy.dump` `use_symengine` default (BC 46)."),
]
for old, new in reps:
    n = src.count(old)
    assert n == 1, (n, old[:60])
    src = src.replace(old, new)
open(path, "w", encoding="utf-8").write(src)
print("fixed", len(reps), "references")

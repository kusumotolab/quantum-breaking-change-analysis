import re
path = "build_bc.py"
src = open(path, encoding="utf-8").read()
blocks = src.split("\nB.append(bc(\n")
head, rest = blocks[0], blocks[1:]
keep = []
dropped = []
for b in rest:
    body = "B.append(bc(\n" + b
    if ("PauliEvolutionGate, EvolvedOperatorAnsatz and PauliFeatureMap" in body
            or "StagedPassManager.pre_optimization is no longer" in body):
        dropped.append(body.split("\n")[1][:70])
        continue
    keep.append(b)
out = head + "".join("\nB.append(bc(\n" + b for b in keep)
open(path, "w", encoding="utf-8").write(out)
print("dropped:", dropped)

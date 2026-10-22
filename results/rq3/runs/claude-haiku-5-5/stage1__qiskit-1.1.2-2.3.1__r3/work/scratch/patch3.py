path = "build_bc.py"
src = open(path, encoding="utf-8").read()
old = '''def M(fqn, member, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if uncertain:
        t["uncertain"] = True
    return t
'''
new = '''def M(fqn, member, uncertain=False):
    # transform_targets requires `uncertain` to be stated on every member target
    return {"fqn": fqn, "member": member, "uncertain": bool(uncertain)}
'''
assert src.count(old) == 1
open(path, "w", encoding="utf-8").write(src.replace(old, new))
print("ok")

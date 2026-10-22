import sys
path, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
with open(path, "rb") as fh:
    data = fh.read()
old_b, new_b = old.encode("utf-8"), new.encode("utf-8")
count = data.count(old_b)
if count != 1:
    sys.exit(f"expected exactly 1 match, found {count}")
with open(path, "wb") as fh:
    fh.write(data.replace(old_b, new_b))
print("replaced 1 occurrence")

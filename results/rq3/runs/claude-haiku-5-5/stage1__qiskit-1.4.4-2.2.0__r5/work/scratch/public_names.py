# Lists public top-level class/function/assignment names of given files at a git tag.
# usage: public_names.py REPO TAG FILE...
import ast, subprocess, sys
repo, tag, files = sys.argv[1], sys.argv[2], sys.argv[3:]
for f in files:
    try:
        src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        print(f"{f}: <absent at {tag}>")
        continue
    tree = ast.parse(src)
    names = []
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and not node.name.startswith("_"):
            names.append(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and not t.id.startswith("_"):
                    names.append(t.id)
    print(f"{f}: {', '.join(names)}")

import ast, subprocess, sys
repo, tag, path, name = sys.argv[1:5]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True, check=True).stdout
tree = ast.parse(src)
for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef,)) and node.name == name:
        a = node.args
        pos = [x.arg for x in a.posonlyargs + a.args]
        kwo = [x.arg for x in a.kwonlyargs]
        print(tag, path, name, "positional:", pos, "kwonly:", kwo, "varargs:", a.vararg and a.vararg.arg, "varkw:", a.kwarg and a.kwarg.arg)

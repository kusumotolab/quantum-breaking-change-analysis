"""Turn a notebook into the script the benchmark runs: code cells in order, a
cell's last bare expression printed as the notebook would display it, magics and
shell lines dropped. The functions are rq3/incontainer/run_side.py's, verbatim.

usage: python nb2py.py NOTEBOOK.ipynb OUT.py ; then run OUT.py from the notebook's directory
"""
import ast
import io
import json
import sys
import tokenize


def display_last(code, last):
    """The cell with its last expression's value printed, as a notebook shows
    it. The expression is cut out by tokens, so that a trailing `;` or comment
    stays outside the parentheses (wrapping the whole last line had 21 windows'
    notebooks die of the SyntaxError); a trailing `;` suppresses the display,
    as in IPython. Tokens and not ast end positions: those are 3.8+, and this
    runs on 3.7 too."""
    lines = code.splitlines()
    # ast columns are UTF-8 bytes, tokenize's are characters
    col = len(lines[last.lineno - 1].encode("utf-8")[:last.col_offset].decode("utf-8", "replace"))
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(code + "\n").readline)
                if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
                                  tokenize.DEDENT, tokenize.ENDMARKER) and t.start >= (last.lineno, col)]
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return code
    if not toks or (toks[-1].type == tokenize.OP and toks[-1].string == ";"):
        return code
    (l1, c1) = toks[-1].end
    if l1 == last.lineno:
        expr = lines[l1 - 1][col:c1]
    else:
        expr = "\n".join([lines[last.lineno - 1][col:]] + lines[last.lineno:l1 - 1] + [lines[l1 - 1][:c1]])
    head = lines[:last.lineno - 1] + [lines[last.lineno - 1][:col]]
    return ("\n".join(head) + "\n__rq3_v = (" + expr + ")\n"
            "if __rq3_v is not None:\n    print(repr(__rq3_v))\n")


def notebook_to_script(path, dest):
    """Code cells as one script. A cell's last bare expression is printed, as a
    notebook would display it; magics and shell lines are dropped and counted."""
    nb = json.load(open(path, encoding="utf-8"))
    cells = nb.get("cells") or (nb.get("worksheets") or [{}])[0].get("cells", [])
    parts, dropped = [], 0
    for c in cells:
        if c.get("cell_type") != "code":
            continue
        src = c.get("source", "")
        src = "".join(src) if isinstance(src, list) else src
        keep = []
        for line in src.splitlines():
            if line.lstrip().startswith(("%", "!")):
                dropped += 1
                continue
            keep.append(line)
        code = "\n".join(keep)
        try:
            tree = ast.parse(code)
        except SyntaxError:
            parts.append("# cell skipped: syntax error\n")
            dropped += 1
            continue
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            code = display_last(code, tree.body[-1])
        parts.append(code)
    with open(dest, "w") as fh:
        # a kernel puts the notebook's directory on sys.path ('' with cwd
        # there); the script runs from /tmp, so `import context` next to the
        # notebook would otherwise fail
        fh.write("import sys as __rq3_sys, os as __rq3_os\n__rq3_sys.path.insert(0, __rq3_os.getcwd())\n\n")
        fh.write("\n\n".join(parts))
    return dropped


if __name__ == "__main__":
    print("dropped lines:", notebook_to_script(sys.argv[1], sys.argv[2]), file=sys.stderr)

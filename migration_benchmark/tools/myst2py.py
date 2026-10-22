"""Turn a MyST Markdown notebook (Jupyter Book / jupytext `{code-cell}` blocks) into the
script the benchmark runs, by nb2py.py's own rules: code cells in order, a cell's last
bare expression printed as the notebook would display it, magics and shell lines
dropped. A cell's options (`:tags: ...` lines, or a `---` YAML block) are not code.
Added 2026-10-15 for 19 (qc-workbook), whose code lives in MyST notebooks.

usage: python myst2py.py NOTEBOOK.md OUT.py ; then run OUT.py from the notebook's directory
"""
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nb2py import notebook_to_script  # noqa: E402

OPEN = re.compile(r"^(`{3,}|~{3,})\{code-cell\}")


def code_cells(text):
    """The source of every `{code-cell}` block, in order."""
    lines, cells, i = text.splitlines(), [], 0
    while i < len(lines):
        m = OPEN.match(lines[i])
        i += 1
        if not m:
            continue
        close = re.compile(r"^" + re.escape(m.group(1)[0]) + "{%d,}\\s*$" % len(m.group(1)))
        if i < len(lines) and lines[i].strip() == "---":          # a YAML block of options
            i += 1
            while i < len(lines) and lines[i].strip() != "---":
                i += 1
            i += 1
        while i < len(lines) and re.match(r"^:\w[\w-]*:", lines[i]):  # :tags: [...] options
            i += 1
        body = []
        while i < len(lines) and not close.match(lines[i]):
            body.append(lines[i])
            i += 1
        i += 1
        cells.append("\n".join(body))
    return cells


def myst_to_script(path, dest):
    with open(path, encoding="utf-8") as fh:
        cells = code_cells(fh.read())
    nb = {"cells": [{"cell_type": "code", "source": src} for src in cells]}
    with tempfile.NamedTemporaryFile("w", suffix=".ipynb", delete=False, encoding="utf-8") as tmp:
        json.dump(nb, tmp)
    try:
        return notebook_to_script(tmp.name, dest)
    finally:
        os.unlink(tmp.name)


if __name__ == "__main__":
    print("dropped lines:", myst_to_script(sys.argv[1], sys.argv[2]), file=sys.stderr)

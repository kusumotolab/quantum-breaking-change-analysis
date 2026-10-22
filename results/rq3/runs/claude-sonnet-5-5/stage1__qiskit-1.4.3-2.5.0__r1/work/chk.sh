#!/bin/bash
# usage: chk.sh Name...  : prints def/class sites at old and new tags
for n in "$@"; do
  o=$(git grep -nE "^\s*(class|def) $n\b" 1.4.3 -- qiskit | head -3 | tr '\n' ';')
  w=$(git grep -nE "^\s*(class|def) $n\b" 2.5.0 -- qiskit | head -3 | tr '\n' ';')
  r=$(git grep -nE "(pyclass|pyfunction)[^\n]*\b$n\b|name *= *\"$n\"" 2.5.0 -- crates | head -2 | tr '\n' ';')
  echo "== $n | OLD: ${o:0:200} | NEW: ${w:0:200} | RUST: ${r:0:160}"
done

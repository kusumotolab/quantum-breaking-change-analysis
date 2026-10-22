#!/bin/bash
# usage: defs.sh NAME... ; prints where NAME is defined (class/def/assignment) at each tag
LIB=/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.4-2.1.1__r1/library
for n in "$@"; do
  for t in 1.2.4 2.1.1; do
    hits=$(git -C "$LIB" grep -nE "^\s*(class|def) ${n}\b|^${n} *=|^\s*${n} *=" "$t" -- qiskit 2>/dev/null | sed "s/^$t://" | head -4 | tr '\n' ' ')
    echo "$n @$t: ${hits:-<none>}"
  done
done

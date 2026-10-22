L=/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.43.0-1.0.2__r1/library
for n in "$@"; do
 o=$(git -C $L grep -hE "^\s*(class|def) $n\b" 0.24.0 -- qiskit | wc -l); w=$(git -C $L grep -hE "^\s*(class|def) $n\b" 1.0.2 -- qiskit | wc -l)
 echo "$n old=$o new=$w"; done

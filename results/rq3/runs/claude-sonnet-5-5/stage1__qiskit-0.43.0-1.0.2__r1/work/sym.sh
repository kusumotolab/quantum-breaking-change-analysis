L=/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.43.0-1.0.2__r1/library
o=$(git -C $L show 0.24.0:$1 2>/dev/null | grep -cE "$2"); n=$(git -C $L show 1.0.2:$1 2>/dev/null | grep -cE "$2")
echo "$1 /$2/ old=$o new=$n"

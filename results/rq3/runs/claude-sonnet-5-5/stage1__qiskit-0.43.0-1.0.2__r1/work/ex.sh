# usage: ex.sh path...  : prints OLD/NEW existence of module path (file or pkg)
L=/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.43.0-1.0.2__r1/library
for m in "$@"; do p=${m//./\/}; r=""
 for t in 0.24.0 1.0.2; do
  if git -C $L cat-file -e $t:$p.py 2>/dev/null || git -C $L cat-file -e $t:$p/__init__.py 2>/dev/null; then r="$r $t=Y"; else r="$r $t=n"; fi
 done; echo "$m $r"; done

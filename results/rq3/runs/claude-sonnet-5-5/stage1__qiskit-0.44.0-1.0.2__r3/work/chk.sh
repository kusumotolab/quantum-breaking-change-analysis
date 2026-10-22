# usage: chk.sh Name pattern-kind ; greps definitions across tree
n=$1
for t in old new; do
 c=$(grep -rEl "^\s*(class|def) $n\b|^$n\s*=|^\s+def $n\(" $t/qiskit --include=*.py 2>/dev/null | head -3 | tr '\n' ' ')
 echo "  $t: ${c:-NONE}"
done

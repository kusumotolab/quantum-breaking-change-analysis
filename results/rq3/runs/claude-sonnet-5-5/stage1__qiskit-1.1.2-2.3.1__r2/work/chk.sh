for n in "$@"; do
 o=$(git grep -n -E "^\s*(class|def) $n\b|^$n\s*=|^\s+(def|class) $n\b" 1.1.2 -- qiskit | wc -l)
 w=$(git grep -n -E "^\s*(class|def) $n\b|^$n\s*=" 2.3.1 -- qiskit | wc -l)
 r=$(git grep -n -E "\b$n\b" 2.3.1 -- crates | wc -l)
 echo "$n old=$o new=$w rust_new=$r"
done

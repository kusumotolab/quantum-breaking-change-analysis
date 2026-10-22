hasdef(){ for t in 0.46.0 1.0.0; do n=$(git show $t:$1 2>/dev/null | grep -cE "$2"); echo -n "$t:$n "; done; echo " $1 /$2/; }

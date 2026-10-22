#!/bin/bash
# For each public top-level def/class removed (absent from 1.3.1 module), check whether the name still exists anywhere at 1.3.1 (py defs/classes, assignments, or Rust pyfunction/pyclass names).
REPO=$1; W=$4
OLD=$2
NEW=$3
cd "$REPO"
git diff -U0 "$OLD" "$NEW" -- 'qiskit/*.py' 'qiskit/**/*.py' | awk '
/^\+\+\+ /{f=$2}
/^--- /{next}
/^-(def |class )/{ sub(/^-/,""); split($0,a,/[ (:]/); n=(a[1]=="def"||a[1]=="class")?a[2]:""; if (n!="" && n !~ /^_/) print f" "n }' | sort -u > "$W/removed_candidates.txt"
while read f n; do
  f=${f#b/}
  # the same file at new tag still defines it?
  if git show "$NEW:$f" 2>/dev/null | grep -q -E "^(def|class) $n\b"; then continue; fi
  hits=$(git grep -l -E "^(def|class) $n\b|fn $n\b|name = \"$n\"|\"$n\"" "$NEW" -- qiskit crates 2>/dev/null | sed "s|^$NEW:||" | head -3 | tr '\n' ' ')
  echo "$f $n => ${hits:-NOT FOUND at $NEW}"
done < "$W/removed_candidates.txt"

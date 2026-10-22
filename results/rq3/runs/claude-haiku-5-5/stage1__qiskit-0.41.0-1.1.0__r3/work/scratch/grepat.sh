#!/bin/bash
# usage: grepat.sh <repo> <old-tag> <new-tag> <git-pathspec> <regex>  -> match counts + first lines per tag
repo=$1; old=$2; new=$3; spec=$4; re=$5
for t in "$old" "$new"; do
  echo "== $t"
  git -C "$repo" grep -n -E -- "$re" "$t" -- "$spec" 2>/dev/null | sed "s/^$t://" | cut -c1-170 | head -${HEADN:-6}
done

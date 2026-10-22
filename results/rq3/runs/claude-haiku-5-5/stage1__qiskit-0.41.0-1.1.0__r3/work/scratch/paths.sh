#!/bin/bash
# usage: paths.sh <repo> <old-tag> <new-tag> path...   -> prints whether each path exists at each tag
repo=$1; old=$2; new=$3; shift 3
for p in "$@"; do
  o=no; n=no
  git -C "$repo" cat-file -e "$old:$p" 2>/dev/null && o=yes
  git -C "$repo" cat-file -e "$new:$p" 2>/dev/null && n=yes
  echo "$p  old=$o new=$n"
done

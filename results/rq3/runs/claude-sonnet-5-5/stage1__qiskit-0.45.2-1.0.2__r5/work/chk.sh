# usage: chk.sh module.path  -> exists as pkg/module in old/new
for v in old new; do
  p=/tmp/q/$v/$(echo $1 | tr . /)
  if [ -d $p ] && ls $p/*.py >/dev/null 2>&1; then r=PKG; elif [ -f $p.py ]; then r=MOD; else r=none; fi
  printf "%s:%s " $v $r
done; echo " $1"

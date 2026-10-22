import sys,glob,re
for d in sys.argv[1:]:
  for f in sorted(glob.glob(f'releasenotes/notes/{d}/*.yaml')):
    cur=None; out=[]
    for l in open(f):
      m=re.match(r'^(\w+):',l)
      if m: cur=m.group(1)
      if cur in('upgrade','deprecations') and not l.strip()=='' : out.append(l.rstrip())
    if out: print('## '+f.split('/notes/')[1]); print('\n'.join(out)); print()

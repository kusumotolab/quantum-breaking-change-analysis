import sys,glob,re
for d in sys.argv[1:]:
  for f in sorted(glob.glob(f'releasenotes/notes/{d}/*.yaml')):
    on=False;out=[]
    for l in open(f):
      m=re.match(r'^(\w+):',l)
      if m: on=m.group(1).startswith(('upgrade_','deprecations_')); 
      if on and l.strip(): out.append(re.sub(r'\s+',' ',l.strip()))
    if out: print('##',f.split('/',2)[2],'\n'+' '.join(out)+'\n')

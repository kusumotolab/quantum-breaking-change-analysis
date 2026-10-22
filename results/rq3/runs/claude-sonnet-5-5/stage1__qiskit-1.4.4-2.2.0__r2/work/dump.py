import glob,re
out=[]
for d in ['2.0','2.1','2.2']:
    for f in sorted(glob.glob(f'releasenotes/notes/{d}/*.yaml')):
        keep=False;buf=[]
        for l in open(f):
            m=re.match(r'^(\w+):',l)
            if m: keep=m.group(1).startswith(('upgrade','deprecations'));
            if keep: buf.append(l)
        if buf: out.append(f"## {f}\n"+"".join(buf))
open('../work/notes_dump.txt','w').write("\n".join(out))

import glob,re
for f in sorted(glob.glob('releasenotes/notes/1.0/*.yaml')):
    sec=None;out=[]
    for l in open(f):
        m=re.match(r'^(\w+):',l)
        if m: sec=m.group(1); continue
        if sec and (sec.startswith('upgrade_') or sec.startswith('deprecations_')) : out.append(l.rstrip())
    if out: print(f"## {f}\n"+"\n".join(out)+"\n")

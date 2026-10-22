import subprocess,re
files=[l.strip() for l in open('/tmp/added.txt') if l.strip().endswith('.yaml')]
files=[f for f in files if re.match(r'releasenotes/notes/(2\.|[^/]+$|1\.4)',f)]
out=[]
for f in files:
    t=subprocess.run(['git','-C','library','show','2.5.0:'+f],capture_output=True,text=True).stdout
    for m in re.finditer(r'^(upgrade\w*|deprecations\w*):\n((?:[ \-].*\n|\n)*)',t,re.M):
        out.append(f"## {f} [{m.group(1)}]\n{m.group(2)}")
open('work/upgrade_dump.md','w').write('\n'.join(out))
print(len(files),len(out))

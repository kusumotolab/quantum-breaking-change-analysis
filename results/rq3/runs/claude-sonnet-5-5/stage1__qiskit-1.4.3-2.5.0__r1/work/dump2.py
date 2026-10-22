import subprocess,yaml,os
old=set(open('/tmp/old_names.txt').read().split())
files=subprocess.check_output(['git','ls-tree','-r','--name-only','2.5.0','releasenotes/notes'],text=True).split()
for f in sorted(files):
    if os.path.basename(f) in old or not f.endswith('.yaml'): continue
    d=yaml.safe_load(subprocess.check_output(['git','show','2.5.0:'+f],text=True))
    for sec in [k for k in d if k.startswith(('upgrade','deprecations','critical','issues'))]:
        for item in d.get(sec) or []:
            print(f"### {f[19:]} [{sec}]\n{item.strip()}\n")

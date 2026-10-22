import sys,subprocess,yaml
for f in open(sys.argv[1]).read().split():
    t=subprocess.run(['git','show','2.0.0:'+f],capture_output=True,text=True).stdout
    try:d=yaml.safe_load(t)
    except Exception as e: print('ERR',f);continue
    for k in ('upgrade','deprecations','critical','other'):
        if d.get(k) and k in sys.argv[2:]:
            for x in d[k]: print('###',f.split('notes/')[1],k,'\n',x.strip())

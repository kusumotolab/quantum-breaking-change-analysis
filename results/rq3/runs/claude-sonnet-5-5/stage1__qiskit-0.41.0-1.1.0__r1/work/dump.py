import subprocess,sys,yaml
L='library'
files=subprocess.check_output(['git','-C',L,'diff','--name-only','--diff-filter=AM','0.23.1','1.1.0','--','releasenotes/notes']).decode().split()
sec=sys.argv[1].split(',')
files=[f for f in files if f.split('/')[2] in ('0.24','0.25','0.45','1.0','1.1')]
for f in files:
    d=yaml.safe_load(subprocess.check_output(['git','-C',L,'show','1.1.0:'+f]))
    for s in [k for k in d if any(k==x or k.startswith(x+'_') for x in sec)]:
        for i in d.get(s,[]) or []:
            print('##',f.replace('releasenotes/notes/',''),s);print(i.strip());print()

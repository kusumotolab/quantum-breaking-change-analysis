import sys,json,importlib,pkgutil
sys.path[:0]=[sys.argv[1],"/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__dimod-0.7.4-0.8.4__r4/work/deps"]
out={}
import dimod
mods=['dimod']+[m.name for m in pkgutil.walk_packages(dimod.__path__,'dimod.',onerror=lambda n:None)]
for m in mods:
    try: mod=importlib.import_module(m)
    except Exception as e: out[m]='ERR '+repr(e)[:80]; continue
    out[m]=sorted(n for n in dir(mod) if not n.startswith('__'))
json.dump(out,open(sys.argv[2],'w'))

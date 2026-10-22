import subprocess, sys
repo, tag, listfile = sys.argv[1], sys.argv[2], sys.argv[3]
for p in [x.strip() for x in open(listfile) if x.strip()]:
    t = subprocess.run(['git', '-C', repo, 'show', f'{tag}:{p}'], capture_output=True, text=True).stdout
    print(f'=== {p}')
    print(t.rstrip())

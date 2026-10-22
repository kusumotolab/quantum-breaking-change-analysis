import sys,re
old=set(open('work/scratch/old_names.txt').read().split('\n'))
keep=True
for l in open('work/scratch/notes.txt'):
    if l.startswith('### '):
        keep=l.split()[1].split('/')[-1] not in old
    if keep: sys.stdout.write(l)

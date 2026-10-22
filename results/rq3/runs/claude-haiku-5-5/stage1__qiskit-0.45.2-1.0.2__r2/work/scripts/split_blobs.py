import re, sys
# usage: split_blobs.py BLOB_FILE NAMES_FILE OUT_DIR
blob = open(sys.argv[1], 'rb').read()
names = [l.strip() for l in open(sys.argv[2]) if l.strip()]
out = sys.argv[3]
pos = 0
i = 0
while pos < len(blob) and i < len(names):
    nl = blob.index(b'\n', pos)
    header = blob[pos:nl].decode()
    pos = nl + 1
    parts = header.split()
    if parts[-1] == 'missing':
        i += 1
        continue
    size = int(parts[2])
    content = blob[pos:pos + size].decode('utf-8', 'replace')
    pos += size + 1
    fname = names[i].replace('/', '__')
    open(out + '/' + fname, 'w').write(content)
    i += 1
print('done', i)

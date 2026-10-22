import json,re
a=json.load(open('locator.json'))
keep=("apply_operation_back","apply_operation_front","extend_back","compose_back","twoQ_gates","threeQ_or_more_gates")
for e in a:
    p=e['pattern']
    if p.split()[1].endswith('?') and not p.split()[1].split('#')[1].rstrip('?') in keep:
        parts=p.split(' ');parts[1]=parts[1].rstrip('?');e['pattern']=' '.join(parts)
json.dump(a,open('locator1.json','w'),indent=2)
print(sum('?' in e['pattern'] for e in a))

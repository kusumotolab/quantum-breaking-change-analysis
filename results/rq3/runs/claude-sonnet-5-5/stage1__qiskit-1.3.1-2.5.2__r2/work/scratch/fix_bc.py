import json
p='work/bc_final_list.json'
d=json.load(open(p))['breaking_changes']
t={i:'class_removal' for i in (1,3,4,5,6,8,11,12,14,15,16)}
t.update({i:'method_removal' for i in (2,7,9,17)})
for b in d:
    if b['Id'] in t: b['bc_type']=t[b['Id']]
    if b['Id'] in (24,39,49):
        b['BC_description']+=" Note: "+b['RequireInfo']; b['RequireInfo']=""; b['RequireInfoFlag']=False
d=[b for b in d if b['Id'] not in (52,53)]
for b in d:
    if b['Id']==47: b['BC_description']=b['BC_description'].replace(" Not verified line-by-line in source beyond the release notes; recorded as environment/behaviour change."," QPY_COMPATIBILITY_VERSION verified as 10 at 1.3.1 and 13 at 2.5.2 (qiskit/qpy/common.py); the optional-dependency behaviour is from the release notes.")
for i,b in enumerate(d): assert b['Id']==i
json.dump({'breaking_changes':d},open(p,'w'),indent=2)
print(len(d))

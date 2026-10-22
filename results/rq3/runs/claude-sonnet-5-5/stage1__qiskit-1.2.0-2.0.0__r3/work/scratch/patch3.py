s=open('build_bc.py').read()
rp={
'R20+"upgrade_transpiler note on seed_transpiler"':'"releasenotes/notes/2.0/vf2-order-3ef2b4ca5ebd0588.yaml"',
'R20+"upgrade note on property_set (upgrade_transpiler)"':'"releasenotes/notes/2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"',
'R20+"drop-32bit-*.yaml, 1.3 python39 note"':'"releasenotes/notes/2.0/64-bit-only-4132f330ec7804b3.yaml", "releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml", "releasenotes/notes/2.0/bump-msrv-f655886d03b493f2.yaml"',
'''R20+"upgrade_providers 'use of positional arguments in the constructor of Result has been disabled'"''':'"releasenotes/notes/2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (upgrade_providers, Result positional arguments)"',
'R20+"upgrade_primitives backend-sampler-v2 metadata note"':'"releasenotes/notes/1.3/backend-sampler-v2-level1-dc13af460cd38454.yaml"',
'R20+"upgrade_primitives bitarray note"':'"releasenotes/notes/1.2/fix-bitarray-slice-bits-shots-c9cb7e5d907722f5.yaml", "git show 2.0.0:qiskit/primitives/containers/bit_array.py:135-139 (IndexError)"',
'R20+"upgrade_circuits pauli-y note"':'"releasenotes/notes/1.3/pauli-evo-plugins-612850146c3f7d49.yaml"',
'R20+"upgrade_transpiler commutation/identity notes"':'"releasenotes/notes/2.0/cc-gate-fidelity-bde7a01dc8c56e29.yaml"',
'R20+"blueprint-copy-empty-like-*.yaml; issue #13535"':'"releasenotes/notes/2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", "issue Qiskit/qiskit#13535"',
'R20+"upgrade_transpiler propagate_condition note"':'"releasenotes/notes/2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"',
}
for k,v in rp.items():
    assert k in s,k
    s=s.replace(k,v)
open('build_bc.py','w').write(s)

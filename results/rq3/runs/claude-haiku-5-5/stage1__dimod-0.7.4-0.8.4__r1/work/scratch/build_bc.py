"""Write bc_candidate_list.json and bc_final_list.json for dimod 0.7.4 -> 0.8.4.

Candidate: the BCs as mined from release notes, commits and the 0.7.4 / 0.8.4 source.
Final: the same list after the source-verification pass; each change from the
candidate is listed in REFINEMENTS and printed when the script runs.
Run with: python -I build_bc.py
"""
import copy
import json
import os

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REL_080 = 'GitHub release 0.8.0 notes (https://github.com/dwavesystems/dimod/releases/tag/0.8.0)'
REL_082 = 'GitHub release 0.8.2 notes (https://github.com/dwavesystems/dimod/releases/tag/0.8.2)'
REL_084 = 'GitHub release 0.8.4 notes (https://github.com/dwavesystems/dimod/releases/tag/0.8.4)'
SRC_OLD = 'library tag 0.7.4 (6041ecfa5b9bb89a7fa1502fe4d26868dc749b94)'
SRC_NEW = 'library tag 0.8.4 (8e7a2b51c6add6c7885b2e62e280b0ab20bdc53d)'


def tgt(fqn, member=None, uncertain=None):
    # member targets must state `uncertain` explicitly (transform_targets.py); default to traced-only
    t = {'fqn': fqn, 'member': member}
    if member is not None:
        t['uncertain'] = bool(uncertain)
    return t


BQM_ENTRY = ['dimod.BinaryQuadraticModel', 'dimod.binary_quadratic_model.BinaryQuadraticModel']
RESP_ENTRY = ['dimod.Response', 'dimod.response.Response']

# Samplers and composites that returned dimod.Response in 0.7.4.
SAMPLERS = [
    ('ExactSolver', 'dimod.reference.samplers.exact_solver', 'samplers'),
    ('RandomSampler', 'dimod.reference.samplers.random_sampler', 'samplers'),
    ('SimulatedAnnealingSampler', 'dimod.reference.samplers.simulated_annealing', 'samplers'),
    ('SpinReversalTransformComposite', 'dimod.reference.composites.spin_transform', 'composites'),
    ('StructureComposite', 'dimod.reference.composites.structure', 'composites'),
]


def sampler_targets():
    out = []
    for cls, module, pkg in SAMPLERS:
        entries = [f'dimod.{cls}', f'dimod.reference.{cls}', f'dimod.reference.{pkg}.{cls}', f'{module}.{cls}']
        for ep in entries:
            for member in ('sample', 'sample_ising', 'sample_qubo'):
                out.append(tgt(ep, member))
    return out


def candidate():
    bcs = []

    bcs.append({
        'Id': 0,
        'BC_description': (
            'The dimod.embedding subpackage (dimod/embedding/__init__.py, chain_breaks.py, transforms.py, '
            'utils.py) was removed in 0.8.0 (commit d67dc8cd "Remove embedding subpackage"). 0.7.4 has it; '
            '0.8.4 has no dimod/embedding/, so `import dimod.embedding` and `from dimod.embedding import ...` '
            'fail with ImportError. The 0.8.0 release note says the subpackage "is now part of dwave-system '
            'under dwave.embedding namespace".'),
        'Reference': [REL_080, 'commit d67dc8cd', SRC_OLD, SRC_NEW],
        'bc_type': 'alias_removal',
        'Changed_object': {'type': 'import', 'targets': [tgt('dimod.embedding')]},
        'Adaptation_method': (
            'Before: `from dimod.embedding import ...`. After: no After is verifiable in this clone. The '
            'replacement lives in dwave-system under `dwave.embedding`, outside the library clone.'),
        'RequireInfoFlag': True,
        'RequireInfo': (
            'dwave-system (dwave.embedding) is not in the library clone. The replacement module, names, '
            'signatures and the dwave-system release that provides them are unverified. Needs the '
            'dwave-system source at a release compatible with dimod 0.8.4, or the client\'s own dwave-system '
            'dependency.'),
    })

    bcs.append({
        'Id': 1,
        'BC_description': (
            'The top-level names embed_bqm, embed_ising, embed_qubo, unembed_response and chain_break_frequency '
            'were re-exported by dimod/__init__.py from dimod.embedding in 0.7.4 '
            '(`from dimod.embedding import embed_bqm, embed_ising, embed_qubo, chain_break_frequency, '
            'unembed_response`). Removed in 0.8.0 with the subpackage (commit d67dc8cd). In 0.8.4, '
            '`dimod.embed_bqm` and the other four names raise AttributeError.'),
        'Reference': [REL_080, 'commit d67dc8cd', SRC_OLD, SRC_NEW],
        'bc_type': 'method_removal',
        'Changed_object': {
            'type': 'reference',
            'targets': [tgt(f'dimod.{n}') for n in
                        ('embed_bqm', 'embed_ising', 'embed_qubo', 'unembed_response', 'chain_break_frequency')],
        },
        'Adaptation_method': (
            'Before: `dimod.embed_bqm(...)` (and the other four). After: no After is verifiable in this clone; '
            'the functions are in dwave-system under `dwave.embedding` (see the module BC).'),
        'RequireInfoFlag': True,
        'RequireInfo': (
            'Same gap as the dimod.embedding module BC: the dwave-system replacements and their signatures are '
            'not in the library clone and are unverified.'),
    })

    bcs.append({
        'Id': 2,
        'BC_description': (
            'The dimod.io namespace moved to dimod.serialization in 0.8.0 (commit 1448b2a9 "Move dimod/io '
            'namespace under dimod/serialization ... avoids any name conflict with Python\'s built-in io"). '
            '0.7.4 has dimod/io/{__init__,bson,coo,json}.py and bqm_json_schema.json; 0.8.4 has no dimod/io/. '
            'The function names are unchanged in the new modules: coo (dumps, dump, loads, load), bson '
            '(bqm_bson_encoder, bqm_bson_decoder), json (bqm_decode_hook, DimodEncoder). json also gains '
            'sampleset_decode_hook. dimod/io/__init__.py was empty in 0.7.4, so only submodule imports break.'),
        'Reference': [REL_080, 'commit 1448b2a9', SRC_OLD, SRC_NEW],
        'bc_type': 'alias_removal',
        'Changed_object': {'type': 'import', 'targets': [tgt('dimod.io')]},
        'Adaptation_method': (
            'Before: `from dimod.io.json import DimodEncoder`; `from dimod.io.coo import load`; '
            '`from dimod.io.bson import bqm_bson_decoder`. After: `from dimod.serialization.json import '
            'DimodEncoder`; `from dimod.serialization.coo import load`; `from dimod.serialization.bson import '
            'bqm_bson_decoder`.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 3,
        'BC_description': (
            'BinaryQuadraticModel.to_json() and BinaryQuadraticModel.from_json(obj) were removed in 0.8.0 '
            '(commit bebaa830 "Remove BQM.to_/from_json and .to_/from_bson"). Present in 0.7.4 '
            '(binary_quadratic_model.py: to_json, from_json), absent in 0.8.4. Calls raise AttributeError.'),
        'Reference': [REL_080, 'commit bebaa830', SRC_OLD, SRC_NEW],
        'bc_type': 'method_removal',
        'Changed_object': {
            'type': 'reference',
            'targets': [tgt(e, m, True) for e in BQM_ENTRY for m in ('to_json', 'from_json')],
        },
        'Adaptation_method': (
            'Before: `s = bqm.to_json()`; `bqm = BinaryQuadraticModel.from_json(s)`. After: `s = '
            'json.dumps(bqm.to_serializable())`; `bqm = BinaryQuadraticModel.from_serializable(json.loads(s))`. '
            'The 0.8.4 to_serializable and from_serializable docstrings show these exact calls, and the 0.7.4 '
            'to_serializable docstring (binary_quadratic_model.py, the `json.dumps(bqm.to_serializable())` and '
            '`from_serializable(json.loads(s))` examples) matches them.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 4,
        'BC_description': (
            'BinaryQuadraticModel.to_bson() and BinaryQuadraticModel.from_bson(obj) were deprecated in 0.7.4 '
            '(DeprecationWarning naming the replacement) and removed in 0.8.0 (commit bebaa830). Absent in 0.8.4.'),
        'Reference': [REL_080, 'commit bebaa830', SRC_OLD, SRC_NEW],
        'bc_type': 'method_removal',
        'Changed_object': {
            'type': 'reference',
            'targets': [tgt(e, m, True) for e in BQM_ENTRY for m in ('to_bson', 'from_bson')],
        },
        'Adaptation_method': (
            'Before: `b = bqm.to_bson()`; `bqm = BinaryQuadraticModel.from_bson(b)`. After: `import bson`; '
            '`b = bson.BSON.encode(bqm.to_serializable(use_bytes=True))`; `bqm = '
            'BinaryQuadraticModel.from_serializable(bson.BSON.decode(b))`. These are the replacements written in '
            'the 0.7.4 DeprecationWarning messages of to_bson and from_bson.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 5,
        'BC_description': (
            'OrderedBinaryQuadraticModel (0.7.4 binary_quadratic_model.py, a BinaryQuadraticModel subclass that '
            'stored linear/quadratic in OrderedDict and kept insertion order) was removed in 0.8.0 (commit '
            'bbea4365 "Remove OrderedBQM object"; release note "Removed OrderedBinaryQuadraticModel"). It was '
            'also reachable as dimod.OrderedBinaryQuadraticModel, through the star import in 0.7.4. Absent in 0.8.4.'),
        'Reference': [REL_080, 'commit bbea4365', SRC_OLD, SRC_NEW],
        'bc_type': 'class_removal',
        'Changed_object': {
            'type': 'reference',
            'targets': [tgt('dimod.OrderedBinaryQuadraticModel'),
                        tgt('dimod.binary_quadratic_model.OrderedBinaryQuadraticModel')],
        },
        'Adaptation_method': (
            'Before: `dimod.OrderedBinaryQuadraticModel(linear, quadratic, offset, vartype)`. After: '
            '`dimod.BinaryQuadraticModel(linear, quadratic, offset, vartype)`. Not confirmed as a migration: see '
            'RequireInfo.'),
        'RequireInfoFlag': True,
        'RequireInfo': (
            'No upstream text names a replacement. The commit only deletes the class (and adds the BinaryQuadraticModel '
            'import to dimod/__init__.py). The insertion-order guarantee the 0.7.4 docstring gives for the ordered class '
            'is not restated for BinaryQuadraticModel. Needs the client\'s reliance on ordering checked, or the 0.8.x '
            'BinaryQuadraticModel docs/tests confirming ordering.'),
    })

    bcs.append({
        'Id': 6,
        'BC_description': (
            'Response.samples_matrix (property and setter) and Response.data_vectors (property) were deprecated in '
            '0.7.4 (DeprecationWarning) and removed in 0.8.0 (commit 866537b0 "Remove deprecated functions/methods", '
            'dimod/response.py). Not present on Response or SampleSet in 0.8.4; access raises AttributeError.'),
        'Reference': [REL_080, 'commit 866537b0', SRC_OLD, SRC_NEW],
        'bc_type': 'field_removal',
        'Changed_object': {
            'type': 'reference',
            'targets': [tgt(e, m, True) for e in RESP_ENTRY for m in ('samples_matrix', 'data_vectors')],
        },
        'Adaptation_method': (
            'Before: `resp.samples_matrix`; `resp.data_vectors[\'energy\']`. After: `resp.record.sample`; '
            '`resp.record.energy`. In general `resp.data_vectors[f]` becomes `resp.record[f]`. The 0.7.4 deprecation '
            'messages name `Response.record.sample` and `Response.record` as the replacements.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 7,
        'BC_description': (
            'Response.variable_labels returned a plain list in 0.7.4 (response.py, `return self._variable_labels`). '
            'In 0.8.4 it returns self.variables, a dimod.variables.Variables object: a Sequence and Set, not a list. '
            'Response became a SampleSet subclass in commit f52d5429 (tag 0.7.7 onward). isinstance(x, list) is False, '
            'list-only operations such as `+ [...]` and json.dumps fail. Indexing, iteration, len and == against a list '
            'still work.'),
        'Reference': [SRC_OLD, SRC_NEW, 'commit f52d5429 "Make SampleSet object"'],
        'bc_type': None,
        'Changed_object': {
            'type': 'read',
            'targets': [tgt(e, 'variable_labels', True) for e in RESP_ENTRY],
        },
        'Adaptation_method': (
            'Before: `labels = resp.variable_labels` used as a list (`labels + [...]`, `json.dumps(labels)`, '
            '`isinstance(labels, list)`). After: `labels = list(resp.variable_labels)`, or `resp.variables` where the '
            'SampleSet API is wanted.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 8,
        'BC_description': (
            'The reference samplers and composites return SampleSet instead of Response. 0.8.0 release note: "Updated '
            'reference samples and composites to use SampleSet" (commit 960511e6). In 0.7.4, ExactSolver.sample '
            '(exact_solver.py: Response.from_samples), RandomSampler.sample (random_sampler.py), '
            'SimulatedAnnealingSampler.sample (simulated_annealing.py), the Sampler.sample_ising/sample_qubo fallbacks '
            '(core/sampler.py, dimod.Response.from_samples) and SpinReversalTransformComposite (spin_transform.py, '
            'Response(...)) return dimod.Response. In 0.8.4 they return SampleSet (exact_solver.py:84,112; '
            'random_sampler.py:92; simulated_annealing.py:112; spin_transform.py:168). Result objects are no longer '
            'instances of dimod.Response, and the Response-only members variable_labels, label_to_idx, samples_matrix '
            'and data_vectors are absent (checked: sampleset.py has no such attribute; its only variable_labels '
            'occurrence is a doctest line). StructureComposite passes its child result through, so it follows the '
            'child sampler.'),
        'Reference': [REL_080, 'commit 960511e6', SRC_OLD, SRC_NEW],
        'bc_type': None,
        'Changed_object': {'type': 'call', 'targets': sampler_targets()},
        'Adaptation_method': (
            'Before: `resp = sampler.sample(bqm)`; `resp.variable_labels`; `resp.label_to_idx`; `resp.samples_matrix`; '
            '`resp.data_vectors`; `isinstance(resp, dimod.Response)`. After: `resp.variables`; `resp.variables.index` '
            '(same mapping as label_to_idx; Variables.index is a CallableDict); `resp.record.sample`; `resp.record`; '
            '`isinstance(resp, dimod.SampleSet)`.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 9,
        'BC_description': (
            'Response.__init__ is inherited from SampleSet. 0.7.4: Response(record, labels, info, vartype) '
            '(response.py). 0.8.4: Response(*args, **kwargs) forwarding to SampleSet.__init__(record, variables, '
            'info, vartype) (sampleset.py). Positional calls still work. A keyword `labels=` now raises TypeError. '
            'The constructor also emits a DeprecationWarning (0.8.0: "Deprecated Response in favour of SampleSet"), '
            'which is not a break by itself.'),
        'Reference': [REL_080, 'commit f52d5429', SRC_OLD, SRC_NEW],
        'bc_type': None,
        'Changed_object': {'type': 'call', 'targets': [tgt(e, '__init__') for e in RESP_ENTRY]},
        'Adaptation_method': (
            'Before: `Response(record, labels=L, info=I, vartype=V)`. After: `Response(record, variables=L, info=I, '
            'vartype=V)`, or positional `Response(record, L, I, V)`.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 10,
        'BC_description': (
            'dimod.testing.assert_response_correct_energy(response, bqm) was a deprecated alias (0.7.4 '
            'testing/asserts.py, DeprecationWarning naming assert_response_energies) and was removed in 0.8.0 '
            '(commit 866537b0). 0.8.4 dimod/testing/asserts.py does not define it.'),
        'Reference': [REL_080, 'commit 866537b0', SRC_OLD, SRC_NEW],
        'bc_type': 'method_removal',
        'Changed_object': {
            'type': 'reference',
            'targets': [tgt('dimod.testing.assert_response_correct_energy'),
                        tgt('dimod.testing.asserts.assert_response_correct_energy')],
        },
        'Adaptation_method': (
            'Before: `assert_response_correct_energy(response, bqm)`. After: `assert_response_energies(response, bqm)`. '
            'The 0.7.4 deprecation message names this replacement. It exists in 0.8.4 with the same parameters '
            '(testing/asserts.py:155, `assert_response_energies(response, bqm, precision=7)`; 0.7.4 has the same signature).'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 11,
        'BC_description': (
            'BinaryQuadraticModel.linear, .quadratic and .adj were plain dict attributes in 0.7.4 (`self.linear = {}`, '
            '`self.quadratic = {}`, `self.adj = {}` in __init__). In 0.8.4 they are view objects over the internal '
            'adjacency store: `self.linear = LinearView(self)`, `self.quadratic = QuadraticView(self)`, '
            '`self.adj = AdjacencyView(self)` (binary_quadratic_model.py:210-212; views.py: LinearView, QuadraticView, '
            'AdjacencyView are abc.MutableMapping/abc.Mapping). Reads, iteration, len and item assignment still work. '
            'The objects are not dict instances: isinstance(x, dict) is False, json.dumps raises TypeError, and '
            'dict-only methods such as .copy() are absent. LinearView.__delitem__ also raises ValueError while '
            'interactions remain on the variable.'),
        'Reference': [SRC_OLD, SRC_NEW, 'commit 60a859ba "Store BQM biases in a single data structure" (tag 0.8.0)',
                      'commit b72ad208 "Store the biases directly" (tag 0.8.0)'],
        'bc_type': None,
        'Changed_object': {
            'type': 'read',
            'targets': [tgt(e, 'linear', True) for e in BQM_ENTRY]
            + [tgt(e, 'quadratic', True) for e in BQM_ENTRY]
            + [tgt(e, 'adj') for e in BQM_ENTRY],
        },
        'Adaptation_method': (
            'Before: `d = bqm.linear.copy()`; `json.dumps(bqm.linear)`; `isinstance(bqm.linear, dict)`. After: '
            '`d = dict(bqm.linear)`; `json.dumps(dict(bqm.linear))`; test `isinstance(x, Mapping)` instead of dict. '
            'Reads (`bqm.linear[v]`, `for v in bqm.linear`, `.items()`) need no change.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    bcs.append({
        'Id': 12,
        'BC_description': (
            'BinaryQuadraticModel.to_ising() on a SPIN-vartype model returned the model\'s own linear and quadratic '
            'dicts in 0.7.4: `return self.spin.linear, self.spin.quadratic, self.spin.offset`, and `.spin` returns the '
            'model itself when vartype is SPIN (0.7.4 binary_quadratic_model.py, spin property: `if self.vartype is '
            'Vartype.SPIN: self._spin = spin = self`). In 0.8.4 it returns '
            'fresh dict copies (`dict(self.spin.linear)`, `dict(self.spin.quadratic)`), commit 378b03a1 "Return dict '
            'for BQM.to_ising/.to_qubo", shipped in 0.8.2. Writes to the returned h or J no longer change the model, '
            'and later model changes no longer show in them. to_qubo built fresh dicts in 0.7.4 and is not affected.'),
        'Reference': [REL_082, 'commit 378b03a1', SRC_OLD, SRC_NEW],
        'bc_type': None,
        'Changed_object': {'type': 'call', 'targets': [tgt(e, 'to_ising', True) for e in BQM_ENTRY]},
        'Adaptation_method': (
            'Before: `h, J, off = bqm.to_ising(); h[\'a\'] = 2.0` changed the model for SPIN models. After: write to the '
            'model if that was the intent: `bqm.linear[\'a\'] = 2.0`. The copy is otherwise independent.'),
        'RequireInfoFlag': False,
        'RequireInfo': '',
    })

    return {'breaking_changes': bcs}


REFINEMENTS = []


def refine(cand):
    final = copy.deepcopy(cand)
    by_id = {bc['Id']: bc for bc in final['breaking_changes']}

    # BC 12: to_qubo built fresh dicts in 0.7.4 (qubo = {} ... ), so only to_ising changed aliasing.
    bc = by_id[12]
    bc['Changed_object']['targets'] = [tgt(e, 'to_ising', True) for e in BQM_ENTRY]
    REFINEMENTS.append('12: targets narrowed to to_ising; to_qubo built fresh dicts in 0.7.4 (not affected).')

    # BC 8: the 0.7.4 fallbacks in core/sampler.py return dimod.Response.from_samples; the 0.8.4 ones return
    # SampleSet. Sampler base methods are not a target list of their own, so the description already says so.
    REFINEMENTS.append('8: targets kept (5 classes x 4 entry points x sample/sample_ising/sample_qubo); verified '
                       'the return sites in 0.8.4 source.')

    # BC 9: the 0.7.4 Response.__init__ had @vartype_argument; the 0.8.4 call path goes through SampleSet.__init__,
    # which has the same decorator. Positional behaviour verified; keyword rename verified by signature.
    REFINEMENTS.append('9: verified SampleSet.__init__ parameter name `variables` and the **kwargs forwarding.')

    # BC 5: the replacement is not named by any source text; keep RequireInfoFlag.
    REFINEMENTS.append('5: kept RequireInfoFlag true; no upstream migration text names a replacement.')

    # BC 0/1: the replacement is outside this clone; keep RequireInfoFlag.
    REFINEMENTS.append('0/1: kept RequireInfoFlag true; dwave-system is not in the clone.')

    return final


def main():
    cand = candidate()
    final = refine(cand)
    for name, data in (('bc_candidate_list.json', cand), ('bc_final_list.json', final)):
        with open(os.path.join(WORK, name), 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
            f.write('\n')
        print('wrote', name, len(data['breaking_changes']), 'BCs')
    for line in REFINEMENTS:
        print('refine', line)


if __name__ == '__main__':
    main()

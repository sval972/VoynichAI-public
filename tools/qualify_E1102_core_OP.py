"""Owned finite reduction/parser checks only; never opens actual trace values."""
from pathlib import Path
import sys
import copy
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_A as A, E1102_B as B
from tools.E896_common import read, write, sha, now

spec = read('data/metadata/E1102_input_spec.json')
for path in spec['source_files']:
    assert sha(path) == spec['bindings'][path]
source = [(R / path).read_text(encoding='utf-8') for path in spec['source_files'][:3]]
table_a = A.source_table(*source)
table_b = B.source_table(*source)
assert table_a == table_b
expected = {
    'l': ['k', 't', 'p', 'f', 'd', 'ch', 'sh', 'o', 'a', 'e', 'i', 'o'],
    'o': ['k', 't', 'p', 'f', 'd', 'ch', 'sh'],
    'y': ['k', 't', 'p', 'f', 'd', 'ch', 'sh'],
    'ch': ['k', 't', 'p', 'f', 'd', 'ol', 'or', 'al', 'ar'],
    'sh': ['k', 't', 'p', 'f', 'd', 'ol', 'or', 'al', 'ar'],
    'q': [], 'd': ['a'], 'x': ['ol', 'or', 'al', 'ar'],
}
assert table_a == expected
classes = sorted({value for values in expected.values() for value in values} | {'y', 'OWNED_OTHER'})
cells = [(0, 4, 'l'), (5, 33, 'o'), (34, 39, 'y'), (40, 60, 'ch'),
         (61, 71, 'sh'), (72, 87, 'q'), (88, 98, 'd'), (99, 99, 'x')]
count = 0
for state in (0, 1, 2):
    for enabled in (False, True):
        for draw in range(100):
            prefix = 'q' if enabled and state == 2 and draw <= 89 else next(
                label for low, high, label in cells if low <= draw <= high)
            assert A.choose(draw, state, enabled) == B.choose(draw, state, enabled) == prefix
            for token in classes:
                truth = token in (['o', 'y'] if prefix == 'q' else expected[prefix])
                assert A.eligible(prefix, token, table_a) is truth
                assert B.eligible(prefix, token, table_b) is truth
                count += 1


def owned(first='k', draw=0, state=2, identifier=1, trial=0):
    trigger = trial == 0 and state == 2 and draw < 90
    prefix = 'q' if trigger else next(label for low, high, label in cells if low <= draw <= high)
    parts = [f'C\t1\t1\t1\t{trial}\t{state}\t{draw}\n',
             f'P\t1\t1\t1\t{identifier}\t{trial}\t{prefix}\tOWNED_SOURCE\t{first}\t{state}\t{draw}\t{str(trigger).lower()}\n']
    if prefix == 'q' and first in ('o', 'y'):
        parts.append(f'Y\t1\t1\t1\t{identifier}\tOWNED_RESULT\n')
    parts.append('R\t1\t1\t1\t0\tOWNED_END\n')
    return ''.join(parts).encode('ascii')


def pair(raw, reject=False, **caps):
    values = []
    for implementation, table in [(A, table_a), (B, table_b)]:
        try:
            value = implementation.analyze(raw, 0, table, **caps)
        except (AssertionError, ValueError, UnicodeError, IndexError):
            value = 'REFUSED'
        values.append(value)
    assert values[0] == values[1]
    assert (values[0] == 'REFUSED') is reject
    return values[0]


fixture_cases = []
for first, draw, key in [('k', 0, '01'), ('y', 5, '10'), ('o', 0, '11'), ('e', 5, '00'), ('o', 72, '11')]:
    result = pair(owned(first, draw))
    assert result['summary']['selected'] == 1 and result['summary']['paired_cells'][key] == 1
    fixture_cases.append(dict(first=first, draw=draw, expected_cell=key))
for raw in [owned('k', 90), owned('k', 40, 0), owned('k', 40, 1)]:
    assert pair(raw)['summary']['selected'] == 0

valid = owned()
malformed = [b'', valid[:-1], valid.replace(b'\n', b'\r\n'), valid + b'\0\n',
             valid + b'\xff\n', valid + valid,
             valid.replace(b'\t0\t2\t0\n', b'\t0\t2\t1\n', 1),
             valid.replace(b'C\t', b'Q\t', 1),
             valid.replace(b'\ttrue\n', b'\tfalse\n'),
             valid.replace(b'\t2\t0\ttrue', b'\t3\t0\ttrue'),
             valid.replace(b'\t2\t0\ttrue', b'\t2\t100\ttrue'),
             valid.replace(b'\t2\t0\ttrue', b'\t2\t-1\ttrue'),
             valid.replace(b'\t2\t0\ttrue', b'\t2\t00\ttrue'),
             valid.replace(b'\ttrue\n', b'\tTrue\n'),
             valid.replace(b'\tq\tOWNED_SOURCE', b'\to\tOWNED_SOURCE'),
             valid.replace(b'\tOWNED_SOURCE\t', b'\t\t'),
             valid.replace(b'\tk\t2\t', b'\t\t2\t'),
             valid.replace(b'P\t1\t1\t1\t1\t0', b'P\t1\t1\t1\t0\t0'),
             valid.replace(b'P\t1\t1\t1\t1\t0', b'P\t1\t1\t1\t1\t7'),
             valid.replace(b'\ttrue\n', b'\ttrue\tEXTRA\n'),
             owned('o', 0).replace(b'Y\t', b'R\t', 1),
             owned('o', 0).replace(b'Y\t1\t1\t1\t1', b'Y\t1\t1\t1\t2'),
             valid.replace(b'R\t1\t1\t1\t0\tOWNED_END', b'Y\t1\t1\t1\t1\tOWNED_RESULT')]
for raw in malformed:
    pair(raw, True)
pair(valid, True, byte_cap=len(valid)-1)
pair(valid, True, row_cap=2)
bad_arguments = [(True, 2, True), (-1, 2, True), (100, 2, True),
                 (0, True, True), (0, 3, True), (0, 2, 1)]
for args in bad_arguments:
    for implementation in (A, B):
        try: implementation.choose(*args)
        except AssertionError: pass
        else: raise AssertionError('bad chooser argument accepted')

for implementation in (A, B):
    corrupted = source.copy()
    corrupted[0] = corrupted[0].replace('{{qGlyph}, {}}', '{{qGlyph}, {"o"}}')
    try: implementation.source_table(*corrupted)
    except AssertionError: pass
    else: raise AssertionError('q table mutation accepted')

path = 'data/metadata/E1102_owned_core_checks_v1.json'
write(path, dict(utc=now(), status='PASS_OWNED_CORE_ONLY',
    exhaustive_first_trial_gate_cases=count, first_token_equivalence_classes=classes,
    chooser_cases=600, paired_positive_trace_cases=8,
    paired_malformed_trace_cases=len(malformed)+2, invalid_chooser_arguments=len(bad_arguments),
    source_q_table_mutations=2, fixture_cases=fixture_cases,
    actual_trace_value_reads=0, Java_executions=0, native_or_holdout_reads=0,
    code_hashes={p: sha(p) for p in ['tools/E1102_A.py', 'tools/E1102_B.py',
                                      'tools/qualify_E1102_core_OP.py']},
    source_hashes={p: sha(p) for p in spec['source_files']},
    not_full_worker_process_or_actual_data_qualification=True,
    full_Java_equivalence_or_historical_authentication_not_established=True))
print('E1102 owned core PASS:', count, 'finite gate cases;', len(malformed)+2,
      'malformed/refusal cases; actual trace values0/Java executions0/native0.')

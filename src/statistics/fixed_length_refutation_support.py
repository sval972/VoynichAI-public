# E646 immutable E643 derivative: only decision import changed to traced E640.
"""Exact support for a supplied letter-length profile, not an inferred reading.

Lengths are explicit oracle information. Profile failures do not reject the
unrestricted parent. Parent and profile completion counts are kept separate.
"""
import itertools
import math
import time
from src.statistics.query_key_enumeration import enumerate_query_keys
from src.statistics.finite_support_table_refutation_decision import decide_tables


def _scope(units, alphabet, L, unit_lengths):
    if type(L) is not int or L not in (1, 2):
        raise ValueError('Only qualified length-one/two parents')
    core = enumerate_query_keys(units, alphabet, [], L, max_nodes=1)
    if (not isinstance(unit_lengths, (list, tuple)) or len(unit_lengths) != len(units)
            or any(type(n) is not int or not 1 <= n <= L for n in unit_lengths)):
        raise ValueError('One literal qualified length per supplied unit')
    required = [unit_lengths.count(1), unit_lengths.count(2)]
    capacity = [len(alphabet), len(alphabet) ** 2 if L == 2 else 0]
    return dict(zip(units, unit_lengths)), required, capacity, core['original_domain']


def _budget(seconds):
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 0 < seconds <= 600:
        raise ValueError('Qualified positive time budget required')


def compile_fixed_lengths(spec, unit_lengths, max_seconds=60,
                          max_rows_per_group=100000, max_total_rows=1000000,
                          max_pairs=2000000):
    start = time.monotonic()
    fields = {'plaintext_words', 'observed_option_groups', 'unit_inventory',
              'atom_alphabet', 'max_codeword_length'}
    if not isinstance(spec, dict) or set(spec) != fields:
        raise ValueError('Bare five-field model required')
    units = spec['unit_inventory']; alphabet = spec['atom_alphabet']; L = spec['max_codeword_length']
    lengths, required, capacity, D = _scope(units, alphabet, L, unit_lengths)
    _budget(max_seconds)
    for n, cap in [(max_rows_per_group, 100000), (max_total_rows, 1000000), (max_pairs, 10000000)]:
        if type(n) is not int or not 1 <= n <= cap:
            raise ValueError('Qualified positive row/pair bounds required')
    words = spec['plaintext_words']; groups = spec['observed_option_groups']; uset = set(units); aset = set(alphabet)
    if (not isinstance(words, (list, tuple)) or len(words) > 100000
            or any(not isinstance(w, (list, tuple)) or not 1 <= len(w) <= 32
                   or any(type(u) is not int or u not in uset for u in w) for w in words)):
        raise ValueError('Bounded literal fitting vocabulary required')
    if (not isinstance(groups, (list, tuple)) or len(groups) > 128
            or any(not isinstance(g, (list, tuple)) or any(type(raw) is not str
                   or not 1 <= len(raw) <= 64 or not set(raw) <= aset for raw in g) for g in groups)):
        raise ValueError('Bounded literal raw alternatives required')
    impossible = any(n > c for n, c in zip(required, capacity))
    def finish(status, tables, rows=0, pairs=0, reason=None):
        return dict(status=status, tables=tables, rows=rows, pairs=pairs, stop_reason=reason,
                    unit_lengths=list(unit_lengths), required_by_length=required,
                    capacity_by_length=capacity, original_domain=D,
                    original_capacity_impossible=D < len(units),
                    profile_capacity_impossible=impossible,
                    no_profile_negative_to_parent_transfer=True,
                    seconds=time.monotonic() - start)
    if time.monotonic() - start >= max_seconds:
        return finish('CENSORED', None, reason='TIME_CAP')
    if impossible:
        return finish('COMPLETE', None)
    by_length = {}
    for wi, word in enumerate(words):
        by_length.setdefault(sum(lengths[u] for u in word), []).append(wi)
    tables = []; total = pairs = 0; reason = None
    if time.monotonic() - start >= max_seconds:
        reason = 'TIME_CAP'
    for group in groups:
        if reason or time.monotonic() - start >= max_seconds:
            reason = reason or 'TIME_CAP'
            break
        rows = {}
        filtered = sum(len(words) - len(by_length.get(len(raw), [])) for raw in group)
        for ri, raw in enumerate(group):
            for wi in by_length.get(len(raw), []):
                if time.monotonic() - start >= max_seconds:
                    reason = 'TIME_CAP'
                if pairs >= max_pairs:
                    reason = 'PAIR_CAP'
                if reason:
                    break
                pairs += 1; key = {}; owners = {}; position = 0; valid = True
                for u in words[wi]:
                    code = raw[position:position + lengths[u]]; position += lengths[u]
                    if (u in key and key[u] != code) or (code in owners and owners[code] != u):
                        valid = False
                        break
                    key[u] = code; owners[code] = u
                if not valid:
                    continue
                row = tuple(sorted(key.items()))
                if row not in rows:
                    if len(rows) >= max_rows_per_group or total >= max_total_rows:
                        reason = 'ROW_CAP'
                        break
                    rows[row] = []; total += 1
                rows[row].append([ri, wi])
            if reason:
                break
        tables.append(dict(status='CENSORED' if reason else 'COMPLETE', stop_reason=reason,
                           rows=[dict(bindings=[list(p) for p in row], supports=rows[row]) for row in sorted(rows)],
                           length_filtered_pairs=filtered))
        if reason:
            break
    while len(tables) < len(groups):
        tables.append(dict(status='NOT_RUN', stop_reason=reason, rows=[], length_filtered_pairs=0))
    return finish('CENSORED' if reason else 'COMPLETE', tables, total, pairs, reason)


def decide_fixed_length_tables(unit_inventory, atom_alphabet, groups, unit_lengths,
                               max_codeword_length=2, max_nodes=100000,
                               max_states=100000, max_seconds=15):
    start = time.monotonic(); units = unit_inventory; alphabet = atom_alphabet; L = max_codeword_length
    lengths, required, capacity, D = _scope(units, alphabet, L, unit_lengths)
    _budget(max_seconds)
    if (type(max_nodes) is not int or not 1 <= max_nodes <= 1000000
            or type(max_states) is not int or not 1 <= max_states <= 1000000):
        raise ValueError('Qualified positive search bounds required')
    if (not isinstance(groups, (list, tuple)) or len(groups) > 128
            or any(not isinstance(g, (list, tuple)) or len(g) > 100000 for g in groups)
            or sum(map(len, groups)) > 1000000):
        raise ValueError('Bounded complete row groups required')
    aset = set(alphabet)
    for group in groups:
        for row in group:
            if (not isinstance(row, (list, tuple)) or len(row) > 64
                    or any(not isinstance(p, (list, tuple)) or len(p) != 2
                           or type(p[0]) is not int or p[0] not in lengths or type(p[1]) is not str
                           or len(p[1]) != lengths[p[0]] or not set(p[1]) <= aset for p in row)):
                raise ValueError('Rows must obey the supplied literal length profile')
            key = dict(row)
            if len(key) != len(row) or len(key) != len(set(key.values())):
                raise ValueError('Injective partial rows required')
    def finish(status, decision=None, witness=None, reason=None):
        return dict(status=status, decision=decision, witness=witness, stop_reason=reason,
                    unit_lengths=list(unit_lengths), required_by_length=required,
                    capacity_by_length=capacity, original_domain=D,
                    parent_status='POSSIBLE' if status == 'POSSIBLE' else 'NOT_INFERRED',
                    no_profile_negative_to_parent_transfer=True,
                    no_UD_or_message_probability_claim=True, seconds=time.monotonic() - start)
    if time.monotonic() - start >= max_seconds:
        return finish('UNKNOWN_CENSORED', reason='PROFILE_PREPROCESS_TIME_CAP')
    if any(n > c for n, c in zip(required, capacity)):
        return finish('IMPOSSIBLE', reason='LENGTH_SPECIFIC_CAPACITY')
    remaining = max_seconds - (time.monotonic() - start)
    if remaining <= 0:
        return finish('UNKNOWN_CENSORED', reason='PROFILE_PREPROCESS_TIME_CAP')
    r = decide_tables(units, alphabet, groups, max_codeword_length=L,
                      max_nodes=max_nodes, max_states=max_states, max_seconds=remaining)
    if r['status'] != 'POSSIBLE':
        return finish(r['status'], r, reason=r['stop_reason'])
    w = r['witness']; key = dict(w['bindings']); counts = [sum(len(v) == n for v in key.values()) for n in [1, 2]]
    count = math.prod(math.perm(c - s, n - s) for c, n, s in zip(capacity, required, counts))
    assert count > 0
    full = dict(key); used = set(key.values())
    pools = {n: (''.join(x) for x in itertools.product(alphabet, repeat=n)) for n in [1, 2]}
    for u in units:
        if u not in full:
            code = next(v for v in pools[lengths[u]] if v not in used)
            full[u] = code; used.add(code)
    witness = dict(bindings=w['bindings'], unassigned_units=w['unassigned_units'],
                   chosen_input_row_indices=w['chosen_input_row_indices'],
                   profile_completion_count=count,
                   parent_unrestricted_completion_count=w['full_completion_count'],
                   full_key=[[u, full[u]] for u in units])
    return finish('POSSIBLE', r, witness)

"""Conditional excess-word allocation under shared or paired line rates."""

from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as shared

OUT = 'results/E1189'
SOURCES = {
    'results/E1134/v1/ZL_EVA/frame.json.gz': '18de378871ad74f9f274e68d223a9b99cce06d2fe992a2aabb804382dfd8f648',
    'results/E1134/v1/IT_EVA/frame.json.gz': 'd1c9b1837828eb030435210365b3f1c790ab2189ef52db27fa312a7039eabce9',
}
CONTRASTS = {'adjacent_minus_shared': (1, 0), 'adjacent_minus_crossed': (1, 2), 'crossed_minus_shared': (2, 0)}


def project(packet, split, folds, audit):
    slots = defaultdict(list)
    for slot in packet['slots']:
        slots[slot['locus_id']].append((slot['token_index'], slot['source_index'], slot['page'], slot['group'], slot['fold']))
    rows = {}
    for locus, records in slots.items():
        _, source, page, group, fold = records[0]
        assert split[group]['split'] == 'train' and page in split[group]['pages'] and fold == folds[group]
        assert 3 <= len(records) <= 64 and sorted(row[0] for row in records) == list(range(len(records)))
        assert all(row[1:] == (source, page, group, fold) for row in records)
        rows[locus] = dict(locus=locus, source_index=source, page=page, group=group, fold=fold, K=len(records))
    assert len({row['source_index'] for row in rows.values()}) == len(rows)
    previous, following = {}, {}
    for edge in packet['admitted_edges']:
        a, b = edge['locus'], edge['next_locus']
        prefix_a, index_a = a.rsplit('.', 1)
        prefix_b, index_b = b.rsplit('.', 1)
        assert edge['eligible'] and a not in following and b not in previous
        assert prefix_a == prefix_b and int(index_b) == int(index_a) + 1
        assert all(rows[a][key] == rows[b][key] for key in ('page', 'group', 'fold'))
        assert all(rows[a][key] == edge[key] for key in ('page', 'group'))
        previous[b], following[a] = a, b
    quartets = partition(rows, previous, following, audit)
    used = {locus for quartet in quartets for locus in quartet}
    ordered = [rows[locus] for locus in sorted(rows, key=lambda locus: rows[locus]['source_index'])]
    return ordered, quartets, [row['locus'] for row in ordered if row['locus'] not in used], len(previous)


def partition(rows, previous, following, audit):
    if audit:
        bins = defaultdict(list)
        for locus in rows:
            root, rank = locus, 0
            while root in previous:
                root = previous[root]
                rank += 1
                assert rank < len(rows)
            bins[root, rank // 4].append((rank, locus))
        quartets = [tuple(locus for _, locus in sorted(entries)) for entries in bins.values() if len(entries) == 4]
    else:
        quartets = []
        for root in rows.keys() - previous.keys():
            node = root
            chain = []
            while node is not None:
                chain.append(node)
                node = following.get(node)
            quartets.extend(tuple(chain[i:i + 4]) for i in range(0, len(chain) - 3, 4))
    return sorted(quartets, key=lambda quartet: rows[quartet[0]]['source_index'])


def pair_mass(total, cap):
    return sum(math.comb(total, x) for x in range(max(0, total - cap), min(cap, total) + 1))


@lru_cache(maxsize=None)
def normalizers(total, cap):
    common = paired = 0
    for u in range(max(0, total - 2 * cap), min(2 * cap, total) + 1):
        v = total - u
        ways = math.comb(total, u) * pair_mass(u, cap) * pair_mass(v, cap)
        common += ways
        paired += ways * math.factorial(u + 1) * math.factorial(v + 1)
    return common, paired


@lru_cache(maxsize=None)
def audit_split_mass(total, cap):
    term = mass = Fraction(1, 2**total)
    if total > cap:
        mass = Fraction(0)
    for k in range(1, total + 1):
        term *= Fraction(total - k + 1, k)
        if k <= cap and total - k <= cap:
            mass += term
    return mass


def audit_pair_total(total, u, paired):
    if paired:
        return Fraction(6 * (u + 1) * (total - u + 1), (total + 1) * (total + 2) * (total + 3))
    return Fraction(math.comb(total, u), 2**total)


@lru_cache(maxsize=None)
def audit_mass(total, cap, paired):
    return sum(audit_pair_total(total, u, paired) * audit_split_mass(u, cap) * audit_split_mass(total - u, cap)
               for u in range(max(0, total - 2 * cap), min(2 * cap, total) + 1))


def probabilities(xs, cap=61, audit=False):
    assert len(xs) == 4 and all(0 <= x <= cap for x in xs)
    a, b, c, d = xs
    total = sum(xs)
    if audit:
        result = []
        for pairs, paired in (((a, b, c, d), False), ((a, b, c, d), True), ((a, c, b, d), True)):
            j, k, m, n = pairs
            factor = Fraction(math.comb(j + k, j) * math.comb(m + n, m), 2**total)
            result.append(audit_pair_total(total, j + k, paired) * factor / audit_mass(total, cap, paired))
        return result
    multinomial = math.factorial(total) // math.prod(math.factorial(x) for x in xs)
    common, paired = normalizers(total, cap)
    return [Fraction(multinomial, common),
            *(Fraction(multinomial * math.factorial(u + 1) * math.factorial(total - u + 1), paired)
              for u in (a + b, a + c))]


def readiness(rows, quartets):
    groups = {row['group']: 0 for row in rows}
    by_locus = {row['locus']: row for row in rows}
    for quartet in quartets:
        if any(by_locus[locus]['K'] > 3 for locus in quartet):
            groups[by_locus[quartet[0]]['group']] += 1
    positive, supported = sum(groups.values()), sum(value > 0 for value in groups.values())
    return dict(quartets=len(quartets), positive_quartets=positive, supported_groups=supported, by_group=groups,
                ready=positive >= 60 and supported >= 15)


def evaluate(rows, quartets, view_index, audit, budget):
    by_locus = {row['locus']: row for row in rows}
    grouped = defaultdict(list)
    records = []
    for quartet in quartets:
        group = by_locus[quartet[0]]['group']
        xs = [by_locus[locus]['K'] - 3 for locus in quartet]
        ps = probabilities(xs, audit=audit)
        records.append(dict(loci=list(quartet), group=group, excess=xs, probabilities=list(map(str, ps))))
        grouped[group].append([math.log2(p.numerator) - math.log2(p.denominator) for p in ps])
        budget()
    contrasts = {}
    sampler = shared.reference_bootstrap if audit else shared.bootstrap
    for key, (higher, lower) in CONTRASTS.items():
        # The inherited sampler's denominator field is named glyphs. Here it counts lines.
        groups = [dict(group=group, glyphs=4 * len(scores), gain_bits=math.fsum(p[higher] - p[lower] for p in scores))
                  for group, scores in sorted(grouped.items())]
        contrasts[key] = dict(groups=[dict(group=r['group'], lines=r['glyphs'], gain_bits=r['gain_bits']) for r in groups],
                              bootstrap=sampler(groups, 1189000 + view_index))
    return dict(records=records, contrasts=contrasts)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = shared.load('data/metadata/E1189_registration.json')
    assert reg['sources'] == SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and shared.sha(path) == digest
    if audit:
        production = shared.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and shared.sha(path) == digest
    shared.write(f'{OUT}/{phase}_started.json', dict(sources=SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    seen, outputs, prepared = [], {}, {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            shared.near(value, shared.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        shared.write(path, value, True)
        outputs[path] = shared.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = shared.load('data/metadata/folio_split.json')
        folds = shared.load('data/metadata/E005_development_folds.json')['folds']
        gates = {}
        for view, path in zip(shared.VIEWS, SOURCES):
            seen.append(path)
            payload = (ROOT / path).read_bytes()
            assert len(payload) <= 16 * 1024**2 and hashlib.sha256(payload).hexdigest() == SOURCES[path]
            raw = gzip.decompress(payload)
            assert len(raw) <= 64 * 1024**2
            decoded_bytes += len(raw)
            rows, quartets, unused, links = project(json.loads(raw), split, folds, audit)
            expected = (682, 43) if view == 'ZL_EVA' else (1575, 45)
            assert (len(rows), len({row['group'] for row in rows})) == expected
            gates[view] = readiness(rows, quartets)
            prepared[view] = rows, quartets
            output(f'{view}_readiness', dict(rows=rows, quartets=[list(q) for q in quartets], unused=unused,
                                            links=links, readiness=gates[view]))
        summaries = {}
        decision = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(shared.VIEWS):
                result = evaluate(*prepared[view], index, audit, budget)
                output(view, result)
                summaries[view] = {key: entry['bootstrap']['summary'] for key, entry in result['contrasts'].items()}
            primary = [r for view in summaries.values() for key, r in view.items() if key.startswith('adjacent_')]
            assert len(primary) == 4
            decision = 'PASS' if all(r['mean'] > .05 and r['low'] > 0 for r in primary) else 'MISSED'
        if audit:
            shared.near(summaries, production['summaries'], 'summaries')
            assert decision == production['decision']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', decision=decision, gates=gates, summaries=summaries,
                       seconds=time.monotonic() - start, sources_consumed=seen, decoded_bytes=decoded_bytes,
                       output_bytes=output_bytes, outputs=outputs)
        shared.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('gates', 'outputs')}, indent=2))
    except BaseException as error:
        shared.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                     seconds=time.monotonic() - start, sources_consumed=seen, remaining_passes_retired=True, outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

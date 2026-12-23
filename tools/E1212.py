"""Score terminal-word carry at one verified cross-line target."""

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1210 as latent
from tools.E1210 import address, archive, base, common, spaces

OUT = 'results/E1212'
IDENTITY = ('source_index', 'locus', 'page', 'group', 'fold')
DONORS = ('near', 'far')


def readiness(geometry, admitted, split, folds, audit):
    by_locus = {row['locus']: row for row in geometry}
    eligible = {row['locus']: row for row in admitted}
    assert len(by_locus) == len(geometry) and len(eligible) == len(admitted)
    for row in geometry:
        assert row['analysis_role'] == split[row['group']]['split'] == 'train'
        assert row['page'] in split[row['group']]['pages'] and row['fold'] == folds[row['group']]
    previous, following = {}, {}
    for locus, row in by_locus.items():
        if locus in eligible:
            assert all(row[key] == eligible[locus][key] for key in IDENTITY)
        parent_locus = row['predecessor_locus']
        if parent_locus is None:
            continue
        parent = by_locus[parent_locus]
        page, number = locus.rsplit('.', 1)
        parent_page, parent_number = parent_locus.rsplit('.', 1)
        assert page == parent_page and int(number) == int(parent_number) + 1
        assert all(row[key] == parent[key] for key in ('page', 'group', 'fold'))
        if locus in eligible and parent_locus in eligible:
            assert parent_locus not in following
            previous[locus] = parent_locus
            following[parent_locus] = locus
    if audit:
        triples = [[start, mid, following[mid]] for start, mid in following.items() if mid in following]
    else:
        triples = [[previous[mid], mid, end] for end, mid in previous.items() if mid in previous]
    triples.sort(key=lambda t: eligible[t[-1]]['source_index'])
    groups = len({eligible[t[-1]]['group'] for t in triples})
    return dict(triples=triples, n=len(triples), groups=groups, links=len(previous),
                geometry_only=sorted(by_locus.keys() - eligible.keys()),
                admitted_only=sorted(eligible.keys() - by_locus.keys()), ready=len(triples) >= 80 and groups >= 15)


def reference_probability(word, initial, model):
    _, full, ages, hazard = model
    left, right = initial, base.SPACE
    terms = []
    for age, glyph in enumerate(word, 1):
        cell = tuple(address.INDEX[g] for g in (left, right, glyph))
        emit = ages[age][cell] if age in ages else full[cell]
        end = 1.0 if age == base.AGE_CAP else hazard[cell]
        terms.append(emit * (end if age == len(word) else 1 - end))
        left, right = right, glyph
    return math.prod(terms)


def score(target, near, far, probability):
    observed = {key: int(target == word) for key, word in zip(DONORS, (near, far), strict=True)}
    expected = {key: probability(word) for key, word in zip(DONORS, (near, far), strict=True)}
    assert all(0 < p <= 1 for p in expected.values())
    residual = (observed['near'] - observed['far']) - (expected['near'] - expected['far'])
    return dict(observed=observed, expected=expected, residual=residual, equal_donors=near == far)


def evaluate(frame, original, aged, gate, index, audit, budget):
    lines, excluded = base.project(frame, audit)
    by_locus = {line['locus']: line for line in lines}
    admitted = {row['locus']: row for row in aged['rows']}
    assert len(lines) == len(by_locus) == len(admitted) and by_locus.keys() == admitted.keys()
    for line in lines:
        old = admitted[line['locus']]
        assert all(line[key] == old[key] for key in IDENTITY)
    rows, by_group, cached = [], defaultdict(list), {}
    models = {fold: spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
              for fold in range(5)}

    def words(line):
        locus = line['locus']
        if locus not in cached:
            events = line['events']
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert digest == admitted[locus]['event_sha256']
            cached[locus] = common.cut(events, audit)[0]
        return cached[locus]

    for far_locus, near_locus, target_locus in gate['triples']:
        far, near, target = (by_locus[locus] for locus in (far_locus, near_locus, target_locus))
        assert all(far[key] == near[key] == target[key] for key in ('page', 'group', 'fold'))
        fold, group = target['fold'], target['group']
        assert group not in original['folds'][str(fold)]['groups']
        initial = target['events'][0][0][0]

        def probability(word):
            if audit:
                return reference_probability(word, initial, models[fold])
            return 2**latent.anchor_log(word, address.INDEX[initial], models[fold])

        result = score(words(target)[0], words(near)[-1], words(far)[-1], probability)
        row = dict(triple=[far_locus, near_locus, target_locus], group=group, **result)
        rows.append(row)
        by_group[group].append(row)
        budget()
    groups = [dict(group=group, glyphs=len(records), gain_bits=math.fsum(row['residual'] for row in records))
              for group, records in sorted(by_group.items())]
    assert len(rows) == gate['n'] and len(groups) == gate['groups']
    sampler = base.reference_bootstrap if audit else base.bootstrap
    totals = dict(observed={key: sum(row['observed'][key] for row in rows) for key in DONORS},
                  expected={key: math.fsum(row['expected'][key] for row in rows) for key in DONORS},
                  equal_donors=sum(row['equal_donors'] for row in rows))
    return dict(rows=rows, groups=groups, excluded=excluded, totals=totals,
                contrast=sampler(groups, 1212000 + index))


def decide(summaries):
    assert len(summaries) == 2
    if all(row['mean'] > .01 and row['low'] > 0 for row in summaries.values()):
        return 'NEAR_ADVANTAGE'
    if all(row['mean'] < -.01 and row['high'] < 0 for row in summaries.values()):
        return 'FAR_ADVANTAGE'
    if all(row['low'] >= -.01 and row['high'] <= .01 for row in summaries.values()):
        return 'EQUIVALENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1212_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, totals, gates = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(value, base.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        base.write(path, value, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        ages, plans = {}, {}
        for view in base.VIEWS:
            geometry = read(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
            ages[view] = read(f'results/E1198/{phase}/{view}.json.gz')
            plan = readiness(geometry, ages[view]['rows'], split, folds, audit)
            plans[view] = plan
            gates[view] = {key: plan[key] for key in ('n', 'groups', 'links', 'ready')}
            output(f'{view}_geometry', plan)
        outcome = 'UNASSESSABLE_GEOMETRY'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                frame = read(f'results/E1165/v1/{view}/frame.json.gz')
                base.validate_frame(frame, split, folds, base.ALPHABET)
                original = read(f'results/E1193/{phase}/{view}.json.gz')
                result = evaluate(frame, original, ages[view], plans[view], index, audit, budget)
                output(view, result)
                totals[view] = result['totals']
                summaries[view] = result['contrast']['summary']
            assert set(consumed) == set(allowed)
            outcome = decide(summaries)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and gates == producer['gates']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, gates=gates, summaries=summaries,
                       totals=totals, seconds=time.monotonic() - start, sources_consumed=consumed,
                       retired=sorted(set(allowed) - set(consumed)), outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

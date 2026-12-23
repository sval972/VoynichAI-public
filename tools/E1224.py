"""Compare label-format and prose spelling on exact page-length matches."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1210 import archive, base

OUT = 'results/E1224'
VIEWS = ('ZL', 'IT')
ROLES = ('LABEL', 'PROSE')
COUNTS = {'ZL': {'LABEL': 380, 'PROSE': 5751}, 'IT': {'LABEL': 354, 'PROSE': 14406}}
MEASURES = ('role_minus_common', 'label_minus_common', 'role_minus_swapped', 'prose_minus_common')


def project(stream, view, split, folds, audit):
    eligible, excluded, seen, totals = [], [], set(), Counter()
    for raw in stream.splitlines():
        node = json.loads(raw)
        verified = []
        for occurrence in node['incidence']:
            assert occurrence['source_id'] == view and occurrence['token'] == node['token']
            role, group, page = (occurrence[key] for key in ('role', 'physical_group', 'page'))
            assert role in ROLES and split[group]['split'] == 'train' and page in split[group]['pages']
            locus_type = occurrence['locus_type']
            assert locus_type in ({'L0', 'L1', 'Lz'} if role == 'LABEL' else {'P0', 'P1'})
            identity = occurrence['locus_id'], occurrence['token_index']
            assert identity not in seen
            seen.add(identity)
            totals[role] += 1
            row = dict(locus=identity[0], token_index=identity[1], page=page, group=group, fold=folds[group], role=role)
            verified.append((row, occurrence['complete_single_label']))
        units = base.segment(node['token'], audit)
        for row, single in verified:
            if row['role'] == 'LABEL' and not single:
                excluded.append(dict(row, reason='NOT_SINGLE_TOKEN_LABEL'))
            elif units is None:
                excluded.append(dict(row, reason='UNSUPPORTED_UNIT'))
            elif len(units) < 3:
                excluded.append(dict(row, reason='LENGTH_BELOW_THREE'))
            else:
                eligible.append(dict(row, word=tuple(units)))
    assert totals == Counter(COUNTS[view])
    return eligible, excluded


def balance(eligible, excluded, audit):
    ordered = sorted(eligible, key=lambda row: (row['page'], len(row['word']), row['locus'], row['token_index']))
    strata = defaultdict(list)
    for row in ordered:
        strata[row['page'], len(row['word'])].append(row)
    rows, support, glyphs = [], Counter(), Counter()
    for (page, length), stratum in sorted(strata.items()):
        group = stratum[0]['group']
        assert all(row['group'] == group and row['page'] == page for row in stratum)
        counts = Counter(row['role'] for row in stratum)
        size = min(counts[role] for role in ROLES)
        if not size:
            excluded.extend(dict({key: value for key, value in row.items() if key != 'word'},
                                 length=length, reason='NO_SAME_PAGE_LENGTH_COUNTERPART') for row in stratum)
            continue
        weights = {role: F(size, counts[role]) for role in ROLES}
        if audit:
            assert {sum(weights[r['role']] for r in stratum if r['role'] == role) for role in ROLES} == {size}
        support[group] += size
        glyphs[group] += size * (length - 2)
        rows.extend(dict(row, weight=weights[row['role']]) for row in stratum)
    result = dict(effective_words=sum(support.values()), effective_glyphs=sum(glyphs.values()),
                  groups_with_three=sum(n >= 3 for n in support.values()), groups=len(support))
    result['ready'] = result['effective_words'] >= 60 and result['effective_glyphs'] >= 200 and result['groups_with_three'] >= 8
    identities = [dict({key: value for key, value in row.items() if key not in ('word', 'weight')},
                       weight=str(row['weight']), length=len(row['word'])) for row in rows]
    return rows, dict(result, support_by_group=dict(support), glyphs_by_group=dict(glyphs),
                      identities=identities, excluded=excluded)


def events(word, audit):
    if audit:
        return [(word[i-2], word[i-1], min(len(word)-i, 5), word[i]) for i in range(2, len(word))]
    return [(a, b, min(len(word)-i, 5), c) for i, (a, b, c) in enumerate(zip(word, word[1:], word[2:]), 2)]


def fit(rows, audit):
    by_role = defaultdict(Counter)
    if audit:
        counts = defaultdict(F)
        for row in rows:
            counts[row['role'], row['word']] += row['weight']
        entries = [(role, word, weight) for (role, word), weight in counts.items()]
    else:
        entries = [(row['role'], row['word'], row['weight']) for row in rows]
    for role, word, weight in entries:
        for left, right, age, glyph in events(word, audit):
            by_role[role, left, right, age][glyph] += weight
    pooled, pair, global_counts = defaultdict(Counter), defaultdict(Counter), Counter()
    for (_, left, right, age), counts in by_role.items():
        pooled[left, right, age].update(counts)
        pair[left, right].update(counts)
        global_counts.update(counts)
    global_mass = sum(global_counts.values()) + F(len(base.UNITS), 2)

    def shrink(counts, glyph, prior, strength):
        return (counts[glyph] + strength*prior) / (sum(counts.values()) + strength)

    @lru_cache(maxsize=None)
    def probability(role, left, right, age, glyph):
        prior = (global_counts[glyph] + F(1, 2)) / global_mass
        local = shrink(pair[left, right], glyph, prior, 4)
        common = shrink(pooled[left, right, age], glyph, local, 4)
        return common if role == 'COMMON' else shrink(by_role[role, left, right, age], glyph, common, 8)

    return probability


def evaluate(rows, index, audit, budget):
    by_group = defaultdict(list)
    fits = {}
    for fold in range(5):
        training = [row for row in rows if row['fold'] != fold]
        query = [row for row in rows if row['fold'] == fold]
        train_groups = sorted({row['group'] for row in training})
        assert not set(train_groups) & {row['group'] for row in query}
        assert training or not query
        probability = fit(training, audit)
        fits[str(fold)] = dict(groups=train_groups, words=len(training),
                               effective_words=str(sum(row['weight'] for row in training)))
        for row in query:
            role = row['role']
            wrong = ROLES[1-ROLES.index(role)]
            original, swapped = [], []
            for event in events(row['word'], audit):
                common, correct, other = [probability(name, *event) for name in ('COMMON', role, wrong)]
                if audit:
                    original.append(math.log2(float(correct))-math.log2(float(common)))
                    swapped.append(math.log2(float(correct))-math.log2(float(other)))
                else:
                    original.append(math.log2(float(correct/common)))
                    swapped.append(math.log2(float(correct/other)))
            by_group[row['group']].append((role, len(original)*row['weight'],
                                           math.fsum(original)*float(row['weight']), math.fsum(swapped)*float(row['weight'])))
        budget()
    summaries = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for measure in MEASURES:
        groups = []
        for group, records in sorted(by_group.items()):
            subset = [row for row in records if (measure != 'label_minus_common' or row[0] == 'LABEL')
                      and (measure != 'prose_minus_common' or row[0] == 'PROSE')]
            denom = sum(row[1] for row in subset)
            assert denom > 0
            column = 3 if measure == 'role_minus_swapped' else 2
            groups.append(dict(group=group, glyphs=float(denom), gain_bits=math.fsum(row[column] for row in subset)))
        summaries[measure] = dict(groups=groups, bootstrap=sampler(groups, 1224000 + index))
    return dict(contrasts=summaries, fits=fits)


def decide(summaries):
    required = [view[key] for view in summaries.values() for key in MEASURES[:3]]
    return 'FORMAT_ADVANTAGE' if all(row['mean'] > .005 and row['low'] > 0 for row in required) else 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1224_registration.json')
    assert set(reg['sources']) == {f'results/E368/v1/{view}_all_surface_nodes.jsonl.gz' for view in VIEWS}
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path == 'results/E368/report_artifact_manifest.json' or path.startswith(
            ('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, gates, prepared = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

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
        for view in VIEWS:
            path = f'results/E368/v1/{view}_all_surface_nodes.jsonl.gz'
            assert path not in consumed
            consumed.append(path)
            eligible, excluded = project(archive.read_once(path, reg['sources'][path]), view, split, folds, audit)
            prepared[view], gate = balance(eligible, excluded, audit)
            gates[view] = {key: gate[key] for key in ('effective_words', 'effective_glyphs', 'groups_with_three', 'groups', 'ready')}
            output(f'{view}_readiness', gate)
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(VIEWS):
                result = evaluate(prepared[view], index, audit, budget)
                summaries[view] = {key: value['bootstrap']['summary'] for key, value in result['contrasts'].items()}
                output(view, result)
            outcome = decide(summaries)
        assert set(consumed) == set(reg['sources'])
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and gates == producer['gates']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, gates=gates,
                       seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

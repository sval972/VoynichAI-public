"""Score fixed immediate and two-back duplication against the position model."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1192 as address, E1194 as archive, E1204 as spaces, E1205 as counts

OUT = 'results/E1207'
RATE = Fraction(1, 128)
CONTRASTS = {'near_minus_base': ('near', 'base'), 'near_minus_far': ('near', 'far'), 'far_minus_base': ('far', 'base')}


def cut(events, audit):
    if audit:
        boundaries = [0, *(i + 1 for i, (_, _, stop) in enumerate(events) if stop)]
        assert boundaries[-1] == len(events)
        return [tuple(e[0][2] for e in events[a:b]) for a, b in zip(boundaries, boundaries[1:])], boundaries
    words, boundaries, current = [], [0], []
    for i, (cell, age, stop) in enumerate(events, 1):
        current.append(cell[2])
        assert age == len(current)
        if stop:
            words.append(tuple(current))
            boundaries.append(i)
            current = []
    assert not current
    return words, boundaries


def mixture(log_base, matches, rate, audit):
    if not rate:
        return log_base
    base_term = log_base + (math.log2(1 - rate) if audit else math.log1p(-rate) / math.log(2))
    if not matches:
        return base_term
    copy_term = math.log2(rate)
    if audit:
        high, low = max(base_term, copy_term), min(base_term, copy_term)
        return high + math.log2(1 + 2**(low - high))
    return float(np.logaddexp2(base_term, copy_term))


def score_words(words, log_probs, audit):
    assert len(words) == len(log_probs) and len(words) >= 2
    scores = {'base': math.fsum(log_probs)}
    diagnostics = {}
    for model, lag in (('near', 1), ('far', 2)):
        terms = list(log_probs[:2])
        matches = 0
        gain_matches = []
        for i in range(2, len(words)):
            same = words[i] == words[i - lag]
            term = mixture(log_probs[i], same, RATE, audit)
            terms.append(term)
            matches += same
            if same:
                gain_matches.append(term - log_probs[i])
        scores[model] = math.fsum(terms)
        diagnostics[model] = dict(matches=matches, match_gain=math.fsum(gain_matches),
                                  nonmatch_cost=(len(words) - 2 - matches) * math.log2(1 - RATE))
        assert abs(scores[model] - scores['base'] - diagnostics[model]['match_gain'] - diagnostics[model]['nonmatch_cost']) < 1e-9
    return scores, diagnostics


def prepare(frame, count_archive, audit):
    lines, excluded = base.project(frame, audit)
    assert excluded == count_archive['excluded']
    prior = {r['source_index']: r for r in count_archive['records']}
    assert len(prior) == len(lines)
    groups = Counter({line['group']: 0 for line in lines})
    for line in lines:
        events = line['events']
        old = prior[line['source_index']]
        words, ends = cut(events, audit)
        assert len(words) == line['supplied_tail_words'] == old['original_count_audit_only']
        assert all(old[key] == line[key] for key in ('group', 'locus'))
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old['event_sha256']
        line.update(words=words, ends=ends, event_sha256=digest)
        groups[line['group']] += len(words) - 2
    total, enough = sum(groups.values()), sum(n >= 10 for n in groups.values())
    return lines, dict(excluded=excluded, opportunities=total, groups_with_ten=enough, by_group=dict(groups),
                       ready=total >= 600 and enough >= 20)


def evaluate(lines, original, aged, count_archive, index, audit, budget):
    observed = {r['source_index']: r for r in aged['rows']}
    by_group, rows = defaultdict(list), []
    for fold in range(5):
        query = [r for r in lines if r['fold'] == fold]
        assert not {r['group'] for r in query} & set(original['folds'][str(fold)]['groups'])
        model = spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        for line in query:
            old = observed[line['source_index']]
            assert old['event_sha256'] == line['event_sha256']
            events = line['events']
            initial = address.INDEX[events[0][0][0]]
            glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
            cont, stop = spaces.weights(glyphs, initial, *model)
            terms = [math.log2((stop if ends else cont)[i, 2, age - 1]) for i, (_, age, ends) in enumerate(events)]
            word_logs = [math.fsum(terms[a:b]) for a, b in zip(line['ends'], line['ends'][1:])]
            assert abs(math.fsum(word_logs) - old['glyph_bits'][2] - old['stop_bits']) < 2e-8
            scores, diagnostics = score_words(line['words'], word_logs, audit)
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'], fold=fold,
                       glyphs=len(events), words=len(word_logs), opportunities=len(word_logs) - 2,
                       event_sha256=line['event_sha256'], scores=scores, diagnostics=diagnostics)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    fitted = {row['fold']: Fraction(row['mu']) for row in count_archive['count_fits']}
    groups = []
    for group, records in sorted(by_group.items()):
        prior = counts.true_count_prior([r['words'] for r in records], fitted[records[0]['fold']])
        joint = {name: prior + math.fsum(r['scores'][name] for r in records) for name in ('base', 'near', 'far')}
        groups.append(dict(group=group, glyphs=sum(r['glyphs'] for r in records), count_prior_bits=prior, joint_bits=joint,
                           gains={name: math.fsum(r['scores'][hi] - r['scores'][lo] for r in records)
                                  for name, (hi, lo) in CONTRASTS.items()}))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {key: sampler([dict(group=r['group'], glyphs=r['glyphs'], gain_bits=r['gains'][key])
                               for r in groups], 1207000 + index) for key in CONTRASTS}
    totals = dict(lines=len(rows), glyphs=sum(r['glyphs'] for r in rows), words=sum(r['words'] for r in rows),
                  opportunities=sum(r['opportunities'] for r in rows),
                  matches={name: sum(r['diagnostics'][name]['matches'] for r in rows) for name in ('near', 'far')},
                  contributions={name: {key: math.fsum(r['diagnostics'][name][key] for r in rows)
                                        for key in ('match_gain', 'nonmatch_cost')} for name in ('near', 'far')})
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1207_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1) and Fraction(reg['rate']) == RATE
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        for path, digest in old['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, gates, summaries, totals = [], {}, {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(result, base.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            original, aged, count_archive = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198', 'E1205')]
            lines, readiness = prepare(frame, count_archive, audit)
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert (len(lines), len({r['group'] for r in lines}), sum(len(r['events']) for r in lines)) == expected
            prepared[view] = lines, original, aged, count_archive
            gates[view] = {key: readiness[key] for key in ('ready', 'opportunities', 'groups_with_ten')}
            output(f'{view}_readiness', readiness)
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for i, view in enumerate(base.VIEWS):
                result = evaluate(*prepared[view], i, audit, budget)
                assert result['totals']['opportunities'] == gates[view]['opportunities']
                output(view, result)
                totals[view] = result['totals']
                summaries[view] = {k: v['summary'] for k, v in result['contrasts'].items()}
            required = [v[k] for v in summaries.values() for k in ('near_minus_base', 'near_minus_far')]
            outcome = 'IMMEDIATE_DUPLICATE_ADVANTAGE' if all(r['mean'] > .005 and r['low'] > 0 for r in required) else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, old['summaries'], 'summaries')
            assert outcome == old['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, totals=totals,
                       gates=gates, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

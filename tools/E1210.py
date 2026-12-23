"""Compare a shared latent line word with independent redraws and no copy."""

from collections import defaultdict
from fractions import Fraction
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1207 as common
from tools.E1207 import address, archive, base, counts, spaces

OUT = 'results/E1210'
RATE = Fraction(1, 12)
CONTRASTS = {'shared_minus_base': ('shared', 'base'), 'shared_minus_redraw': ('shared', 'redraw'),
             'redraw_minus_base': ('redraw', 'base')}


def logsum(terms):
    peak = max(terms)
    return peak + math.log2(math.fsum(2**(term - peak) for term in terms))


def score_words(words, base_logs, prior_logs, rate, audit):
    assert len(words) == len(base_logs) and set(words) == prior_logs.keys()
    baseline = math.fsum(base_logs)
    mass = math.fsum(2**value for value in prior_logs.values())
    assert 0 <= mass <= 1 + 1e-12 and 0 <= rate < 1
    if rate == 0:
        return dict(base=baseline, redraw=baseline, shared=baseline), mass
    other = math.log2(1 - mass) if mass < 1 else -math.inf
    off = math.log1p(-float(rate)) / math.log(2)
    on = math.log2(rate)
    if audit:
        posterior = [*prior_logs.values(), other]
        buckets = {word: i for i, word in enumerate(prior_logs)}
        shared_terms, redraw_terms = [], []
        for word, log_base in zip(words, base_logs, strict=True):
            background = log_base + off
            match = logsum([background, on])
            redraw_terms.append(logsum([background, on + prior_logs[word]]))
            unnormalized = [p + background for p in posterior]
            index = buckets[word]
            unnormalized[index] = posterior[index] + match
            prediction = logsum(unnormalized)
            posterior = [value - prediction for value in unnormalized]
            shared_terms.append(prediction)
        shared = math.fsum(shared_terms)
    else:
        boosts = defaultdict(list)
        redraw_terms = []
        for word, log_base in zip(words, base_logs, strict=True):
            background = log_base + off
            boosts[word].append(float(np.logaddexp2(0, on - background)))
            redraw_terms.append(float(np.logaddexp2(background, on + prior_logs[word])))
        terms = [prior_logs[word] + math.fsum(values) for word, values in boosts.items()]
        shared = baseline + len(words) * off + float(np.logaddexp2.reduce([other, *terms]))
    return dict(base=baseline, redraw=math.fsum(redraw_terms), shared=shared), mass


def anchor_log(word, initial, model):
    cont, stop = spaces.weights([address.INDEX[glyph] for glyph in word], initial, *model)
    last = len(word) - 1
    return math.fsum(math.log2((stop if i == last else cont)[i, 2, i]) for i in range(len(word)))


def evaluate(lines, original, aged, count_archive, index, audit, budget):
    observed = {row['source_index']: row for row in aged['rows']}
    assert len(observed) == len(lines)
    by_group, rows = defaultdict(list), []
    for fold in range(5):
        query = [line for line in lines if line['fold'] == fold]
        assert not {line['group'] for line in query} & set(original['folds'][str(fold)]['groups'])
        model = spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        for line in query:
            old = observed[line['source_index']]
            assert all(old[key] == line[key] for key in ('group', 'locus', 'fold', 'event_sha256'))
            events = line['events']
            initial = address.INDEX[events[0][0][0]]
            glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
            cont, stop = spaces.weights(glyphs, initial, *model)
            terms = [math.log2((stop if ends else cont)[i, 2, age - 1])
                     for i, (_, age, ends) in enumerate(events)]
            word_logs = [math.fsum(terms[a:b]) for a, b in zip(line['ends'], line['ends'][1:])]
            prior_logs = {word: anchor_log(word, initial, model) for word in dict.fromkeys(line['words'])}
            assert abs(prior_logs[line['words'][0]] - word_logs[0]) < 1e-12
            scores, mass = score_words(line['words'], word_logs, prior_logs, RATE, audit)
            assert abs(scores['base'] - old['glyph_bits'][2] - old['stop_bits']) < 2e-8
            assert max(scores.values()) <= 0
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'], fold=fold,
                       glyphs=len(events), words=len(word_logs), distinct_words=len(prior_logs),
                       event_sha256=line['event_sha256'], scores=scores, observed_anchor_prior_mass=mass)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    fitted = {row['fold']: Fraction(row['mu']) for row in count_archive['count_fits']}
    archived = {row['group']: row for row in count_archive['groups']}
    assert set(archived) == set(by_group)
    groups = []
    for group, records in sorted(by_group.items()):
        old = archived[group]
        assert {row['fold'] for row in records} == {old['fold']}
        prior = counts.true_count_prior([row['words'] for row in records], fitted[old['fold']])
        glyphs = sum(row['glyphs'] for row in records)
        assert (len(records), glyphs) == (old['lines'], old['glyphs'])
        assert abs(prior - old['true_count_prior']) < 2e-8
        joint = {name: prior + math.fsum(row['scores'][name] for row in records)
                 for name in ('base', 'redraw', 'shared')}
        gains = {key: math.fsum(row['scores'][hi] - row['scores'][lo] for row in records)
                 for key, (hi, lo) in CONTRASTS.items()}
        groups.append(dict(group=group, glyphs=glyphs, count_prior_bits=prior, joint_bits=joint, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {key: sampler([dict(group=row['group'], glyphs=row['glyphs'], gain_bits=row['gains'][key])
                               for row in groups], 1210000 + index) for key in CONTRASTS}
    totals = dict(lines=len(rows), glyphs=sum(row['glyphs'] for row in rows), groups=len(groups),
                  words=sum(row['words'] for row in rows),
                  lines_with_repeats=sum(row['distinct_words'] < row['words'] for row in rows))
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1210_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert Fraction(reg['rate']) == RATE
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
    consumed, outputs, summaries, totals = [], {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            original, aged, count_archive = [read(f'results/{study}/{phase}/{view}.json.gz')
                                            for study in ('E1193', 'E1198', 'E1205')]
            lines, readiness = common.prepare(frame, count_archive, audit)
            result = evaluate(lines, original, aged, count_archive, index, audit, budget)
            result['excluded'] = readiness['excluded']
            totals[view] = result['totals']
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert tuple(totals[view][key] for key in ('lines', 'groups', 'glyphs')) == expected
            summaries[view] = {key: value['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        required = [view[key] for view in summaries.values() for key in ('shared_minus_base', 'shared_minus_redraw')]
        outcome = 'SHARED_ADVANTAGE' if all(row['mean'] > .005 and row['low'] > 0 for row in required) else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, totals=totals,
                       seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

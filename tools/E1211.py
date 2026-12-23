"""Forecast exact short-lag recurrence from paid prefixes under frozen laws."""

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1210 as latent
from tools.E1210 import address, archive, base, common, spaces

OUT = 'results/E1211'
RATE = latent.RATE
MODELS = ('base', 'redraw', 'shared')
LAGS = (('near', 1), ('far', 2))


def forecasts(words, initial, log_word, rate, audit):
    """Yield per-lag probabilities before learning each target."""
    context = initial
    prior_logs, boosts, paid_logs = {}, {}, []
    weight = float(rate)
    background = math.log1p(-weight) / math.log(2)
    copy = math.log2(weight) if weight else -math.inf
    for i, word in enumerate(words):
        if i >= 2:
            if audit:
                prefix = words[:i]
                previous, _ = latent.score_words(prefix, paid_logs, prior_logs, rate, True)
            else:
                mass = math.fsum(2**value for value in prior_logs.values())
                assert mass <= 1 + 1e-12
                other = math.log2(1 - mass) if mass < 1 else -math.inf
                posterior = {key: prior_logs[key] + boost for key, boost in boosts.items()}
                normalizer = latent.logsum([other, *posterior.values()])
            prediction = {}
            for name, lag in LAGS:
                donor = words[i - lag]
                base_log = log_word(donor, context)
                if audit:
                    proposed, _ = latent.score_words([*prefix, donor], [*paid_logs, base_log], prior_logs, rate, True)
                    terms = {model: proposed[model] - previous[model] for model in MODELS}
                else:
                    off = background + base_log
                    terms = dict(base=base_log, redraw=np.logaddexp2(off, copy + prior_logs[donor]),
                                 shared=np.logaddexp2(off, copy + posterior[donor] - normalizer))
                probabilities = {model: 2**float(logp) for model, logp in terms.items()}
                assert all(0 <= value <= 1 + 1e-12 for value in probabilities.values())
                prediction[name] = dict(observed=int(word == donor), probabilities=probabilities)
            yield prediction
        if word not in prior_logs:
            prior_logs[word] = log_word(word, initial)
        actual = log_word(word, context)
        if audit:
            paid_logs.append(actual)
        else:
            boost = float(np.logaddexp2(0, copy - background - actual))
            boosts[word] = boosts.get(word, 0.0) + boost
        context = word[-1]


def evaluate(frame, original, aged, old, match_totals, index, audit, budget):
    lines, excluded = base.project(frame, audit)
    assert excluded == old['excluded']
    prior = {row['source_index']: row for row in old['rows']}
    assert len(lines) == len(prior)
    rows, by_group = [], defaultdict(list)
    for fold in range(5):
        query = [line for line in lines if line['fold'] == fold]
        assert not {line['group'] for line in query} & set(original['folds'][str(fold)]['groups'])
        model = spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        for line in query:
            source = prior[line['source_index']]
            assert all(source[key] == line[key] for key in ('group', 'locus', 'fold'))
            events = line['events']
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert digest == source['event_sha256'] and len(events) == source['glyphs']
            words, _ = common.cut(events, audit)
            assert len(words) == source['words'] == line['supplied_tail_words']
            initial = events[0][0][0]
            cache = {}

            def log_word(word, context):
                key = word, context
                if key not in cache:
                    cache[key] = latent.anchor_log(word, address.INDEX[context], model)
                return cache[key]

            targets = list(forecasts(words, initial, log_word, RATE, audit))
            assert len(targets) == len(words) - 2
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'],
                       fold=fold, event_sha256=digest, targets=targets)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    groups = []
    for group, records in sorted(by_group.items()):
        targets = [target for row in records for target in row['targets']]
        observed = {lag: sum(t[lag]['observed'] for t in targets) for lag, _ in LAGS}
        expected = {lag: {model: math.fsum(t[lag]['probabilities'][model] for t in targets)
                          for model in MODELS} for lag, _ in LAGS}
        groups.append(dict(group=group, lines=len(records), opportunities=len(targets),
                           observed=observed, expected=expected))
    totals = dict(lines=len(rows), groups=len(groups), opportunities=sum(r['opportunities'] for r in groups),
                  observed={lag: sum(r['observed'][lag] for r in groups) for lag, _ in LAGS},
                  expected={lag: {model: math.fsum(r['expected'][lag][model] for r in groups) for model in MODELS}
                            for lag, _ in LAGS})
    assert all(totals[key] == match_totals[key] for key in ('lines', 'opportunities', 'observed'))
    assert totals['groups'] == old['totals']['groups'] and totals['lines'] == old['totals']['lines']
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {lag: {model: sampler([dict(group=r['group'], glyphs=r['lines'],
                                            gain_bits=r['observed'][lag] - r['expected'][lag][model])
                                       for r in groups], 1211000 + index) for model in MODELS}
                 for lag, _ in LAGS}
    return dict(excluded=excluded, rows=rows, groups=groups, totals=totals, contrasts=contrasts)


def decide(summaries):
    cells = [cell for view in summaries.values() for cell in view.values()]

    def under(row):
        return row['mean'] > .01 and row['low'] > 0

    if all(under(cell['base']) and under(cell['redraw']) and
           cell['shared']['low'] >= -.01 and cell['shared']['high'] <= .01 for cell in cells):
        return 'REPAIR'
    if all(under(cell['shared']) for cell in cells):
        return 'PERSISTENT_DEFICIT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1211_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert reg['rate'] == str(RATE)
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
        old_totals = base.load('data/metadata/E1208_exposure_and_closure.json')[phase]['totals']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            original, aged, old = [read(f'results/{study}/{phase}/{view}.json.gz')
                                   for study in ('E1193', 'E1198', 'E1210')]
            result = evaluate(frame, original, aged, old, old_totals[view], index, audit, budget)
            totals[view] = result['totals']
            summaries[view] = {lag: {model: summary['summary'] for model, summary in contrasts.items()}
                               for lag, contrasts in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decide(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            base.near(totals, producer['totals'], 'totals')
            assert outcome == producer['outcome']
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

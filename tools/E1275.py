"""Single-cut odds under common count and word laws."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from math import comb, exp, fsum, isfinite, log
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1237 as paired, E1238 as complete
from tools.E1268 import archive

base, masks, opened = paired.base, paired.masks, paired.opened
OUT = 'results/E1275'
EXPECTED = (470, 52, 22, 50)
LOG2 = log(2)
METRICS = ('increment', 'word_odds', 'count_odds', 'posterior_count_ratio',
           'word_placement_ratio', 'uniform_placement_ratio')


def mask_count(length, words, cap, audit):
    if not 1 <= words <= length <= words*cap:
        return 0
    if audit:
        previous = [1]+[0]*length
        for _ in range(words):
            sums = [0, *accumulate(previous)]
            previous = [sums[i]-sums[max(0, i-cap)] for i in range(length+1)]
        return previous[length]
    return sum((-1)**j*comb(words, j)*comb(length-1-j*cap, words-1)
               for j in range(min(words, (length-words)//cap)+1))


def prepare(frames, audit, expected):
    pairs, result = paired.matched_lines(frames, audit)
    old = result.pop('support')
    by_group, fit_lines, query_groups = defaultdict(list), [], set()
    dispositions = Counter()
    for left, right, disputed in pairs:
        fold = left['fold']
        group = left['group']
        cuts = [list(accumulate(masks.control.word_lengths(row, audit)))[:-1] for row in (left, right)]
        target = None
        if not disputed:
            assert cuts[0] == cuts[1]
            fit_lines.append(left)
            dispositions['AGREED'] += 1
        else:
            z, i = map(set, cuts)
            assert bool(z-i) != bool(i-z)
            bigger = 0 if z-i else 1
            extra = sorted(set(cuts[bigger])-set(cuts[1-bigger]))
            if len(extra) == 1:
                target = dict(extra_view=base.VIEWS[bigger], extra_cut=extra[0], inserted=cuts[bigger],
                              omitted=cuts[1-bigger], source_indices=[left['source_index'], right['source_index']])
                dispositions[base.VIEWS[bigger]] += 1
                query_groups.add(group)
            else:
                assert len(extra) == 2
                dispositions['TWO_CUT_DISPUTE'] += 1
        by_group[fold, group].append((left, target))
    n_queries = sum(dispositions[v] for v in base.VIEWS)
    assert tuple(old[k] for k in ('matched', 'disputes', 'groups'))+(n_queries,) == expected
    fit_counts = [sum(r['fold'] != fold for r in fit_lines) for fold in range(5)]
    support = dict(matched=old['matched'], disputes=old['disputes'], query_lines=n_queries,
                   query_groups=len(query_groups), dispositions=dict(dispositions), fit_counts=fit_counts,
                   passes=n_queries >= 40 and len(query_groups) >= 15 and min(fit_counts) >= 100)
    result['support'] = support
    return result, by_group, fit_lines


def spectrum(table, audit):
    weights, opening = table[:, :, None], table[0, :]
    raw = opened.suffix_spectra(weights, opening)[0] if audit else opened.prefix_spectrum(weights, opening)
    return raw[0, :-1]


def odds(length, cuts, posterior, line_spectrum, fixed, audit):
    counts = [len(row)+1 for row in cuts]
    assert counts[0] == counts[1]+1 and counts[1] >= 3
    counts_p = [float(posterior[k-3]) for k in counts]
    word = [joint-float(line_spectrum[k-3]) for joint, k in zip(fixed, counts, strict=True)]
    opportunities = [mask_count(length, k, base.AGE_CAP, audit) for k in counts]
    uniform = [-log(n) for n in opportunities]
    assert all(isfinite(p) and p <= 1e-8 for p in (*counts_p, *word, *uniform))
    models = {key: [p+q for p, q in zip(counts_p, placement, strict=True)]
              for key, placement in (('word', word), ('count', uniform))}
    restricted = {}
    for key, pair in models.items():
        total = float(np.logaddexp(*pair))
        assert total <= 1e-8
        restricted[key] = [exp(x-total) for x in pair]
        assert abs(sum(restricted[key])-1) < 1e-10

    def diff(xs):
        return (xs[0]-xs[1])/LOG2

    metrics = dict(word_odds=diff(models['word']), count_odds=diff(models['count']),
                   posterior_count_ratio=diff(counts_p), word_placement_ratio=diff(word),
                   uniform_placement_ratio=diff(uniform))
    metrics['increment'] = metrics['word_odds']-metrics['count_odds']
    for key, component in (('word_odds', 'word_placement_ratio'), ('count_odds', 'uniform_placement_ratio')):
        assert abs(metrics[key]-metrics['posterior_count_ratio']-metrics[component]) < 1e-9
    assert abs(metrics['increment']-(diff(word)-diff(uniform))) < 1e-9
    return dict(metrics=metrics, log_mask_probability_bits={k: [p/LOG2 for p in v] for k, v in models.items()},
                alternative_probability=restricted, counts=counts, count_opportunities=opportunities)


def evaluate(result, by_group, fit_lines, audit, budget):
    models, fit_log = {}, []
    for fold in range(5):
        lines = [r for r in fit_lines if r['fold'] != fold]
        mu = Fraction(sum(r['supplied_tail_words']-2 for r in lines), len(lines))
        assert mu > 0
        groups = {r['group'] for r in lines}
        models[fold] = masks.refit(lines, audit), mu, groups
        fit_log.append(dict(fold=fold, mu=str(mu), groups=sorted(groups), lines=len(lines)))
    scored, group_rows = [], []
    for (fold, group), rows in sorted(by_group.items()):
        if all(target is None for _, target in rows):
            continue
        model, mu, fit_groups = models[fold]
        assert group not in fit_groups
        tables = [complete.segment_table(row['glyphs'], model, audit) for row, _ in rows]
        spectra = [spectrum(table, audit) for table in tables]
        evidence, count_posterior = opened.outside_posteriors(spectra, mu, audit)
        group_scores = []
        for (row, query), table, line_spectrum, posterior in zip(rows, tables, spectra, count_posterior, strict=True):
            if query is None:
                continue
            glyphs = row['glyphs']
            cuts = [query['inserted'], query['omitted']]
            if audit:
                _, full, _, hazard = model
                lengths = [[b-a for a, b in zip([0, *mask], [*mask, len(glyphs)], strict=True)] for mask in cuts]
                fixed = [masks.fixed_mask_log(glyphs, ls, full, hazard, base.AGE_CAP, True) for ls in lengths]
            else:
                fixed = [complete.path_log(table, mask) for mask in cuts]
            details = odds(len(glyphs), cuts, posterior, line_spectrum, fixed, audit)
            ident = {k: row[k] for k in ('locus', 'page', 'group', 'fold')}
            scored.append(dict(ident, **query, **details))
            group_scores.append(details['metrics'])
        group_rows.append(dict(group=group, fold=fold, companion_lines=len(rows), query_lines=len(group_scores),
                               evidence_bits=evidence/LOG2,
                               sums={key: fsum(r[key] for r in group_scores) for key in METRICS}))
        budget()
    assert len(scored) == result['support']['query_lines']
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in METRICS:
        data = [dict(group=r['group'], glyphs=r['query_lines'], gain_bits=r['sums'][key]) for r in group_rows]
        contrasts[key] = sampler(data, 1275000)
    preference = {}
    for view in base.VIEWS:
        subset = [r['metrics'] for r in scored if r['extra_view'] == view]
        preference[view] = dict(n=len(subset), word_favors_insert=sum(r['word_odds'] > 1e-10 for r in subset),
                                count_favors_insert=sum(r['count_odds'] > 1e-10 for r in subset),
                                reversals=sum((r['word_odds'] > 1e-10 and r['count_odds'] < -1e-10) or
                                              (r['word_odds'] < -1e-10 and r['count_odds'] > 1e-10) for r in subset))
    result.update(scored=scored, groups=group_rows, fits=fit_log, contrasts=contrasts, preference=preference)
    return {key: value['summary'] for key, value in contrasts.items()}


def decide(summary):
    row = summary['increment']
    if row['mean'] > .25 and row['low'] > 0:
        return 'WORD_FAVORS_INSERTION'
    if row['mean'] < -.25 and row['high'] < 0:
        return 'WORD_FAVORS_OMISSION'
    return 'UNRESOLVED'


def run(audit, read, budget, expected=EXPECTED):
    result, groups, fitting = prepare([read(view) for view in base.VIEWS], audit, expected)
    summary = evaluate(result, groups, fitting, audit, budget) if result['support']['passes'] else {}
    outcome = decide(summary) if summary else 'UNASSESSABLE_SINGLE_CUT_SUPPORT'
    return dict(outcome=outcome, results={'paired': result}, summaries=summary)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1275_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert not reg['archives'][phase]
    allowed = reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'single-cut odds')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)

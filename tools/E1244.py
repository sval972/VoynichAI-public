"""Test leading-q placement with exactly one y-ending flank."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import conditional_layout as fixed
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights
from src.statistics.q_prefix_conditioning import holm, rational
from tools import E1240 as native

base, opened = native.base, native.opened
OUT = 'results/E1244'
CELLS = fixed.CELLS


def prepare(frame, audit):
    occurrences, excluded = native.project(frame, audit)
    by_word = {(row['source_index'], row['position']): row['word'] for row in occurrences}
    pages = {row['source_index']: row['page'] for row in frame}
    ledgers, strata = [], {}
    for row in occurrences:
        word = row['word']
        leading = word[0] == 'q'
        skeleton = word[1:] if leading else word
        previous = row['previous'] == 'y'
        following_word = by_word.get((row['source_index'], row['position']+1))
        assert row['terminal'] == (following_word is None)
        following = None if following_word is None else following_word[-1] == 'y'
        status = ('EMPTY_BASE' if not skeleton else 'TERMINAL' if following is None
                  else 'CONCORDANT' if previous == following else 'DISCORDANT')
        role = 'SECOND' if row['position'] == 1 else 'INTERIOR'
        page = pages[row['source_index']]
        ledgers.append(dict(native.occurrence_id(row), page=page, role=role, q=leading,
                            previous_y=previous, following_y=following, status=status))
        if status != 'DISCORDANT':
            continue
        assert word[-1] == skeleton[-1]
        key = page, skeleton, role
        record = strata.setdefault(key, dict(group=row['group'], counts=Counter()))
        assert record['group'] == row['group']
        cell = ('last_' if previous else 'interior_') + ('m' if leading else 'r')
        record['counts'][cell] += 1
    formatted = []
    for key, row in sorted(strata.items()):
        counts = {cell: row['counts'][cell] for cell in CELLS}
        n = sum(counts.values())
        q = counts['interior_m']+counts['last_m']
        before = counts['last_r']+counts['last_m']
        variable = 0 < q < n and 0 < before < n
        formatted.append(dict(key=key, group=row['group'], n=n, counts=counts, variable=variable))
    live = [row for row in formatted if row['variable']]
    n = sum(row['n'] for row in live)
    groups = len({row['group'] for row in live})
    support = dict(discordant=sum(row['n'] for row in formatted), variable=n, strata=len(live), groups=groups,
                   passes=n >= 30 and len(live) >= 6 and groups >= 4)
    return dict(ledger=ledgers, strata=formatted, excluded=excluded, support=support)


def ratio(law, count, observed):
    return law**observed/sum(p*law**a for a, p in count)


def score(strata, audit):
    aggregate = {0: Fraction(1)}
    preceding, following = Fraction(1), Fraction(1)
    observed = 0
    for row in strata:
        c = row['counts']
        a = c['last_m']
        if audit:
            masses = recurrence_weights(row['n'], c['last_r']+a, c['interior_m']+a)
        else:
            start, weights, den, _ = fixed.distribution(c)
            masses = [(start+i, Fraction(w, den)) for i, w in enumerate(weights)]
        observed += a
        preceding *= ratio(Fraction(2), masses, a)
        following *= ratio(Fraction(1, 2), masses, a)
        next_mass = defaultdict(Fraction)
        for x, p in aggregate.items():
            for y, q in masses:
                next_mass[x+y] += p*q
        aggregate = next_mass
    assert sum(aggregate.values()) == 1
    expected = sum(a*p for a, p in aggregate.items())
    upper = sum(p for a, p in aggregate.items() if a >= observed)
    lower = sum(p for a, p in aggregate.items() if a <= observed)
    return dict(observed=observed, expected=rational(expected), excess=rational(observed-expected),
                upper_tail=rational(upper), lower_tail=rational(lower),
                preceding_or2=rational(preceding), following_or2=rational(following),
                preceding_vs_following=rational(preceding/following),
                distribution=[dict(count=k, mass=rational(v)) for k, v in sorted(aggregate.items())])


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1244_registration.json')
    assert reg['sources'] == base.SOURCES and not reg['archives'][phase]
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, results = [], {}, {}
    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            assert path in reg['sources'] and path not in consumed
            consumed.append(path)
            frame = json.loads(opened.archive.read_once(path, reg['sources'][path]))
            base.validate_frame(frame, split, folds, base.ALPHABET)
            results[view] = prepare(frame, audit)
        outcome, summaries = 'UNASSESSABLE_FLANK_SUPPORT', {}
        if all(value['support']['passes'] for value in results.values()):
            for value in results.values():
                value['effect'] = score(value['strata'], audit)
            outcome = summarize(results)
            summaries = {view: {k: v for k, v in result['effect'].items() if k != 'distribution'}
                         for view, result in results.items()}
        for view, result in results.items():
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            assert time.monotonic()-start < 300 and (ROOT/path).stat().st_size < 16*1024**2
        assert set(consumed) == set(reg['sources'])
        support = {view: value['support'] for view, value in results.items()}
        if audit:
            assert outcome == producer['outcome'] and support == producer['support']
            base.near(summaries, producer['summaries'], 'summaries')
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, support=support,
                       summaries=summaries, seconds=time.monotonic()-start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic()-start, sources_consumed=consumed, outputs=outputs,
                   remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)


def summarize(results):
    values = [results[view]['effect'] for view in base.VIEWS]
    corrections = holm([Fraction(value[key]['exact']) for value in values for key in ('upper_tail', 'lower_tail')])
    for i, value in enumerate(values):
        value['adjusted_upper'] = rational(corrections[2*i])
        value['adjusted_lower'] = rational(corrections[2*i+1])
    if all(Fraction(row['preceding_or2']['exact']) > 1 and
           Fraction(row['preceding_vs_following']['exact']) > 1 and corrections[2*i] <= Fraction(1,20)
           for i, row in enumerate(values)):
        return 'PRECEDING_FLANK_SUPPORTED'
    if all(Fraction(row['following_or2']['exact']) > 1 and
           Fraction(row['preceding_vs_following']['exact']) < 1 and corrections[2*i+1] <= Fraction(1,20)
           for i, row in enumerate(values)):
        return 'FOLLOWING_FLANK_SUPPORTED'
    return 'UNRESOLVED'

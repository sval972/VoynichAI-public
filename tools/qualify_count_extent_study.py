"""Enumerate actual complete spelling laws and test K/N-only generation."""
from copy import deepcopy
from itertools import product
from math import exp, fsum, log
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import count_extent_width_study as study
from tools.qualify_count_extent_planner import compositions


def fit(audit=False):
    alphabet = tuple('ab ')
    prior = study.FactoredPrior(['abba aa bbb ', 'ba ab ab '], alphabet, audit)
    stock = frozenset(('a', 'ab', 'bb'))
    return dict(prior=prior, stock=stock, compiled=study.compile_stock(stock, alphabet),
                light_index=study.MutationIndex(stock, alphabet, audit),
                vocabulary_offset=.7, return_offsets=(.4, -.2),
                substitution_weights=(.5, .25, .25),
                fitting_profile=study.FittingProfile(prior, audit))


def sequences(letters, count):
    for widths in compositions(letters, count):
        for symbols in product('ab', repeat=letters):
            words, start = [], 0
            for width in widths:
                words.append(''.join(symbols[start:start+width]))
                start += width
            yield ' '.join(words)


def score(text, fitted, audit):
    # Warm page prefix exercises actual dynamic rows and bounded exact recall.
    records = [dict(page='invented', locus='invented.0', text='ab b'),
               dict(page='invented', locus='invented.1', text=text)]
    return study.forecast(records, fitted, audit)[1]


def roots():
    def example(primary='OPEN', other='POSITIVE', joint=True, support=True):
        return {v: dict(assessment=dict(support=dict(passes=support), forecasts={
            'PAGE_FITTING': dict(status=primary), 'PAGE_UNIFORM': dict(status=other),
            'FITTING_UNIFORM': dict(status=other)},
            generation={m: dict(conditional_joint=joint) for m in study.MODELS})) for v in study.VIEWS}
    cases = [
        (example('POSITIVE'), 'PAGE_UPDATED_PREDICTIVE_AND_CONDITIONAL_JOINT'),
        (example('POSITIVE', joint=False), 'PAGE_UPDATED_PREDICTIVE_ONLY'),
        (example('NEGATIVE'), 'FITTING_PREDICTIVE_AND_CONDITIONAL_JOINT'),
        (example('NEGATIVE', joint=False), 'FITTING_PREDICTIVE_ONLY'),
        (example('EQUIVALENT'), 'WIDTH_PROFILES_WITHIN_PRACTICAL_BAND'),
        (example(), 'OPEN_OR_MIXED_COUNT_EXTENT_WIDTHS'),
        (example(support=False), 'UNASSESSABLE_COUNT_EXTENT_WIDTHS'),
        (example('POSITIVE', other='OPEN'), 'OPEN_OR_MIXED_COUNT_EXTENT_WIDTHS')]
    for values, expected in cases:
        assert study.verdict(values) == expected
    mixed = example('POSITIVE')
    mixed['IT_EVA']['assessment']['forecasts']['PAGE_FITTING']['status'] = 'NEGATIVE'
    assert study.verdict(mixed) == 'OPEN_OR_MIXED_COUNT_EXTENT_WIDTHS'
    return len(cases)+1


def main(output):
    started, maximum, checks, normalized = time.monotonic(), 0., 0, []
    producer, auditor = fit(), fit(True)
    for letters, count in ((4, 2), (5, 3)):
        totals = [[], [], []]
        for text in sequences(letters, count):
            p, a = score(text, producer, False), score(text, auditor, True)
            delta = max(abs(x-y) for x, y in zip(p['sums'], a['sums'], strict=True))
            assert delta < 1e-9
            maximum = max(maximum, delta)
            for mi, value in enumerate(p['sums']):
                totals[mi].append(exp(value*log(2)))
            checks += 1
        mass = list(map(fsum, totals))
        assert max(abs(x-1) for x in mass) < 1e-10
        normalized.append(dict(letters=letters, count=count, total_probability=mass))
    # Texts have deliberately different widths and spelling but identical K/N.
    left = [dict(page='p', locus='p.0', text='aaaa b'), dict(page='p', locus='p.1', text='a bb aa')]
    right = [dict(page='p', locus='p.0', text='b bbbb'), dict(page='p', locus='p.1', text='bb a bb')]
    assert study.schedule(left) == study.schedule(right)
    replays = 0
    for mi, mode in enumerate(study.MODELS):
        for seed in range(7):
            p = study.draw_schedule(study.schedule(left), producer, mode, 100*mi+seed)
            b = study.draw_schedule(study.schedule(right), producer, mode, 100*mi+seed)
            a = study.draw_schedule(study.schedule(right), auditor, mode, 100*mi+seed, True)
            assert p == b == a
            replays += 1
    bad = study.schedule(left)
    bad[0]['source_text'] = left[0]['text']
    try:
        study.draw_schedule(bad, producer, 'UNIFORM', 1)
    except AssertionError:
        pass
    else:
        raise AssertionError('spelling-bearing schedule admitted')
    result = dict(status='PASS', native_source_body_admissions=0,
        complete_spelling_sequences=checks, normalized_laws=normalized,
        maximum_producer_auditor_bit_delta=maximum, coupled_KN_only_draws=replays,
        root_cases=roots(), source_spelling_schedule_barrier='PASS',
        method='Enumerate actual conditional-width H_FRESH spelling body with both row implementations and literal recall',
        seconds=time.monotonic()-started)
    path = ROOT/output
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as f:json.dump(result, f, indent=2);f.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main(sys.argv[1])

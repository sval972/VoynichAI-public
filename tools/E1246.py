"""Verify E1245's numeric payloads without re-reading any source frames."""

from collections import Counter
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1244 as arithmetic, E1245 as lag

base, opened = lag.base, lag.opened
OUT = 'results/E1246'


def verify(payload):
    ledger, strata = payload['ledger'], payload['strata']
    identities = {(row['source_index'], row['position']) for row in ledger}
    assert len(identities) == len(ledger)
    observed = Counter()
    for row in ledger:
        expected = ('TOO_EARLY' if row['far_y'] is None else row['status'] if row['status']=='EMPTY_BASE'
                    else 'CONCORDANT' if row['near_y']==row['far_y'] else 'DISCORDANT')
        assert row['status'] == expected
        assert (row['far_y'] is None) == (row['position'] < 3)
        assert row['role'] == ('LAST' if row['terminal'] else 'FOURTH' if row['position']==3 else 'INTERIOR')
        if row['status'] == 'DISCORDANT':
            key = ('last_' if row['near_y'] else 'interior_')+('m' if row['q'] else 'r')
            observed[row['page'], row['role'], key] += 1
    pooled, groups, keys = Counter(), set(), set()
    variable = discordant = variable_strata = 0
    for row in strata:
        page, skeleton, role = row['key']
        key = page, tuple(skeleton), role
        assert key not in keys
        keys.add(key)
        c = row['counts']
        n = sum(c.values())
        assert n == row['n'] and n > 0
        _, masses, _, _ = arithmetic.fixed.distribution(c)
        assert row['variable'] == (len(masses) > 1)
        discordant += n
        if row['variable']:
            variable_strata += 1
            variable += n
            groups.add(row['group'])
        for cell, count in c.items():
            if count:
                pooled[page, role, cell] += count
    assert pooled == observed
    actual = dict(discordant=discordant, variable=variable, strata=variable_strata, groups=len(groups),
                  passes=variable >= 30 and variable_strata >= 6 and len(groups) >= 4)
    assert actual == payload['support'] and actual['passes']
    direct = arithmetic.score(strata, False)
    audit = arithmetic.score(strata, True)
    assert direct == audit
    return dict(strata=strata)


def main():
    reg = base.load('data/metadata/E1246_registration.json')
    old = base.load('data/metadata/E1245_exposure_and_closure.json')
    assert reg['sources'] == old['producer']['outputs'] and reg['passes_per_file'] == 1
    for path, digest in reg['bindings'].items():
        assert base.sha(path) == digest, path
    start = time.monotonic()
    base.write(f'{OUT}/started.json', dict(sources=reg['sources']))
    consumed, inputs, findings = [], {}, {}
    try:
        for view in base.VIEWS:
            path = f'results/E1245/producer/{view}.json.gz'
            consumed.append(path)
            payload = json.loads(opened.archive.read_once(path, reg['sources'][path]))
            inputs[view] = payload
            findings[view] = verify(payload)
            assert time.monotonic()-start < 60
        outcome = lag.evaluate(findings, True)
        assert outcome == old['producer']['outcome']
        summaries = {}
        for view, result in findings.items():
            effect = result['effect']
            assert effect == inputs[view]['effect']
            summaries[view] = {k:v for k,v in effect.items() if k != 'distribution'}
        assert summaries == old['producer']['summaries']
        result = dict(status='NUMERIC_PASS', original_source_audit='FAILED_UNCHANGED', outcome=outcome,
                      sources_consumed=consumed, summaries=summaries, seconds=time.monotonic()-start)
        base.write(f'{OUT}/complete.json', result)
        assert (ROOT/f'{OUT}/complete.json').stat().st_size < 8*1024**2
        print(json.dumps(result, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/original_failure.json', dict(error=type(error).__name__, message=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()

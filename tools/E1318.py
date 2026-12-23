"""Group conditional spelling profiles using supplied length evidence alone."""

from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import hashlib
import json
from math import log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1317 as annotated

io = annotated.io
OUT = 'results/E1318'
REG = 'data/metadata/E1318_registration.json'
VIEWS = annotated.VIEWS


def length_bin(lengths, prior):
    p = Fraction(prior)
    a = lengths['A']+log(float(p))
    b = lengths['B']+log(float(1-p))
    return 'A' if a >= b else 'B'


def prepare(groups, priors):
    rows = [dict(row, length_bin=length_bin(row['lengths'], priors[str(row['fold'])])) for row in groups]
    counts = Counter((row['fold'], row['length_bin']) for row in rows)
    labelled = [row for row in rows if row['annotation'] in ('A', 'B')]
    support = dict(groups=len(rows), known_annotations=len(labelled),
                   agreement=sum(row['annotation'] == row['length_bin'] for row in labelled),
                   cells={f'{f}/{c}':n for (f,c),n in sorted(counts.items())},
                   divided_folds=sum((f, 'A') in counts and (f, 'B') in counts for f in range(5)))
    return rows, support


def contrasts(rows, priors, audit):
    reference = annotated.contrast(rows, priors, audit)['contrasts']
    length_groups = [dict(row, cell=row['length_bin']) for row in rows]
    candidate = annotated.contrast(length_groups, priors, audit)['contrasts']
    assert abs(reference['leaf_common']-candidate['leaf_common']) < 1e-10
    a = reference['annotated_common']
    l = candidate['annotated_common']
    return dict(annotated_length=a-l, length_common=l, annotated_common=a,
                leaf_length=candidate['leaf_annotated'])


def summarize(rows, priors, seed, audit):
    by = [sorted((r for r in rows if r['fold'] == f), key=lambda r: r['group']) for f in range(5)]
    assert all(len(rs) >= 3 for rs in by)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = [rng.integers(0, len(rs), size=(2000, len(rs))).tolist() for rs in by]
    draws = defaultdict(list)
    for i in range(2000):
        sample = [rs[j] for rs, ix in zip(by, indices, strict=True) for j in ix[i]]
        for k, value in contrasts(sample, priors, audit).items():
            draws[k].append(value)
    point = contrasts(rows, priors, audit)
    q = annotated.previous.oracle.quantile if audit else np.quantile
    summary = {k: dict(mean=v, low=float(q(draws[k], .025)), high=float(q(draws[k], .975)))
               for k, v in point.items()}
    return dict(summary=summary, indices=indices, draws=dict(draws))


def decide(summaries):
    difference = [s['annotated_length'] for s in summaries.values()]
    shape = [s['length_common'] for s in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in difference):
        return 'ANNOTATION_ADVANTAGE_OVER_LENGTH_PARTITION'
    if all(r['mean'] < .01 and r['high'] < .01 for r in difference) and all(
            r['mean'] > .01 and r['low'] > 0 for r in shape):
        return 'LENGTH_PARTITION_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'


def run(old, audit):
    assert old['outcome'] == 'UNRESOLVED'
    views, summaries = {}, {}
    for i, view in enumerate(VIEWS):
        packet = old['views'][view]
        groups, priors = packet['groups'], packet['priors']
        assert (sum(g['lines'] for g in groups), len(groups)) == annotated.previous.EXPECTED[view]
        assert len({g['group'] for g in groups}) == len(groups)
        rows, support = prepare(groups, priors)
        reference = annotated.contrast(groups, priors, audit)['contrasts']
        for key, value in reference.items():
            assert abs(value-old['summaries'][view][key]['mean']) < 1e-10
        boot = summarize(rows, priors, 1318000+i, audit)
        summaries[view] = boot['summary']
        views[view] = dict(groups=rows, support=support, bootstrap=boot)
    return dict(outcome=decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = io.load(REG)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('tools/', 'src/', 'tests/', 'data/metadata/', 'experiments/', 'logs/'))
        assert io.sha(path) == digest, path
    source = f'results/E1317/{phase}.json.gz'
    allowed = reg['sources'][phase]
    assert set(allowed) == {source} and reg['passes_per_file'] == dict(producer=1, auditor=1)
    if preflight:
        print(f'{phase}: exact E1317 TRAIN scalar input and frozen bindings verified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        prior = io.load(f'{OUT}/producer_complete.json')
        assert prior['status'] == 'COMPLETE' and prior['outputs'] == {producer_path: io.sha(producer_path)}
    io.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    try:
        blob = (ROOT/source).read_bytes()
        assert len(blob) <= 8*1024**2 and hashlib.sha256(blob).hexdigest() == allowed[source]
        result = run(json.loads(gzip.decompress(blob)), audit)
        assert time.monotonic()-start < 300
        if audit:
            io.near(result, io.readgz(producer_path), 'length-gated cohort')
        output = f'{OUT}/{phase}.json.gz'
        io.write(output, result, True)
        assert (ROOT/output).stat().st_size < 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support={v:r['support'] for v,r in result['views'].items()},
                       outputs={output:io.sha(output)}, sources_consumed=[source], seconds=time.monotonic()-start)
        io.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        io.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                 message=str(error), sources_consumed=[source], remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)

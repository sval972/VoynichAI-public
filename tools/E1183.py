"""Compare local spelling memory with a word-age counter for glyph choice."""

from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base
from tools.E1171 import load, readgz, sha, write

OUT = 'results/E1183'
CONTRASTS = {'three_minus_two': (1, 0), 'age_minus_three': (2, 1)}


def histories(line, audit=False):
    trace = line['events']
    for index, (cell, age, stop) in enumerate(trace):
        previous = None
        if age >= 4:
            third = trace[index - 3][0][-1] if audit else trace[index - 1][0][0]
            previous = (third, *cell[:2])
            assert all(unit in base.UNITS for unit in previous)
        yield cell, age, stop, previous


def fit(lines, audit=False):
    shared = base.fit(lines)
    counts = defaultdict(Counter)
    by_age = defaultdict(Counter)
    for line in lines:
        for cell, age, _, previous in histories(line, audit):
            if previous is None:
                continue
            counts[previous][cell[-1]] += 1
            by_age[previous, min(age, base.AGE_BINS)][cell[-1]] += 1
    totals = {key: sum(row.values()) for key, row in counts.items()}
    age_totals = {key: sum(row.values()) for key, row in by_age.items()}
    support = Counter(previous for (previous, _), visits in age_totals.items() if visits >= 5)
    return dict(shared=shared, counts=counts, by_age=by_age, totals=totals,
                age_totals=age_totals, supported={previous for previous, n in support.items() if n >= 2})


def factors(model, cell, age, previous, audit=False):
    shared = model['shared']
    if audit:
        visits = shared['totals'].get(cell[:2], 0)
        glyph_count = shared['emissions'].get(cell[:2], {}).get(cell[-1], 0)
        two = Fraction(2 * glyph_count + 1, 2 * visits + len(base.UNITS))
        bins = shared['bins'].get(cell, ())
        stop = Fraction(2 * sum(n for n, _ in bins) + 1, 2 * (sum(v for _, v in bins) + 1))
    else:
        two, hazards = base.event_probabilities(shared, cell, age)
        stop = hazards[0]
    if age >= base.AGE_CAP:
        stop = 1.
    if previous is None:
        return (float(two),) * 3, float(stop)
    glyph = cell[-1]
    count = model['counts'].get(previous, {}).get(glyph, 0)
    three = (count + 4 * two) / (model['totals'].get(previous, 0) + 4)
    key = previous, min(age, base.AGE_BINS)
    age_count = model['by_age'].get(key, {}).get(glyph, 0)
    aged = (age_count + 4 * three) / (model['age_totals'].get(key, 0) + 4)
    return (float(two), float(three), float(aged)), float(stop)


def prepare(rows, audit, budget):
    lines, excluded = base.project(rows, audit)
    models = {}
    fit_groups = {}
    for fold in range(5):
        others = [line for line in lines if line['fold'] != fold]
        fit_groups[fold] = sorted({line['group'] for line in others})
        assert not set(fit_groups[fold]) & {line['group'] for line in lines if line['fold'] == fold}
        models[fold] = fit(others, audit)
        budget()
    by_group = Counter({line['group']: 0 for line in lines})
    for line in lines:
        support = models[line['fold']]['supported']
        by_group[line['group']] += sum(previous in support for *_, previous in histories(line, audit))
    total = sum(by_group.values())
    groups = sum(count >= 10 for count in by_group.values())
    return lines, excluded, models, fit_groups, dict(supported_events=total, groups_with_ten=groups,
                                                   events_by_group=dict(by_group), ready=total >= 600 and groups >= 20)


def evaluate(prepared, view_index, audit, budget):
    lines, excluded, models, fit_groups, support = prepared
    records = []
    groups = defaultdict(list)
    for line in lines:
        model = models[line['fold']]
        emissions = [[], [], []]
        stops = []
        trace = list(histories(line, audit))
        for cell, age, stop, previous in trace:
            probabilities, hazard = factors(model, cell, age, previous, audit)
            for terms, value in zip(emissions, probabilities):
                terms.append(math.log(value))
            stops.append(math.log(hazard) if stop else math.log1p(-hazard))
        emission_logps = [math.fsum(terms) for terms in emissions]
        stop_logp = math.fsum(stops)
        encoded = json.dumps(trace, separators=(',', ':')).encode('ascii')
        identity = {key: value for key, value in line.items() if key != 'events'}
        record = dict(identity, units=len(trace), emission_logps=emission_logps, stop_logp=stop_logp,
                      log_probabilities=[v + stop_logp for v in emission_logps],
                      event_sha256=hashlib.sha256(encoded).hexdigest())
        records.append(record)
        groups[line['group']].append(record)
        budget()
    contrasts = {}
    for key, (higher, lower) in CONTRASTS.items():
        per_group = []
        for group, recs in sorted(groups.items()):
            gain = math.fsum((r['emission_logps'][higher] - r['emission_logps'][lower]) / math.log(2) for r in recs)
            per_group.append(dict(group=group, gain_bits=gain, glyphs=sum(r['units'] for r in recs)))
        sampler = base.reference_bootstrap if audit else base.bootstrap
        contrasts[key] = dict(groups=per_group, bootstrap=sampler(per_group, 1183000 + view_index))
    fits = {}
    for fold, model in models.items():
        shared = model['shared']
        fits[str(fold)] = dict(groups=fit_groups[fold], shared_bins=[
            dict(cell=list(cell), bins=shared['bins'][cell]) for cell in sorted(shared['bins'])],
            three=[dict(context=list(key), counts=dict(counts)) for key, counts in sorted(model['counts'].items())],
            three_age=[dict(context=list(context), age=age, counts=dict(counts))
                       for (context, age), counts in sorted(model['by_age'].items())])
    return dict(support=support, excluded=excluded, fits=fits, line_scores=records, contrasts=contrasts)


def main(audit=False):
    phase = 'auditor' if audit else 'producer'
    reg = load('data/metadata/E1183_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert not path.startswith(('data/raw/', 'results/E1165/')) and sha(path) == digest
    if audit:
        production = load(f'{OUT}/producer_complete.json')
        assert production['status'] == 'COMPLETE'
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and sha(path) == digest
    write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed = []
    decoded = 0
    output_bytes = 0
    outputs = {}

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(value, readgz(f'{OUT}/producer/{name}.json.gz'), name)
        write(path, value, True)
        output_bytes += (ROOT / path).stat().st_size
        outputs[path] = sha(path)
        budget()

    try:
        split = load('data/metadata/folio_split.json')
        folds = load('data/metadata/E005_development_folds.json')['folds']
        prepared = {}
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(path)
            payload = (ROOT / path).read_bytes()
            assert len(payload) <= 16 * 1024**2 and hashlib.sha256(payload).hexdigest() == base.SOURCES[path]
            raw = gzip.decompress(payload)
            assert len(raw) <= 64 * 1024**2
            decoded += len(raw)
            frame = json.loads(raw)
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            prepared[view] = prepare(frame, audit, budget)
            lines, excluded, _, _, support = prepared[view]
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert (len(lines), len(support['events_by_group']), sum(len(r['events']) for r in lines)) == expected
            output(f'{view}_readiness', dict(original=original, admitted_lines=len(lines), excluded=excluded, support=support))
        ready = all(parts[-1]['ready'] for parts in prepared.values())
        summaries = {}
        if ready:
            for index, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view], index, audit, budget)
                output(view, result)
                summaries[view] = {key: entry['bootstrap']['summary'] for key, entry in result['contrasts'].items()}
            criterion = {key: all(view[key]['mean'] > 0.005 and view[key]['low'] > 0 for view in summaries.values())
                         for key in CONTRASTS}
            output('summary', dict(summaries=summaries, criterion=criterion))
        receipt = dict(status='COMPLETE' if ready else 'UNASSESSABLE_SUPPORT', seconds=time.monotonic() - start,
                       sources_consumed=consumed, decoded_bytes=decoded, output_bytes=output_bytes,
                       outputs=outputs, remaining_passes_retired=not ready, summaries=summaries)
        write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
              seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True, outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

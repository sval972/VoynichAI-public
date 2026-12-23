"""Compare stopping laws with a shared compartment emission distribution."""

import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.hidden_spaces import bootstrap
from tools.E1171 import load, readgz, sha, write
from tools.E1176_io import validate_frame
from tools.E1177_oracle import bootstrap as reference_bootstrap
from tools.E1180_io import ALPHABET, ORIGINAL, VIEWS, near

UNITS = tuple('q cfh ch cph cth p sh ckh f k o t a d e s i l y r m n g'.split())
ORDERED_UNITS = sorted(UNITS, key=lambda unit: (-len(unit), unit))
PATTERN = re.compile('|'.join(ORDERED_UNITS))
SPACE = '<SPACE>'
AGE_CAP = 65
AGE_BINS = 8
EXCLUDED_GROUPS = {'f2', 'f7'}
LAWS = ('CONSTANT', 'MONOTONE', 'FREE')
CONTRASTS = {'monotone_minus_constant': (1, 0), 'free_minus_monotone': (2, 1)}
OUT = 'results/E1182'
SOURCES = {f'results/E1165/v1/{view}/frame.json.gz': ORIGINAL[f'results/E1165/v1/{view}/frame.json.gz'] for view in VIEWS}


def segment(word, audit=False):
    if audit:
        units = PATTERN.findall(word)
        return units if units and ''.join(units) == word else None
    units = []
    cursor = 0
    while cursor < len(word):
        match = next((unit for unit in ORDERED_UNITS if word.startswith(unit, cursor)), None)
        if match is None:
            return None
        units.append(match)
        cursor += len(match)
    return units or None


def events(words, audit=False):
    if audit:
        for previous, word in zip(words, words[1:]):
            padded = [previous[-1], SPACE, *word]
            for index in range(len(word)):
                yield tuple(padded[index:index + 3]), index + 1, index + 1 == len(word)
        return
    context = (words[0][-1], SPACE)
    for word in words[1:]:
        for age, glyph in enumerate(word, 1):
            stop = age == len(word)
            yield (*context, glyph), age, stop
            context = (glyph, SPACE) if stop else (context[-1], glyph)


def project(rows, audit):
    admitted = []
    excluded = []
    for row in rows:
        identity = {key: row[key] for key in ('source_index', 'locus', 'page', 'group', 'fold')}
        if row['group'] in EXCLUDED_GROUPS:
            excluded.append(dict(identity, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        words = [segment(word, audit) for word in row['line'].split(' ')]
        if any(word is None for word in words):
            excluded.append(dict(identity, reason='UNSUPPORTED_UNIT_IN_LINE'))
            continue
        admitted.append(dict(identity, events=list(events(words, audit)), supplied_tail_words=len(words) - 1))
    return admitted, excluded


def monotone_rates(successes, visits):
    blocks = []
    for index, (success, weight) in enumerate(zip(successes, visits)):
        blocks.append((index, index + 1, success, weight))
        while len(blocks) >= 2:
            left, right = blocks[-2:]
            if left[2] * right[3] <= right[2] * left[3]:
                break
            blocks[-2:] = [(left[0], right[1], left[2] + right[2], left[3] + right[3])]
    return [success / weight for start, end, success, weight in blocks for _ in range(end - start)]


def reference_rates(successes, visits):
    def block_rate(start, end):
        return sum(successes[start:end + 1]) / sum(visits[start:end + 1])

    return [max(min(block_rate(start, end) for end in range(index, len(visits)))
                for start in range(index + 1)) for index in range(len(visits))]


def cell_laws(bins, audit=False):
    stops, counts = zip(*bins)
    if audit:
        constant = Fraction(2 * sum(stops) + 1, 2 * (sum(counts) + 1))
        pooled = reference_rates([n + 4 * constant for n in stops], [n + 4 for n in counts])
    else:
        constant = (sum(stops) + 0.5) / (sum(counts) + 1)
        pooled = monotone_rates([n + 4 * constant for n in stops], [n + 4 for n in counts])
    free = [(n + 4 * constant) / (v + 4) for n, v in bins]
    return [float(constant), [float(p) for p in pooled], [float(p) for p in free]]


def fit(lines, audit=False):
    raw_counts = Counter((cell, min(age, AGE_BINS), stop)
                         for line in lines for cell, age, stop in line['events'])
    bins = defaultdict(lambda: [[0, 0] for _ in range(AGE_BINS)])
    emissions = defaultdict(Counter)
    for (cell, age, stop), count in raw_counts.items():
        bins[cell][age - 1][0] += count * stop
        bins[cell][age - 1][1] += count
        emissions[cell[:2]][cell[2]] += count
    totals = {context: sum(counts.values()) for context, counts in emissions.items()}
    laws = {cell: cell_laws(values, audit) for cell, values in bins.items()}
    supported = {cell for cell, values in bins.items() if sum(n >= 5 for _, n in values) >= 2}
    return dict(emissions=emissions, totals=totals, bins=bins, laws=laws, supported=supported)


def event_probabilities(model, cell, age):
    context = cell[:2]
    counts = model['emissions'].get(context, {})
    glyph_probability = (counts.get(cell[2], 0) + 0.5) / (model['totals'].get(context, 0) + len(UNITS) / 2)
    if age >= AGE_CAP:
        return glyph_probability, (1., 1., 1.)
    constant, mono, free = model['laws'].get(cell, (0.5, (0.5,) * AGE_BINS, (0.5,) * AGE_BINS))
    index = min(age, AGE_BINS) - 1
    return glyph_probability, (constant, mono[index], free[index])


def score(line, model):
    glyph_terms = []
    stop_terms = [[], [], []]
    for cell, age, stop in line['events']:
        assert 1 <= age < AGE_CAP
        glyph, hazards = event_probabilities(model, cell, age)
        glyph_terms.append(math.log(glyph))
        for terms, probability in zip(stop_terms, hazards):
            terms.append(math.log(probability) if stop else math.log1p(-probability))
    glyph_logp = math.fsum(glyph_terms)
    stop_logps = [math.fsum(terms) for terms in stop_terms]
    return dict(glyph_logp=glyph_logp, stop_logps=stop_logps,
                log_probabilities=[glyph_logp + value for value in stop_logps])


def readiness(lines, models):
    per_group = Counter({line['group']: 0 for line in lines})
    for line in lines:
        supported = models[line['fold']]['supported']
        per_group[line['group']] += sum(cell in supported for cell, _, _ in line['events'])
    total = sum(per_group.values())
    groups = sum(count >= 10 for count in per_group.values())
    return dict(supported_events=total, groups_with_ten=groups,
                ready=total >= 600 and groups >= 20, events_by_group=dict(per_group))


def prepare(rows, audit, budget):
    lines, excluded = project(rows, audit)
    models = {}
    fit_groups = {}
    for fold in range(5):
        fitting = [line for line in lines if line['fold'] != fold]
        fit_groups[fold] = sorted({line['group'] for line in fitting})
        assert not set(fit_groups[fold]) & {line['group'] for line in lines if line['fold'] == fold}
        models[fold] = fit(fitting, audit)
        budget()
    return lines, excluded, models, fit_groups, readiness(lines, models)


def evaluate(prepared, view_index, audit, budget):
    lines, excluded, models, fit_groups, support = prepared
    groups = defaultdict(list)
    records = []
    for line in lines:
        record = {key: value for key, value in line.items() if key != 'events'}
        encoded = json.dumps(line['events'], separators=(',', ':')).encode('ascii')
        record.update(score(line, models[line['fold']]), units=len(line['events']),
                      event_sha256=hashlib.sha256(encoded).hexdigest())
        groups[line['group']].append(record)
        records.append(record)
        budget()
    aggregate = {}
    for name, (higher, lower) in CONTRASTS.items():
        comparison = []
        for group, recs in sorted(groups.items()):
            gains = [(r['stop_logps'][higher] - r['stop_logps'][lower]) / math.log(2) for r in recs]
            comparison.append(dict(group=group, gain_bits=math.fsum(gains), glyphs=sum(r['units'] for r in recs)))
        sampler = reference_bootstrap if audit else bootstrap
        aggregate[name] = dict(groups=comparison, bootstrap=sampler(comparison, 1182000 + view_index))
    fits = {}
    for fold, model in models.items():
        fits[str(fold)] = dict(groups=fit_groups[fold], cells=[
            dict(cell=list(cell), bins=model['bins'][cell], laws=model['laws'][cell])
            for cell in sorted(model['bins'])], emissions=[
            dict(context=list(context), counts=dict(counts))
            for context, counts in sorted(model['emissions'].items())])
    return dict(support=support, excluded=excluded, line_scores=records, fits=fits, contrasts=aggregate)


def decision(summaries):
    return {key: all(view[key]['mean'] > 0.005 and view[key]['low'] > 0 for view in summaries.values())
            for key in CONTRASTS}


def main(audit=False):
    phase = 'auditor' if audit else 'producer'
    reg = load('data/metadata/E1182_registration.json')
    assert reg['sources'] == SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert not path.startswith(('data/raw/', 'results/E1165/')) and sha(path) == digest
    if audit:
        production = load(f'{OUT}/producer_complete.json')
        assert production['status'] == 'COMPLETE'
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and sha(path) == digest
    write(f'{OUT}/{phase}_started.json', dict(sources=SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    seen = []
    decoded = 0
    output_bytes = 0
    outputs = {}

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            near(value, readgz(f'{OUT}/producer/{name}.json.gz'), name)
        write(path, value, True)
        output_bytes += (ROOT / path).stat().st_size
        outputs[path] = sha(path)
        budget()

    try:
        split = load('data/metadata/folio_split.json')
        folds = load('data/metadata/E005_development_folds.json')['folds']
        prepared = {}
        for view in VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            seen.append(path)
            payload = (ROOT / path).read_bytes()
            assert len(payload) <= 16 * 1024**2 and hashlib.sha256(payload).hexdigest() == SOURCES[path]
            raw = gzip.decompress(payload)
            assert len(raw) <= 64 * 1024**2
            decoded += len(raw)
            frame = json.loads(raw)
            counts = validate_frame(frame, split, folds, ALPHABET)
            expected = {'ZL_EVA': (682, 43, 5682), 'IT_EVA': (1575, 45, 14251)}[view]
            assert tuple(counts[key] for key in ('lines', 'groups', 'words')) == expected
            prepared[view] = prepare(frame, audit, budget)
            lines, excluded, _, _, support = prepared[view]
            output(f'{view}_readiness', dict(original=counts, admitted_lines=len(lines),
                                            excluded=excluded, support=support))
        ready = all(parts[-1]['ready'] for parts in prepared.values())
        summaries = {}
        if ready:
            for index, view in enumerate(VIEWS):
                result = evaluate(prepared[view], index, audit, budget)
                output(view, result)
                summaries[view] = {key: entry['bootstrap']['summary'] for key, entry in result['contrasts'].items()}
            output('summary', dict(summaries=summaries, criterion=decision(summaries)))
        receipt = dict(status='COMPLETE' if ready else 'UNASSESSABLE_SUPPORT', seconds=time.monotonic() - start,
                       sources_consumed=seen, decoded_bytes=decoded, output_bytes=output_bytes,
                       outputs=outputs, remaining_passes_retired=not ready, summaries=summaries)
        write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
              seconds=time.monotonic() - start, sources_consumed=seen, remaining_passes_retired=True, outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

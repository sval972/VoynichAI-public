"""Exact neutral-start word lengths under the shelf and an occupation-matched law."""

from collections import defaultdict
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1171 import load, readgz, sha, write
from tools.E1185 import NEUTRAL, SOURCE, SOURCE_SHA, parse_model

OUT = 'results/E1186'
ORIGIN = NEUTRAL[:2]


def forward(graph, budget):
    arrival = defaultdict(F, {NEUTRAL: F(1)})
    lengths = defaultdict(F)
    flows = defaultdict(lambda: defaultdict(F))
    for state in sorted(graph, key=lambda s: s[2]):
        mass = arrival.get(state, F(0))
        if not mass:
            continue
        for label, (weight, dest) in graph[state].items():
            amount = mass * weight
            flows[state[:2]][label] += amount
            if label[1]:
                lengths[state[2] + 1] += amount
            else:
                assert dest[2] == state[2] + 1
                arrival[dest] += amount
        budget()
    return dict(lengths), {context: dict(row) for context, row in flows.items()}


def reference(graph, budget):
    parents = defaultdict(list)
    for state, edges in graph.items():
        for (_, end), (weight, dest) in edges.items():
            if not end:
                assert dest[2] == state[2] + 1
                parents[dest].append((state, weight))
    order = sorted(graph, key=lambda s: s[2])
    arrivals = {}
    for state in order:
        arrivals[state] = F(state == NEUTRAL) + sum(arrivals[p] * w for p, w in parents[state])
    remaining_lengths = {}
    flows = defaultdict(lambda: defaultdict(F))
    for state in reversed(order):
        local = defaultdict(F)
        for label, (weight, dest) in graph[state].items():
            if label[1]:
                local[1] += weight
            else:
                for length, p in remaining_lengths[dest].items():
                    local[length + 1] += weight * p
            if arrivals[state] > 0:
                flows[state[:2]][label] += arrivals[state] * weight
        assert sum(local.values()) == 1
        remaining_lengths[state] = local
        budget()
    return dict(remaining_lengths[NEUTRAL]), {context: dict(row) for context, row in flows.items()}


def require_absorption(transient):
    can_stop = {state for state, row in transient.items() if sum(row.values()) < 1}
    while True:
        expanded = can_stop | {state for state, row in transient.items() if can_stop.intersection(row)}
        if expanded == can_stop:
            break
        can_stop = expanded
    assert can_stop == transient.keys(), 'Some pooled compartments cannot reach a stop'


def pool(flows):
    visits = {context: sum(row.values()) for context, row in flows.items()}
    transient = {}
    incoming = defaultdict(F, {ORIGIN: F(1)})
    for context, row in flows.items():
        branches = defaultdict(F)
        for (glyph, end), weight in row.items():
            if not end:
                dest = context[-1], glyph
                assert dest in visits
                branches[dest] += weight / visits[context]
                incoming[dest] += weight
        assert sum(branches.values()) <= 1
        transient[context] = dict(branches)
    assert incoming == visits
    require_absorption(transient)
    return visits, transient


def remaining_means(transient, budget):
    states = sorted(transient)
    n = len(states)
    matrix = [[F(i == j) - transient[state].get(target, 0) for j, target in enumerate(states)] + [F(1)]
              for i, state in enumerate(states)]
    for column in range(n):
        pivot = next(row for row in range(column, n) if matrix[row][column])
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        for row in range(column + 1, n):
            value = matrix[row][column]
            if not value:
                continue
            multiplier = value / matrix[column][column]
            for index in range(column + 1, n + 1):
                matrix[row][index] -= multiplier * matrix[column][index]
            matrix[row][column] = F(0)
        budget()
    means = [F(0)] * n
    for row in range(n - 1, -1, -1):
        residual = matrix[row][-1] - sum(matrix[row][j] * means[j] for j in range(row + 1, n))
        means[row] = residual / matrix[row][row]
    return dict(zip(states, means))


def calculate(graph, audit, expected, budget):
    lengths, flows = reference(graph, budget) if audit else forward(graph, budget)
    assert sum(lengths.values()) == 1
    mean = sum(k * mass for k, mass in lengths.items())
    source_variance = sum(k * k * mass for k, mass in lengths.items()) - mean**2
    visits, transient = pool(flows)
    assert sum(visits.values()) == mean
    for state, edges in graph.items():
        context = state[:2]
        if context not in visits:
            continue
        marginal = defaultdict(F)
        for (glyph, _), (weight, _) in edges.items():
            marginal[glyph] += weight
        pooled_marginal = defaultdict(F)
        for (glyph, _), mass in flows[context].items():
            pooled_marginal[glyph] += mass / visits[context]
        assert marginal == pooled_marginal
    distribution = [[length, str(p)] for length, p in sorted(lengths.items()) if p]
    if audit:
        rows = expected['compartments']
        means = {tuple(row['context']): F(row['remaining_mean']) for row in rows}
        assert len(means) == len(rows) == len(flows) and set(means) == set(flows)
        for row in rows:
            context = tuple(row['context'])
            assert F(row['visits']) == visits[context]
            recovered = {(glyph, end): F(mass) for glyph, end, mass in row['event_counts']}
            assert recovered == flows[context] and len(recovered) == len(row['event_counts'])
        pooled_second = sum(visits[s] * (1 + 2 * sum(p * means[d] for d, p in q.items()))
                            for s, q in transient.items())
    else:
        means = remaining_means(transient, budget)
        pooled_second = 2 * sum(visits[s] * means[s] for s in visits) - mean
    assert means[ORIGIN] == mean
    for state, row in transient.items():
        assert means[state] >= 1 and means[state] == 1 + sum(p * means[dest] for dest, p in row.items())
    pooled_variance = pooled_second - mean**2
    assert source_variance >= 0 and pooled_variance >= 0
    if source_variance < pooled_variance:
        decision = 'SOURCE_NARROWER'
    elif source_variance > pooled_variance:
        decision = 'SOURCE_WIDER'
    else:
        decision = 'EQUAL_VARIANCE'
    summary = dict(decision=decision, mean=str(mean), source_variance=str(source_variance),
                   counter_free_variance=str(pooled_variance), compartments=len(flows),
                   source_length_support=[length for length, _ in distribution])
    if audit:
        assert expected['summary'] == summary and expected['length_distribution'] == distribution
        return dict(status='AUDIT_PASS', summary=summary)
    rows = [dict(context=list(s), visits=str(visits[s]), remaining_mean=str(means[s]),
                 event_counts=[[glyph, end, str(p)] for (glyph, end), p in sorted(flows[s].items())])
            for s in sorted(flows)]
    return dict(status='COMPLETE', summary=summary, length_distribution=distribution, compartments=rows)


def main(audit=False):
    phase = 'auditor' if audit else 'producer'
    reg = load('data/metadata/E1186_registration.json')
    assert reg['source'] == SOURCE and reg['sha256'] == SOURCE_SHA
    for path, digest in reg['bindings'].items():
        assert path != SOURCE and not path.startswith('data/raw/') and sha(path) == digest
    expected = None
    if audit:
        production = load(f'{OUT}/producer_complete.json')
        assert sha(f'{OUT}/producer.json.gz') == production['sha256']
        expected = readgz(f'{OUT}/producer.json.gz')
    write(f'{OUT}/{phase}_started.json', dict(source=SOURCE, sha256=SOURCE_SHA, one_pass=True))
    start = time.monotonic()

    def budget():
        assert time.monotonic() - start < 300

    try:
        body = (ROOT / SOURCE).read_bytes()
        assert len(body) <= 65536 and hashlib.sha256(body).hexdigest() == SOURCE_SHA
        decoded = gzip.decompress(body)
        assert len(decoded) <= 1024**2
        graph, _ = parse_model(json.loads(decoded))
        result = calculate(graph, audit, expected, budget)
        path = f'{OUT}/{phase}.json.gz'
        write(path, result, True)
        budget()
        assert (ROOT / path).stat().st_size <= 64 * 1024**2
        summary = result['summary']
        receipt = dict(status=result['status'], seconds=time.monotonic() - start, sha256=sha(path),
                       decoded_bytes=len(decoded), summary=summary)
        write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(dict(status=result['status'], seconds=receipt['seconds'], decision=summary['decision'],
                              mean=float(F(summary['mean'])), source_variance=float(F(summary['source_variance'])),
                              counter_free_variance=float(F(summary['counter_free_variance'])),
                              source_length_support=summary['source_length_support'])))
    except BaseException as error:
        write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
              seconds=time.monotonic() - start, no_retry=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

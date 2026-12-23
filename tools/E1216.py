"""Compute the word-end signature of two causal shelf stopping laws."""

from collections import defaultdict
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1186 as shelf
from tools.E1194 import read_once

OUT = 'results/E1216'
LENGTHS = (6, 7, 8)


def completion(graph, maximum, audit):
    ends = {state: sum(w for (_, stop), (w, _) in edges.items() if stop) for state, edges in graph.items()}
    layers = {1: {state: p for state, p in ends.items() if p}}
    if audit:
        incoming = defaultdict(list)
        for state, edges in graph.items():
            for (_, stop), (weight, dest) in edges.items():
                if not stop:
                    incoming[dest].append((state, weight))
    for k in range(2, maximum + 1):
        previous = layers[k - 1]
        if audit:
            masses = defaultdict(F)
            for dest, amount in previous.items():
                for state, weight in incoming[dest]:
                    masses[state] += weight * amount
        else:
            masses = {state: sum(weight * previous.get(dest, 0) for (_, stop), (weight, dest) in edges.items() if not stop)
                      for state, edges in graph.items()}
        layers[k] = {state: p for state, p in masses.items() if p}
    return layers


def unconditioned(graph, origin, length, masses):
    prefix = {origin: F(1)}
    by_position = []
    for i in range(1, length + 1):
        events, following = defaultdict(F), defaultdict(F)
        for state, incoming in prefix.items():
            for (glyph, stop), (weight, dest) in graph[state].items():
                flow = incoming * weight
                if stop and i == length:
                    events[(*state[:2], glyph)] += flow
                if not stop and i < length:
                    remainder = masses[length - i].get(dest, 0)
                    if remainder:
                        events[(*state[:2], glyph)] += flow * remainder
                        following[dest] += flow
        by_position.append(dict(events))
        prefix = following
    return by_position


def conditioned(graph, origin, length, masses):
    length_mass = masses[length][origin]
    prefix = {origin: F(1)}
    by_position = []
    for remaining in range(length, 0, -1):
        events, following = defaultdict(F), defaultdict(F)
        for state, arriving in prefix.items():
            denominator = masses[remaining][state]
            for (glyph, stop), (weight, dest) in graph[state].items():
                remainder = int(stop) if remaining == 1 else 0 if stop else masses[remaining - 1].get(dest, 0)
                if not remainder:
                    continue
                contribution = arriving * weight * remainder / denominator
                events[(*state[:2], glyph)] += contribution * length_mass
                if not stop:
                    following[dest] += contribution
        by_position.append(dict(events))
        prefix = following
    return by_position


def length_events(graph, origin, lengths, audit):
    masses = completion(graph, max(lengths), audit)
    distribution = {length: masses[length][origin] for length in lengths}
    method = conditioned if audit else unconditioned
    events = {length: method(graph, origin, length, masses) for length in lengths}
    for length, positions in events.items():
        assert len(positions) == length
        assert all(sum(row.values()) == distribution[length] for row in positions)
    return distribution, events


def score(distribution, positions, weights):
    assert set(distribution) == set(positions) == set(weights) and sum(weights.values()) == 1
    fit = [defaultdict(F) for _ in range(3)]
    history = [defaultdict(F) for _ in range(3)]
    evaluated = defaultdict(F)
    for length, rows in positions.items():
        factor = weights[length] / distribution[length]
        for start, events in enumerate(rows, 1):
            end = length + 1 - start
            if not (3 <= start <= 7 and 3 <= end <= 7):
                continue
            for cell, count in events.items():
                mass = factor * count
                for table, key in enumerate((0, start, end)):
                    fit[table][(key, *cell)] += mass
                    history[table][(key, *cell[:2])] += mass
                if start != end:
                    evaluated[(start, end, *cell)] += mass
    total = sum(evaluated.values())
    assert total > 0
    gains = defaultdict(list)
    digest = hashlib.sha256()
    for (start, end, *cell), mass in sorted(evaluated.items()):
        p = [fit[i][(key, *cell)] / history[i][(key, *cell[:2])]
             for i, key in enumerate((0, start, end))]
        for key, high, low in (('end_minus_start', 2, 1), ('end_minus_pooled', 2, 0), ('start_minus_pooled', 1, 0)):
            gains[key].append(float(mass / total) * math.log2(float(p[high] / p[low])))
        digest.update(json.dumps([start, end, *cell, hex(mass.numerator), hex(mass.denominator)]).encode())
    result = {key: math.fsum(values) for key, values in gains.items()}
    return dict(gains=result, differing_mass=float(total), differing_cells=len(evaluated),
                exact_differing_mass_sha256=digest.hexdigest(),
                directional=result['end_minus_start'] > .005 and result['end_minus_pooled'] > .005)


def pooled_graph(flows):
    visits, transient = shelf.pool(flows)
    graph = {}
    for context, edges in flows.items():
        graph[context] = {(glyph, stop): (mass / visits[context], (context[-1], glyph))
                          for (glyph, stop), mass in edges.items()}
        assert sum(probability for probability, _ in graph[context].values()) == 1
        continuation = defaultdict(F)
        for (_, stop), (probability, dest) in graph[context].items():
            if not stop:
                continuation[dest] += probability
        assert continuation == transient[context]
    return graph, sum(visits.values())


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = shelf.load('data/metadata/E1216_registration.json')
    assert (reg['source'], reg['sha256']) == (shelf.SOURCE, shelf.SOURCE_SHA)
    assert reg['passes'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'experiments/', 'tools/', 'tests/', 'logs/'))
        assert shelf.sha(path) == digest, path
    if audit:
        previous = shelf.load(f'{OUT}/producer_complete.json')
        assert shelf.sha(f'{OUT}/producer.json.gz') == previous['sha256']
    shelf.write(f'{OUT}/{phase}_started.json', dict(source=shelf.SOURCE, sha256=shelf.SOURCE_SHA, one_pass=True))
    start = time.monotonic()

    def budget():
        assert time.monotonic() - start < 600

    try:
        graph, _ = shelf.parse_model(json.loads(read_once(shelf.SOURCE, shelf.SOURCE_SHA, cap=1024**2)))
        original_lengths, flows = (shelf.reference if audit else shelf.forward)(graph, budget)
        pooled, mean = pooled_graph(flows)
        record = shelf.load('data/metadata/E1186_exposure_and_closure.json')[phase]['summary']
        assert mean == F(record['mean']) == sum(length * mass for length, mass in original_lengths.items())
        assert sorted(length for length, p in original_lengths.items() if p) == record['source_length_support']
        assert len(pooled) == record['compartments']
        shelf_lengths, shelf_events = length_events(graph, shelf.NEUTRAL, LENGTHS, audit)
        age_free_lengths, age_free_events = length_events(pooled, shelf.ORIGIN, LENGTHS, audit)
        assert shelf_lengths == {length: original_lengths[length] for length in LENGTHS}
        normalizer = sum(shelf_lengths.values())
        weights = {length: mass / normalizer for length, mass in shelf_lengths.items()}
        results = dict(shelf=score(shelf_lengths, shelf_events, weights), age_free=score(age_free_lengths, age_free_events, weights))
        flags = tuple(results[key]['directional'] for key in ('shelf', 'age_free'))
        outcome = {(True, True): 'BOTH', (True, False): 'SHELF_ONLY',
                   (False, True): 'AGE_FREE_ONLY', (False, False): 'NEITHER'}[flags]
        result = dict(outcome=outcome, results=results, weights={str(k): str(v) for k, v in weights.items()},
                      length_mass={name: {str(k): float(v) for k, v in data.items()} for name, data in
                                   [('shelf', shelf_lengths), ('age_free', age_free_lengths)]}, shared_mean=str(mean))
        budget()
        if audit:
            assert result == shelf.readgz(f'{OUT}/producer.json.gz')
        path = f'{OUT}/{phase}.json.gz'
        shelf.write(path, result, True)
        assert (ROOT / path).stat().st_size < 128 * 1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', source=shelf.SOURCE,
                       sha256=shelf.sha(path), seconds=time.monotonic() - start, **result)
        shelf.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        shelf.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                    message=str(error), seconds=time.monotonic() - start, source=shelf.SOURCE, no_retry=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

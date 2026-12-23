"""Exact predictive equivalence and finite witnesses for the audited shelf."""

from collections import defaultdict, deque
from fractions import Fraction
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1171 import load, readgz, sha, write

OUT = 'results/E1185'
SPACE = 'SPACE'
NEUTRAL = (SPACE, SPACE, 0)
SOURCE = 'results/E1184/producer.json.gz'
SOURCE_SHA = '9544023db18b1cc0dccd3e9a9b797d8cf0d5f3d3c634b5593a9460a2bb1cd9c4'


def parse_model(record):
    assert record['status'] == 'COMPLETE' and record['reachable_state_count'] == 289
    graph = {}
    for row in record['kernel']:
        state = tuple(row['state'])
        assert state not in graph
        _, right, age = state
        assert type(age) is int and 0 <= age <= 1024
        edges = {}
        for glyph, stop, weight in row['outcomes']:
            label = glyph, stop
            assert type(stop) is bool and label not in edges and glyph != SPACE
            destination = (glyph, SPACE, 0) if stop else (right, glyph, age + 1)
            probability = Fraction(weight)
            assert 0 < probability <= 1
            edges[label] = probability, destination
        assert sum(probability for probability, _ in edges.values()) == 1
        graph[state] = edges
    assert len(graph) == 289
    assert all(dest in graph for edges in graph.values() for _, dest in edges.values())
    start_law = {glyph: Fraction(probability) for glyph, probability in record['start_law'].items()}
    assert start_law == {'k': Fraction(3, 4), 'f': Fraction(1, 8), 'p': Fraction(1, 8)}
    return graph, {NEUTRAL} | {(SPACE, glyph, 1) for glyph in start_law}


def refine(graph, budget=lambda: None):
    states = sorted(graph)
    partitions = [{state: 0 for state in states}]
    while True:
        old = partitions[-1]
        signatures = {}
        next_labels = {}
        for state in states:
            signature = tuple((label, p, old[dest]) for label, (p, dest) in sorted(graph[state].items()))
            next_labels[state] = signatures.setdefault(signature, len(signatures))
        if next_labels == old:
            return partitions
        assert len(set(next_labels.values())) > len(set(old.values()))
        partitions.append(next_labels)
        budget()


def pair_distances(graph, budget=lambda: None):
    immediate = {state: {label: p for label, (p, _) in edges.items()} for state, edges in graph.items()}
    backwards = defaultdict(set)
    distances = {}
    for pair in combinations(sorted(graph), 2):
        left, right = pair
        if immediate[left] != immediate[right]:
            distances[pair] = 1
        else:
            for label in graph[left]:
                a, b = graph[left][label][1], graph[right][label][1]
                if a != b:
                    backwards[tuple(sorted((a, b)))].add(pair)
        budget()
    pending = deque(distances)
    while pending:
        pair = pending.popleft()
        for earlier in backwards.get(pair, ()):
            if earlier not in distances:
                distances[earlier] = distances[pair] + 1
                pending.append(earlier)
        budget()
    return distances


def prefixes(graph, start):
    words = {start: []}
    pending = deque([start])
    while pending:
        state = pending.popleft()
        for label, (_, successor) in sorted(graph[state].items()):
            if successor not in words:
                words[successor] = words[state] + [list(label)]
                pending.append(successor)
    return words


def access_depths(graph, starts):
    depths = {state: 0 for state in starts}
    frontier = set(starts)
    depth = 0
    while frontier:
        depth += 1
        frontier = {target for state in frontier for _, target in graph[state].values()} - depths.keys()
        depths.update((state, depth) for state in frontier)
    return depths


def path(graph, state, labels):
    probability = Fraction(1)
    for label in labels:
        edge = graph[state].get(tuple(label))
        if edge is None:
            return Fraction(0), None
        weight, state = edge
        probability *= weight
    return probability, state


def audit_word_masses(graph, labels):
    masses = {state: Fraction(1) for state in graph}
    for label in reversed(labels):
        updated = {}
        for state, edges in graph.items():
            edge = edges.get(tuple(label))
            updated[state] = edge[0] * masses[edge[1]] if edge else Fraction(0)
        masses = updated
    return masses


def distinguishing_word(graph, partitions, pair, depth):
    left, right = pair
    a, b = graph[left], graph[right]
    if depth == 1:
        label = next(label for label in sorted(a.keys() | b.keys())
                     if a.get(label, (0, None))[0] != b.get(label, (0, None))[0])
        return [list(label)]
    previous = partitions[depth - 1]
    label = next(label for label in sorted(a) if previous[a[label][1]] != previous[b[label][1]])
    assert a[label][0] == b[label][0]
    return [list(label)] + distinguishing_word(graph, partitions, (a[label][1], b[label][1]), depth - 1)


def summarize(states, neutral, groups, distinct):
    pairs = [pair for pair in combinations(sorted(states), 2) if pair[0][:2] == pair[1][:2]]
    all_differences = [(distance, pair) for pair in pairs if (distance := distinct(pair))]
    neutral_differences = [(distance, pair) for distance, pair in all_differences
                           if pair[0] in neutral and pair[1] in neutral]
    neutral_pairs = sum(pair[0] in neutral and pair[1] in neutral for pair in pairs)
    summary = dict(states=len(states), deterministic_minimum=len(set(groups.values())),
                   neutral_states=len(neutral), neutral_minimum=len({groups[s] for s in neutral}),
                   same_address_pairs=len(pairs), distinguished_same_address_pairs=len(all_differences),
                   neutral_same_address_pairs=neutral_pairs,
                   neutral_distinguished_same_address_pairs=len(neutral_differences),
                   age_observable_after_neutral=bool(neutral_differences))
    return summary, min(neutral_differences, default=None)


def calculate(graph, starts, audit, expected, budget):
    assert set(access_depths(graph, starts)) == set(graph)
    if audit:
        distances = pair_distances(graph, budget)
        groups = {tuple(row['state']): row['class_id'] for row in expected['partition']}
        assert len(groups) == len(expected['partition']) == len(graph) and set(groups) == set(graph)
        for pair in combinations(sorted(graph), 2):
            assert (groups[pair[0]] != groups[pair[1]]) == (pair in distances)
        neutral = access_depths(graph, {NEUTRAL})
        summary, selected = summarize(graph, neutral, groups, distances.get)
        assert summary == expected['summary'] and max(distances.values(), default=0) == expected['refinement_depth']
        proof = expected['witness']
        if selected is None:
            assert proof is None
        else:
            depth, pair = selected
            assert proof['states'] == list(map(list, pair)) and len(proof['suffix']) == depth
            for state, prefix in zip(pair, proof['prefixes']):
                assert len(prefix) == neutral[state] and path(graph, NEUTRAL, prefix)[1] == state
            masses = audit_word_masses(graph, proof['suffix'])
            probabilities = [masses[state] for state in pair]
            assert probabilities[0] != probabilities[1] and list(map(str, probabilities)) == proof['probabilities']
        return dict(status='AUDIT_PASS', audited_unordered_pairs=len(graph) * (len(graph) - 1) // 2,
                    summary=summary, independently_verified_witness=proof)

    partitions = refine(graph, budget)
    groups = partitions[-1]
    neutral = prefixes(graph, NEUTRAL)

    def distinct(pair):
        return next((depth for depth, layer in enumerate(partitions) if layer[pair[0]] != layer[pair[1]]), None)

    summary, selected = summarize(graph, neutral, groups, distinct)
    proof = None
    if selected is not None:
        depth, pair = selected
        suffix = distinguishing_word(graph, partitions, pair, depth)
        probabilities = [path(graph, state, suffix)[0] for state in pair]
        assert probabilities[0] != probabilities[1]
        proof = dict(states=list(map(list, pair)), prefixes=[neutral[state] for state in pair],
                     suffix=suffix, probabilities=list(map(str, probabilities)))
    return dict(status='COMPLETE', summary=summary, witness=proof,
                partition=[dict(state=list(state), class_id=group) for state, group in sorted(groups.items())],
                refinement_depth=len(partitions) - 1)


def main(audit=False):
    phase = 'auditor' if audit else 'producer'
    reg = load('data/metadata/E1185_registration.json')
    assert reg['source'] == SOURCE and reg['sha256'] == SOURCE_SHA
    for path_name, digest in reg['bindings'].items():
        assert path_name != SOURCE and not path_name.startswith('data/raw/') and sha(path_name) == digest
    expected = None
    if audit:
        previous = load(f'{OUT}/producer_complete.json')
        assert sha(f'{OUT}/producer.json.gz') == previous['sha256']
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
        graph, starts = parse_model(json.loads(decoded))
        result = calculate(graph, starts, audit, expected, budget)
        path_name = f'{OUT}/{phase}.json.gz'
        write(path_name, result, True)
        budget()
        assert (ROOT / path_name).stat().st_size <= 64 * 1024**2
        receipt = dict(status=result['status'], seconds=time.monotonic() - start, sha256=sha(path_name),
                       decoded_bytes=len(decoded), summary=result['summary'])
        write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
              seconds=time.monotonic() - start, no_retry=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

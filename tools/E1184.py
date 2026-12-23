"""Exact reachability and integer stock for the pinned Izumo apparatus."""

from bisect import bisect_left
from collections import Counter, defaultdict, deque
import csv
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import io
import json
from math import gcd, lcm
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1171 import load, readgz, sha, write

SPACE = 'SPACE'
UNITS = set('q cfh ch cph cth p sh ckh f k o t a d e s i l y r m n g'.split())
FIELDS = 'state_1 state_2 output stop_number multiplicity class safety'.split()
OUT = 'results/E1184'
EXPECTED = dict(occupied_compartments=127, main_rows=430, main_tablets=600,
                reachable_compartments=113, reachable_rows=414, reachable_tablets=584,
                reachable_empty_states=0)


@dataclass(frozen=True)
class Tablet:
    glyph: str
    threshold: int
    count: int


def parse_inventory(data, start=False):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    assert reader.fieldnames == FIELDS
    rows = defaultdict(list)
    seen = set()
    safety_tablets = 0
    for row in reader:
        assert set(row) == set(FIELDS) and all(value is not None for value in row.values())
        address = row['state_1'], row['state_2']
        tablet = Tablet(row['output'], int(row['stop_number']), int(row['multiplicity']))
        assert tablet.glyph in UNITS and 1 <= tablet.threshold <= 1024 and 1 <= tablet.count <= 600
        assert row['safety'] in ('0', '1') and row['class']
        assert all(address) if start else set(address) <= (UNITS | {SPACE})
        identity = address, tablet.glyph, tablet.threshold
        assert identity not in seen
        seen.add(identity)
        rows[address].append(tablet)
        safety_tablets += int(row['safety']) * tablet.count
    if start:
        assert len(rows) == 1 and safety_tablets == 0
        reservoir = next(iter(rows.values()))
        assert set(reservoir) == {Tablet('k', 8, 6), Tablet('f', 8, 1), Tablet('p', 8, 1)}
        return reservoir
    assert safety_tablets == 14
    return dict(rows)


def start_states(reservoir):
    assert all(t.threshold > 1 for t in reservoir)
    return {(SPACE, SPACE, 0)} | {(SPACE, t.glyph, 1) for t in reservoir}


def reach(stock, starts, budget=lambda: None):
    pending = deque(sorted(starts))
    visited = set(starts)
    while pending:
        a, b, prior_age = pending.popleft()
        for tablet in stock.get((a, b), ()):
            age = prior_age + 1
            successor = (tablet.glyph, SPACE, 0) if age >= tablet.threshold else (b, tablet.glyph, age)
            if successor not in visited:
                visited.add(successor)
                pending.append(successor)
        budget()
    return visited


def audit_reach(stock, starts, budget=lambda: None):
    found = set(starts)
    frontier = set(starts)
    while frontier:
        successors = set()
        for left, right, old_age in frontier:
            for glyph, threshold in [(t.glyph, t.threshold) for t in stock.get((left, right), ())]:
                if threshold > old_age + 1:
                    successors.add((right, glyph, old_age + 1))
                else:
                    successors.add((glyph, SPACE, 0))
            budget()
        frontier = successors - found
        found |= frontier
    return found


def diagnostics(stock, states):
    active = {state[:2] for state in states}
    return dict(occupied_compartments=len(stock), main_rows=sum(map(len, stock.values())),
                main_tablets=sum(t.count for rows in stock.values() for t in rows),
                reachable_compartments=len(active & stock.keys()),
                reachable_rows=sum(len(stock.get(key, ())) for key in active),
                reachable_tablets=sum(t.count for key in active for t in stock.get(key, ())),
                reachable_empty_states=sum(state[:2] not in stock for state in states))


def ages_by_address(states):
    ages = defaultdict(list)
    for left, right, old_age in sorted(states):
        ages[left, right].append(old_age + 1)
    return ages


def primitive(stock, states):
    compiled = {}
    records = []
    for address, ages in sorted(ages_by_address(states).items()):
        classes = defaultdict(list)
        for tablet in stock[address]:
            classes[tablet.glyph, bisect_left(ages, tablet.threshold)].append(tablet)
        class_weights = {key: sum(t.count for t in tablets) for key, tablets in classes.items()}
        divisor = gcd(*class_weights.values())
        reduced = []
        outcomes = []
        for (glyph, onset), tablets in sorted(classes.items()):
            count = class_weights[glyph, onset] // divisor
            threshold = min(t.threshold for t in tablets)
            reduced.append(Tablet(glyph, threshold, count))
            outcomes.append(dict(glyph=glyph, first_stopping_index=onset, representative_threshold=threshold,
                                 original_thresholds=sorted(t.threshold for t in tablets),
                                 original_count=class_weights[glyph, onset], primitive_count=count))
        compiled[address] = reduced
        records.append(dict(address=list(address), emission_ages=ages, original_rows=len(stock[address]),
                            original_total=sum(class_weights.values()), divisor=divisor,
                            primitive_total=sum(t.count for t in reduced), classes=outcomes))
    return compiled, records


def kernel(stock, state):
    weights = Counter()
    tablets = stock[state[:2]]
    for tablet in tablets:
        weights[tablet.glyph, tablet.threshold <= state[2] + 1] += tablet.count
    total = sum(weights.values())
    return {key: Fraction(count, total) for key, count in weights.items()}


def audit_kernel(stock, state):
    tablets = stock[state[:2]]
    total = sum(t.count for t in tablets)
    rows = {}
    for glyph in {t.glyph for t in tablets}:
        glyph_rows = [t for t in tablets if t.glyph == glyph]
        end = sum(t.count for t in glyph_rows if t.threshold - 1 <= state[2])
        continuation = sum(t.count for t in glyph_rows) - end
        if end:
            rows[glyph, True] = Fraction(end, total)
        if continuation:
            rows[glyph, False] = Fraction(continuation, total)
    return rows


def audit_classes(stock, address, ages):
    probabilities = {}
    kernels = [audit_kernel(stock, (*address, age - 1)) for age in ages]
    glyphs = sorted({glyph for glyph, _ in kernels[0]})
    for glyph in glyphs:
        marginal = sum(kernels[0].get((glyph, stop), 0) for stop in (False, True))
        previous = Fraction(0)
        for index, rows in enumerate(kernels):
            assert sum(rows.get((glyph, stop), 0) for stop in (False, True)) == marginal
            ending = rows.get((glyph, True), Fraction(0))
            assert ending >= previous
            if ending > previous:
                probabilities[glyph, index] = ending - previous
            previous = ending
        if marginal > previous:
            probabilities[glyph, len(ages)] = marginal - previous
    assert sum(probabilities.values()) == 1
    return probabilities, lcm(*(mass.denominator for mass in probabilities.values()))


def reservoir_law(reservoir):
    counts = Counter()
    for tablet in reservoir:
        counts[tablet.glyph] += tablet.count
    total = sum(counts.values())
    return {glyph: Fraction(count, total) for glyph, count in counts.items()}


def serialized_kernel(stock, states, evaluator):
    return [dict(state=list(state), outcomes=[[glyph, end, str(weight)]
                 for (glyph, end), weight in sorted(evaluator(stock, state).items())]) for state in sorted(states)]


def calculation(stock, reservoir, audit, expected, budget):
    starts = start_states(reservoir)
    walk = audit_reach if audit else reach
    states = walk(stock, starts, budget)
    source = diagnostics(stock, states)
    if source != EXPECTED:
        result = dict(status='REACHABILITY_MISMATCH', observed=source, expected=EXPECTED,
                      states=[list(s) for s in sorted(states)])
        if audit:
            assert result == expected
        return result
    if audit:
        assert expected['observed'] == source
        rows = expected['compartments']
        reduced = {}
        minimums = {}
        by_address = ages_by_address(states)
        assert [tuple(r['address']) for r in rows] == sorted(by_address)
        for row in rows:
            address = tuple(row['address'])
            ages = by_address[address]
            probabilities, minimum = audit_classes(stock, address, ages)
            assert row['emission_ages'] == ages and row['primitive_total'] == minimum
            assert row['original_total'] == sum(t.count for t in stock[address])
            assert row['original_rows'] == len(stock[address])
            mass = {(r['glyph'], r['first_stopping_index']): Fraction(r['primitive_count'], minimum)
                    for r in row['classes']}
            assert mass == probabilities and len(mass) == len(row['classes'])
            for item in row['classes']:
                thresholds = sorted(t.threshold for t in stock[address] if t.glyph == item['glyph']
                                    and sum(age < t.threshold for age in ages) == item['first_stopping_index'])
                assert item['original_thresholds'] == thresholds and item['representative_threshold'] == thresholds[0]
                assert item['original_count'] == sum(t.count for t in stock[address]
                                                     if t.glyph == item['glyph'] and t.threshold in thresholds)
            assert row['divisor'] * minimum == row['original_total']
            reduced[address] = [Tablet(r['glyph'], r['representative_threshold'], r['primitive_count'])
                                for r in row['classes']]
            minimums[address] = minimum
            budget()
        assert sum(minimums.values()) == expected['primitive_main_tablets']
        assert sum(map(len, reduced.values())) == expected['primitive_main_rows']
        assert walk(reduced, starts, budget) == states
        assert serialized_kernel(stock, states, audit_kernel) == expected['kernel']
        assert serialized_kernel(reduced, states, audit_kernel) == expected['kernel']
        start = reservoir_law(reservoir)
        assert {glyph: str(mass) for glyph, mass in start.items()} == expected['start_law']
        assert lcm(*(mass.denominator for mass in start.values())) == expected['primitive_start_tablets']
        assert expected['reduces_beyond_unreachable'] == (sum(minimums.values()) < source['reachable_tablets'])
        assert expected['reachable_state_count'] == len(states)
        return dict(status='AUDIT_PASS', audited_compartments=len(minimums), audited_states=len(states),
                    minimum_main=sum(minimums.values()), minimum_start=expected['primitive_start_tablets'])
    reduced, rows = primitive(stock, states)
    assert reach(reduced, starts, budget) == states
    original = serialized_kernel(stock, states, kernel)
    assert serialized_kernel(reduced, states, kernel) == original
    minimum = sum(t.count for tablets in reduced.values() for t in tablets)
    start = reservoir_law(reservoir)
    start_divisor = gcd(*(t.count for t in reservoir))
    return dict(status='COMPLETE', observed=source, reachable_state_count=len(states), kernel=original,
                compartments=rows, primitive_main_tablets=minimum, primitive_main_rows=sum(map(len, reduced.values())),
                reduces_beyond_unreachable=minimum < source['reachable_tablets'],
                start_law={glyph: str(mass) for glyph, mass in start.items()},
                primitive_start_tablets=sum(t.count for t in reservoir) // start_divisor)


def main(audit=False):
    phase = 'auditor' if audit else 'producer'
    reg = load('data/metadata/E1184_registration.json')
    for path, digest in reg['bindings'].items():
        assert not path.startswith('data/raw/') and sha(path) == digest
    sources = reg['sources']
    assert list(sources) == ['main_inventory', 'start_inventory']
    expected = None
    if audit:
        previous = load(f'{OUT}/producer_complete.json')
        assert sha(f'{OUT}/producer.json.gz') == previous['sha256']
        expected = readgz(f'{OUT}/producer.json.gz')
    write(f'{OUT}/{phase}_started.json', dict(sources=sources, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed = []

    def budget():
        assert time.monotonic() - start < 300

    try:
        inputs = {}
        for name, item in sources.items():
            path = ROOT / item['path']
            assert path.resolve().is_relative_to(ROOT) and path.stat().st_size == item['bytes'] <= 65536
            consumed.append(name)
            data = path.read_bytes()
            assert hashlib.sha256(data).hexdigest() == item['sha256']
            inputs[name] = parse_inventory(data, start=name == 'start_inventory')
        result = calculation(inputs['main_inventory'], inputs['start_inventory'], audit, expected, budget)
        path = f'{OUT}/{phase}.json.gz'
        write(path, result, True)
        budget()
        assert (ROOT / path).stat().st_size <= 64 * 1024**2
        receipt = dict(status=result['status'], phase=phase, seconds=time.monotonic() - start,
                       sha256=sha(path), bytes=(ROOT / path).stat().st_size, consumed=consumed,
                       summary={key: value for key, value in result.items() if key not in ('kernel', 'compartments', 'states')})
        write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
              consumed=consumed, unused_passes_retired=True, seconds=time.monotonic() - start))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

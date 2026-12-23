"""Test same-line run-length agreement given exact page-scaffold totals."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
from math import lcm
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1701 as lifecycle

base, page = lifecycle.base, lifecycle.page
SOURCE = {'results/E1703/producer.json.gz': 'a7dd21c6e619edcd20350a2af7243025bdc3654496ef53f89ab6e3014f51938b'}
OUT = 'results/E1704'
REG = 'data/metadata/E1704_registration.json'
PROTOCOL = 'experiments/E1704_LOCAL_RUN_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1704.py'
VIEWS = ('ZL_EVA', 'IT_EVA')
SIGNS = ('i', 'e')
PANELS = ('FULL', 'ANCHOR')


def project(ledger, sign):
    rows, sites = [], set()
    for row in ledger:
        assert len(row) == 17
        locus, word, group, _, _, actual, start, length = row[:8]
        page_id, scaffold, anchor = row[11:14]
        assert actual == sign and locus.rsplit('.', 1)[0] == page_id
        assert (locus, word, start) not in sites and length > 0 and word > 0
        assert isinstance(anchor, bool) and len(scaffold) == 64
        sites.add((locus, word, start))
        rows.append((locus, word, group, page_id, scaffold, length, anchor))
    return rows


def pairs(rows, audit):
    if audit:
        return [(i, j) for i, j in combinations(range(len(rows)), 2)
                if rows[i][:1] == rows[j][:1] and rows[i][1] != rows[j][1]]
    by_line = defaultdict(list)
    for i, row in enumerate(rows):
        by_line[row[0]].append(i)
    return sorted((i, j) for indices in by_line.values() for i, j in combinations(indices, 2)
                  if rows[i][1] != rows[j][1])


def equal_count(lengths, edges):
    return sum(lengths[i] == lengths[j] for i, j in edges)


def cell_projection(rows, audit):
    cells = defaultdict(list)
    for row in rows:
        cells[row[2:5]].append(row)
    dispositions = Counter()
    active = []
    for (group, page_id, key), events in sorted(cells.items()):
        ordered = sorted(events)
        labels = [r[5] for r in ordered]
        counts = Counter(labels)
        if len(counts) < 2:
            dispositions['CONSTANT'] += 1
            continue
        edges = pairs(ordered, audit)
        if not edges:
            dispositions['NO_SAME_LINE_PAIR'] += 1
            continue
        dispositions['ACTIVE'] += 1
        n = len(labels)
        numerator = sum(c*(c-1) for c in counts.values())
        p = Fraction(numerator, n*(n-1))
        active.append((group, page_id, key, labels, edges, p))
    return active, dict(sorted(dispositions.items()))


def assess(rows, panel, seed, audit, budget):
    active, dispositions = cell_projection(rows, audit)
    denominator = Counter()
    expectations = defaultdict(Fraction)
    observed = Counter()
    ledger = []
    for group, page_id, key, lengths, edges, p in active:
        n = len(edges)
        matches = equal_count(lengths, edges)
        denominator[group] += n
        expectations[group] += n*p
        observed[group] += matches
        ledger.append(dict(group=group, page=page_id, scaffold=key, lengths=lengths,
                           pairs=edges, observed=matches, expected=str(n*p)))
    n, g = sum(denominator.values()), len(denominator)
    minimum = (30, 10) if panel == 'FULL' else (20, 8)
    passes = n >= minimum[0] and g >= minimum[1]
    result = dict(support=dict(pairs=n, groups=g, passes=passes), dispositions=dispositions, cells=ledger)
    if not passes:
        return result
    common = lcm(*denominator.values())
    weights = {group: common // d for group, d in denominator.items()}
    scale = common*g
    obs = sum(observed[group] * w for group, w in weights.items())
    expected = sum(expectations[group] * w for group, w in weights.items())
    delta = Fraction(obs - expected, scale)
    rng = Random(seed)
    draws = []
    for i in range(1999):
        if i % 50 == 0:
            budget()
        total = 0
        for group, _, _, lengths, edges, _ in active:
            order = list(range(len(lengths)))
            rng.shuffle(order)
            if audit:
                matches = sum(lengths[order[a]] == lengths[order[b]] for a, b in edges)
            else:
                matches = equal_count([lengths[j] for j in order], edges)
            total += weights[group]*matches
        draws.append(total)
    tail = 1 + sum(abs(d - expected) >= abs(obs - expected) for d in draws)
    ordered = sorted(draws)
    return result | dict(observed=str(Fraction(obs, scale)), expected=str(expected / scale),
                         delta=str(delta), rank=str(Fraction(tail, len(draws) + 1)),
                         group_pairs=dict(sorted(denominator.items())), draws=draws, denominator=scale,
                         envelope=[str(Fraction(ordered[i] - expected, scale)) for i in (49, 999, 1949)])


def decision(views):
    panels = [v[p] for v in views.values() for p in PANELS]
    if not all(p['support']['passes'] for p in panels):
        return 'UNASSESSABLE_ALLOCATION_SUPPORT'
    for direction, name in ((1, 'EXCESS'), (-1, 'DEFICIT')):
        if all(direction * Fraction(p['delta']) > 0 for p in panels) and all(
                direction * Fraction(v['FULL']['delta']) >= Fraction(1, 10)
                and Fraction(v['FULL']['rank']) <= Fraction(1, 20) for v in views.values()):
            return name + '_LOCAL_LENGTH_AGREEMENT'
    return 'UNRESOLVED_LOCAL_LENGTH_ALLOCATION'


def evaluate(payload, audit, budget, checkpoint, owned):
    assert owned or payload['anchors'] == 4665
    result = {}
    for j, sign in enumerate(SIGNS):
        result[sign] = {}
        for i, view in enumerate(VIEWS):
            rows = project(payload['signs'][sign][view]['ledger'], sign)
            panels = {}
            for k, panel in enumerate(PANELS):
                subset = [r for r in rows if panel == 'FULL' or r[6]]
                panels[panel] = assess(subset, panel, 1704000 + 100*i + 10*j + k, audit, budget)
                checkpoint(dict(view=view, sign=sign, panel=panel, support=panels[panel]['support']))
            result[sign][view] = panels
    flags = {s: decision(r) for s, r in result.items()}
    return dict(outcome=flags['i'], decisions=flags, signs=result)


def qualify():
    labels = (1, 1, 2, 3, 3)
    edges = [(0, 1), (1, 2), (3, 4)]
    outcomes = [equal_count(p, edges) for p in set(permutations(labels))]
    expected = Fraction(sum(outcomes), len(outcomes))
    assert expected == len(edges) * Fraction(4, 5*4)
    assert min(outcomes) < expected < max(outcomes)


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        with (ROOT / out / f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(lifecycle.prior.encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            result = evaluate(lifecycle.load_checked(path, digest), audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(freeze=freeze,
                   error_type=type(error).__name__, error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT + '/owned/' + str(time.time_ns())
    base.write(out + '/started.json', dict(native_payload_reads=0))
    qualify()
    signs = {s: {v: {'ledger': []} for v in VIEWS} for s in SIGNS}
    for sign in SIGNS:
        for view in VIEWS:
            ledger = signs[sign][view]['ledger']
            for g in range(41):
                page_id = f'page{g}'
                for c in range(5):
                    key = sha256(str(c).encode()).hexdigest()
                    for line in range(3):
                        locus = f'{page_id}.{c * 3 + line}'
                        for j in range(4):
                            length = 1 + (j % 2 if sign == 'e' else line % 2)
                            ledger.append([locus, j+1, f'group{g}', 0, '', sign, 1, length,
                                           (), '', '', page_id, key, True, False, [], []])
    path = out + '/invented.json.gz'
    (ROOT / path).write_bytes(gzip.compress(lifecycle.prior.encode(dict(signs=signs)), mtime=0))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, out, audit, '0' * 40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out + '/producer.json.gz')
    assert r['decisions'] == {'i': 'EXCESS_LOCAL_LENGTH_AGREEMENT', 'e': 'DEFICIT_LOCAL_LENGTH_AGREEMENT'}
    base.write(out + '/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['exhaustive multiset expectation', '9840 invented run events and opposed decisions',
                'all group-scaled random draws reproduced exactly']))
    print(out + '/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    print(json.dumps(run_once(*next(iter(SOURCE.items())), OUT, audit, freeze)))


if __name__ == '__main__':
    main()

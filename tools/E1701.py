"""Measure exact sensitivity to hidden breaks or thirds in agreed doubles."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1700 as prior

base, page = prior.base, prior.page
SOURCE = {
    'results/E1699/producer.json.gz': '6d020e27ae2e7324b358058b6e744ed811824ba1d4f1e26f391fd4d539b95fe3',
    'results/E1700/producer.json.gz': 'd88561b10de45fdc88432080853cadd699b1cffbcf27681714161c75dbfb8134',
}
OUT = 'results/E1701'
REG = 'data/metadata/E1701_registration.json'
PROTOCOL = 'experiments/E1701_SHARED_DOUBLE_INTERVENTION_PROTOCOL.md'
CODE = 'tools/E1701.py'
MECHANISMS = {'SPLIT': (1, -1, 0), 'EXTEND': (0, 0, 1)}


def eligible(anchored, spans):
    by_line = {r['locus']: r for r in spans}
    assert len(by_line) == len(anchored) == len(spans)
    assert len({r['locus'] for r in anchored}) == len(by_line)
    groups = {s: Counter() for s in prior.SIGNS}
    for line in anchored:
        span = by_line[line['locus']]
        assert span['group'] == line['group']
        pairs = {tuple(p) for p in span['anchors']}
        for sign in prior.SIGNS:
            for i, j, n in line['anchored'][sign]:
                assert (i, j) in pairs and n > 0
                if n == 2:
                    groups[sign][line['group']] += 1
    return groups


def intervention(state, k, shift):
    altered = tuple(x + k * d for x, d in zip(state, shift, strict=True))
    n, a, b = altered
    assert n > 0 and n >= a >= b >= 0
    return altered


def choices(states, caps, shift, exhaustive=False):
    result = {}
    for g, rows in states.items():
        cap = caps[g]
        counts = range(cap + 1) if exhaustive else sorted({0, cap})
        candidates = []
        for state, mask in rows:
            for k in counts:
                n, a, b = intervention(state, k, shift)
                candidates.append((Fraction(2 * a, n), -Fraction(b, n), (tuple(state), mask, k)))
        result[g] = candidates
    return result


def evaluate_budget(states, caps, shift, audit, budget):
    lines = choices(states, caps, shift)
    lower, t, selected, knots = prior.bound.optimum(lines, audit, budget)
    if audit:
        for g, (_, chosen) in selected.items():
            for row, _ in states[g]:
                for k in range(caps[g] + 1):
                    n, a, b = intervention(row, k, shift)
                    assert t * Fraction(2 * a, n) - Fraction(b, n) - t*t >= chosen
    altered = [intervention(state, k, shift) for (state, _, k), _ in selected.values()]
    upper, x, y = prior.difference(altered)
    assert lower <= upper
    return lower, upper, t, selected, knots, x, y


def sensitivity(sign, archive, stock, mechanism, audit, budget, checkpoint):
    states = archive['frontier']
    counts = {g: stock[g] for g in states}
    shift = MECHANISMS[mechanism]
    assert all(c <= archive['fixed'][g][1] - archive['fixed'][g][2] for g, c in counts.items())
    grid = sorted({Fraction(), Fraction(1)} | {
        Fraction(k, c) for c in counts.values() for k in range(1, c + 1)
    })
    assert len(grid) <= 4000
    history, certs = {}, {}

    def check(index):
        if index not in history:
            budget()
            ceiling = grid[index]
            caps = {g: int(ceiling * c) for g, c in counts.items()}
            low, high, t, selected, knots, x, y = evaluate_budget(states, caps, shift, audit, budget)
            row = dict(ceiling=str(ceiling), lower=str(low), upper=str(high), dual=str(t),
                       knots=knots, moments=[str(x), str(y)], maximum_edits=sum(caps.values()))
            for g, ((state, mask, k), _) in selected.items():
                assert tuple(state) == prior.replay(tuple(archive['fixed'][g]), archive['choices'][g], int(mask, 16))
                assert 0 <= k <= caps[g]
            history[index] = row
            certs[index] = {
                g: dict(state=state, mask=mask, edits=k, term=str(term))
                for g, ((state, mask, k), term) in selected.items()
            }
            checkpoint(dict(sign=sign, mechanism=mechanism, **row))
        return Fraction(history[index]['lower']), Fraction(history[index]['upper'])

    low, high = 0, len(grid) - 1
    assert check(low)[0] == Fraction(archive['exact_lower']) > 0
    full = high
    upper_index = None
    if check(full)[0] > 0:
        low = full
        status = 'EXCLUDED_ALL_ELIGIBLE'
    else:
        while high - low > 1:
            middle = (low + high) // 2
            if check(middle)[0] > 0:
                low = middle
            else:
                high = middle
        if check(high)[1] <= 0:
            upper_index = high
            status = 'EXACT_THRESHOLD'
        elif check(full)[1] <= 0:
            upper_index = full
            status = 'BRACKETED_THRESHOLD'
        else:
            status = 'LOWER_EXCLUSION_ONLY'
    return dict(status=status, eligible_doubles=counts, budget_breakpoints=len(grid),
                excluded_through=str(grid[low]), escape_at=None if upper_index is None else str(grid[upper_index]),
                evaluated=[history[i] for i in sorted(history)],
                certificates={str(grid[i]): certs[i] for i in sorted({low, high, full, upper_index} - {None})})


def evaluate(a, b, audit, budget, checkpoint, owned):
    counts = eligible(a['lines'], b['lines'])
    assert owned or (len(a['lines']) == 679 and b['projection']['exact_anchors'] == 4665)
    return dict(outcome='SHARED_DOUBLE_SENSITIVITY', signs={
        sign: {m: sensitivity(sign, b['signs'][sign], counts[sign], m, audit, budget, checkpoint)
               for m in MECHANISMS}
        for sign in prior.SIGNS
    })


def load_checked(path, digest):
    raw = (ROOT / path).read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(gzip.decompress(raw))


def run_once(source, out, audit, freeze, owned):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak, consumed = 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512 * 1024**2 and time.monotonic() - start < 180

    try:
        values = []
        for j, (path, digest) in enumerate(source.items()):
            base.write(f'{out}/{phase}_source_{j}.json', dict(path=path, sha256=digest))
            consumed.append(path)
            values.append(load_checked(path, digest))
        with (ROOT / out / f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(prior.encode(row))
                progress.flush()
                assert progress.tell() < 4 * 1024**2
            result = evaluate(*values, audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(
            error_type=type(error).__name__, error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def qualify():
    groups = {'A': [((8, 6, 1), '0x0'), ((9, 7, 0), '0x1')],
              'B': [((7, 5, 0), '0x0'), ((8, 6, 1), '0x1')]}
    for shift in MECHANISMS.values():
        for i, j in product(range(5), repeat=2):
            caps = dict(A=i, B=j)
            low, high, *_ = evaluate_budget(groups, caps, shift, True, lambda: None)
            all_lines = choices(groups, caps, shift, True)
            other = prior.bound.optimum(all_lines, True, lambda: None)[0]
            actual = min(prior.difference([
                intervention(state, k, shift) for _, _, (state, _, k) in rows
            ])[0] for rows in product(*all_lines.values()))
            assert low == other and low <= actual <= high


def owned():
    out = OUT + '/owned/' + str(time.time_ns())
    base.write(out + '/started.json', dict(native_payload_reads=0))
    qualify()
    a, b = [], []
    fixed, varying = {}, {}
    for i in range(41):
        g = f'invented{i:02}'
        fixed[g] = (21 + i % 4, 15 + i % 3, 1 + i % 2)
        varying[g] = [(f'{g}.0', 0, (2, 1, 0), (3, 2, 0))]
        for j in range(16 + (i < 23)):
            l = f'{g}.{j}'
            anchors = [[1, 1], [2, 2]]
            lengths = [[1, 1, 2]] if j < 10 + i % 4 else []
            a.append(dict(locus=l, group=g, anchored={s: lengths for s in prior.SIGNS}))
            b.append(dict(locus=l, group=g, anchors=anchors))
    archive = {s: prior.assess(fixed, varying, i, False, lambda: None, lambda _: None, [0])
               for i, s in enumerate(prior.SIGNS)}
    sources = {}
    for name, payload in [('lengths', dict(lines=a)), ('spans', dict(lines=b, signs=archive))]:
        path = f'{out}/{name}.json.gz'
        (ROOT / path).write_bytes(gzip.compress(prior.encode(payload), mtime=0))
        sources[path] = base.sha(path)
    for audit in (False, True):
        receipt = run_once(sources, out, audit, '0' * 40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    result = base.readgz(out + '/producer.json.gz')
    assert all(r['escape_at'] is not None for m in result['signs'].values() for r in m.values())
    base.write(out + '/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['50 exhaustive toy hulls and integer envelopes', '679 invented aligned lines',
                'two complete invented input passes per phase', 'witness replay and exact rational audit']))
    print(out + '/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit') + 1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    print(json.dumps(run_once(SOURCE, OUT, audit, freeze, False)))


if __name__ == '__main__':
    main()

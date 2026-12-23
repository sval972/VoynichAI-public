"""Test retention and coordinated switching across preceding-y states."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1248 as margins
from tools.E1249 import project

base, opened = margins.base, margins.opened
OUT = 'results/E1252'
ENDPOINTS = ('copy', 'switch')


def path_counts(context, links, totals):
    remaining = [context.count(False), context.count(True)]
    states = {(0, 0, 0, 0, 0): 1}
    for i, after in enumerate(context):
        remaining[after] -= 1
        extended = Counter()
        for (no, yes, prior, agreement, aligned), count in states.items():
            for bit in (0, 1):
                used = no+bit*(not after), yes+bit*after
                if not all(n <= total <= n+left for n, total, left in zip(used, totals, remaining)):
                    continue
                r, a = agreement, aligned
                if i and links[i-1]:
                    r += prior == bit
                    a += (prior, bit) == (int(not after), int(after))
                extended[*used, bit, r, a] += count
        states = extended
    counts = Counter()
    for (_, _, _, agreement, aligned), count in states.items():
        counts[agreement, aligned] += count
    return counts


def assignment_counts(context, links, totals):
    sides = [[i for i, y in enumerate(context) if y == flag] for flag in (False, True)]
    pairs = [(i, i+1) if context[i] else (i+1, i) for i, link in enumerate(links) if link]
    counts = Counter()
    for before, after in product(*(combinations(slots, n) for slots, n in zip(sides, totals))):
        marked = set(before) | set(after)
        r = sum((y in marked) == (other in marked) for y, other in pairs)
        a = sum(y in marked and other not in marked for y, other in pairs)
        counts[r, a] += 1
    return counts


def cell(rows, ranks, audit):
    rows = sorted(rows, key=lambda r: (r['source_index'], r['position']))
    context = [r['previous_y'] for r in rows]
    marks = [r['q'] for r in rows]
    gaps = [ranks[b['source_index']]-ranks[a['source_index']] for a, b in zip(rows, rows[1:])]
    links = [gap > 0 and a != b for gap, a, b in zip(gaps, context, context[1:])]
    totals = [sum(q for q, y in zip(marks, context) if y == flag) for flag in (False, True)]
    bound = comb(context.count(False), totals[0])*comb(context.count(True), totals[1])
    observed = [sum(link and a == b for link, a, b in zip(links, marks, marks[1:])),
                sum(link and (a, b) == (y, not y) for link, a, b, y in zip(links, marks, marks[1:], context))]
    record = dict(slots=[[r['source_index'], r['position'], r['locus']] for r in rows],
                  previous_y=context, marked_by_context=totals, admitted_line_gaps=gaps,
                  links=links, assignments=bound, observed=observed)
    if bound > margins.CHOICE_CAP:
        return dict(record, status='OVER_CAP', variable=[False, False])
    if not any(links):
        return dict(record, status='CONSTANT', variable=[False, False], counts=[[0, 0, bound]])
    count = assignment_counts(context, links, totals) if audit else path_counts(context, links, totals)
    assert sum(count.values()) == bound and count[tuple(observed)] > 0
    varying = [len({scores[i] for scores in count}) > 1 for i in range(2)]
    return dict(record, status='VARIABLE' if any(varying) else 'CONSTANT', variable=varying,
                counts=[[r, a, n] for (r, a), n in sorted(count.items())])


def prepare(archive, audit, budget):
    empty = defaultdict(list)
    for row in archive['empty']:
        empty[row['page']].append(row)
    pages, groups, variable, informative = [], [set(), set()], [0, 0], [0, 0]
    seen = set()
    over_cap = links = slots = 0
    for page in archive['pages']:
        name, rows = page['page'], page['slots']
        assert name not in seen and all(row['page'] == name for row in rows)
        seen.add(name)
        all_rows = rows + empty.pop(name, [])
        flags = project(all_rows)
        ranks = {index: rank for rank, index in enumerate(sorted({r['source_index'] for r in all_rows}))}
        strata = defaultdict(list)
        assert len({r['group'] for r in rows}) == 1
        for row in rows:
            assert row['base']
            following = None if row['terminal'] else flags[row['source_index'], row['position']][1]
            strata[tuple(row['base']), row['role'], following].append(row)
        records = []
        for key, members in sorted(strata.items()):
            budget()
            value = cell(members, ranks, audit)
            value['key'] = [list(key[0]), *key[1:]]
            n = sum(value['links'])
            links += n
            slots += len(members)
            over_cap += value['status'] == 'OVER_CAP'
            for i in range(2):
                if value['variable'][i]:
                    groups[i].add(rows[0]['group'])
                    variable[i] += 1
                    informative[i] += n
            records.append(value)
        pages.append(dict(page=name, group=rows[0]['group'], cells=records))
    for rows in empty.values():
        project(rows)
    assert slots == archive['support']['eligible']
    support = dict(eligible_slots=slots, eligible_links=links, over_cap=over_cap,
                   by_endpoint={name: dict(variable_cells=variable[i], variable_links=informative[i],
                                           groups=len(groups[i])) for i, name in enumerate(ENDPOINTS)},
                   passes=all(n >= 12 and len(g) >= 6 for n, g in zip(variable, groups)))
    return dict(pages=pages, empty_only_pages=sorted(empty), support=support)


def effect(cells, budget):
    distribution = Counter({(0, 0): 1})
    observed = [0, 0]
    for cell in cells:
        if cell['status'] != 'VARIABLE':
            continue
        budget()
        observed = [a+b for a, b in zip(observed, cell['observed'])]
        extended = Counter()
        for (r, a), n in distribution.items():
            for rr, aa, nn in cell['counts']:
                extended[r+rr, a+aa] += n*nn
        distribution = extended
    total = sum(distribution.values())
    endpoints = {}
    for i, name in enumerate(ENDPOINTS):
        target = observed[i]
        expected = Fraction(sum(key[i]*n for key, n in distribution.items()), total)
        upper = Fraction(sum(n for key, n in distribution.items() if key[i] >= target), total)
        lr = Fraction(total << target, sum(n << key[i] for key, n in distribution.items()))
        endpoints[name] = dict(observed=target, expected=margins.rational(expected),
                               excess=margins.rational(target-expected), upper=margins.rational(upper),
                               lr=dict(exact=str(lr), log2=log2(lr.numerator)-log2(lr.denominator)))
    return dict(endpoints=endpoints, distribution=[[r, a, n] for (r, a), n in sorted(distribution.items())])


def analyze(results, budget):
    if not all(value['support']['passes'] for value in results.values()):
        return 'UNASSESSABLE_CONTEXT_CHANGE_SUPPORT', {}
    summaries = {}
    for view, value in results.items():
        value['effect'] = effect((c for page in value['pages'] for c in page['cells']), budget)
        summaries[view] = value['effect']['endpoints']
    keys = [(view, name) for view in summaries for name in ENDPOINTS]
    tails = [Fraction(summaries[view][name]['upper']['exact']) for view, name in keys]
    for (view, name), adjusted in zip(keys, margins.holm(tails)):
        summaries[view][name]['holm_upper'] = margins.rational(adjusted)
    for name, rival in (('copy', 'switch'), ('switch', 'copy')):
        if all(Fraction(v[name]['holm_upper']['exact']) <= Fraction(1, 20)
               and Fraction(v[name]['lr']['exact']) > max(1, Fraction(v[rival]['lr']['exact']))
               for v in summaries.values()):
            return ('COPY_RETENTION_SUPPORTED' if name == 'copy' else 'COORDINATED_SWITCH_SUPPORTED'), summaries
    return 'UNRESOLVED', summaries


def run(audit, read, write, budget, prior=None):
    results = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    outcome, summaries = analyze(results, budget)
    for view, result in results.items():
        if prior is not None:
            base.near(result, prior(view), view)
        write(view, result)
    return dict(outcome=outcome, summaries=summaries,
                support={view: result['support'] for view, result in results.items()})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1252_registration.json')
    closure = base.load('data/metadata/E1248_exposure_and_closure.json')
    assert not reg['sources'] and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert closure['result'] == 'LOCAL_SWITCH_SUPPORTED_AUDIT_PASS' and closure['remaining'] == 0
    allowed = reg['archives'][phase]
    assert allowed == closure[phase]['outputs']
    assert set(allowed) == {f'results/E1248/{phase}/{view}.json.gz' for view in base.VIEWS}
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1248/{phase}/{view}.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    def write(view, result):
        path = f'{OUT}/{phase}/{view}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2

    try:
        prior = (lambda view: base.readgz(f'{OUT}/producer/{view}.json.gz')) if audit else None
        result = run(audit, read, write, budget, prior)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, {k: producer[k] for k in result}, 'receipt')
        receipt = dict(result, status='AUDIT_PASS' if audit else 'COMPLETE', outputs=outputs,
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_q_context_change import fixture
    saved = {}
    inputs = fixture()
    produced = run(False, lambda _: inputs,
                   lambda view, result: saved.update({view: json.loads(json.dumps(result))}), lambda: None)
    audited = run(True, lambda _: inputs, lambda *_: None, lambda: None, saved.__getitem__)
    assert produced == audited and produced['outcome'] == 'COORDINATED_SWITCH_SUPPORTED', produced
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)

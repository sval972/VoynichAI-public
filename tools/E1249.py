"""Compare preceding and following predictors under exact line and form margins."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1248 as line_margin

base, opened = line_margin.base, line_margin.opened
OUT = 'results/E1249'
LAWS = {'flat': (0, 0), 'preceding': (1, 0), 'following': (0, 1), 'shared': (1, 1)}


def project(rows):
    lines = defaultdict(list)
    for row in rows:
        lines[row['source_index']].append(row)
    flags = {}
    for line in lines.values():
        line.sort(key=lambda r: r['position'])
        assert [r['position'] for r in line] == list(range(1, len(line)+1))
        assert len({(r['page'], r['group'], r['locus'], r['fold']) for r in line}) == 1
        for i, row in enumerate(line):
            terminal = i == len(line)-1
            assert row['terminal'] == terminal
            assert row['role'] == ('LAST' if terminal else 'SECOND' if i == 0 else 'INTERIOR')
            ending = row['base'][-1] if row['base'] else 'q'
            assert row['base'] or row['q']
            if not terminal:
                next_row = line[i+1]
                assert next_row['previous_y'] == (ending == 'y')
                following = bool(next_row['base']) and next_row['base'][-1] == 'y'
            else:
                following = False
            flags[row['source_index'], row['position']] = (not terminal and row['previous_y'], following)
    return flags


def joint(ids, edges, flanks, margins, by_line, by_form, audit):
    counts = Counter()
    if not audit:
        options = [combinations(rows, margins[v]) for v, rows in by_line.items()]
        form_totals = {v: margins[v] for v in by_form}
        for selection in product(*options):
            chosen = [i for block in selection for i in block]
            if Counter(edges[i][1] for i in chosen) == form_totals:
                counts[sum(flanks[i][0] for i in chosen), sum(flanks[i][1] for i in chosen)] += 1
    else:
        remaining = {v: margins[v] for v in by_line}
        cells = list(reversed(by_form))

        def visit(index, previous, following):
            if index == len(cells):
                if not any(remaining.values()):
                    counts[previous, following] += 1
                return
            cell = cells[index]
            for selected in combinations(by_form[cell], margins[cell]):
                for i in selected:
                    remaining[edges[i][0]] -= 1
                if min(remaining.values()) >= 0:
                    visit(index+1, previous+sum(flanks[i][0] for i in selected),
                          following+sum(flanks[i][1] for i in selected))
                for i in selected:
                    remaining[edges[i][0]] += 1

        visit(0, 0, 0)
    observed = tuple(sum(flanks[i][d]*edges[i][3] for i in ids) for d in (0, 1))
    assert counts[observed] > 0
    return list(observed), [[p, f, n] for (p, f), n in sorted(counts.items())]


def prepare(archive, audit, budget):
    empty_by_page = defaultdict(list)
    for row in archive['empty']:
        empty_by_page[row['page']].append(row)
    pages = []
    groups = set()
    variable = over_cap = 0
    seen = set()
    for page in archive['pages']:
        name, rows = page['page'], page['slots']
        assert name not in seen and all(row['page'] == name for row in rows)
        seen.add(name)
        flags = project(rows + empty_by_page.pop(name, []))
        edges = [(r['source_index'], (tuple(r['base']), r['role']), r['previous_y'], r['q']) for r in rows]
        flanks = [flags[r['source_index'], r['position']] for r in rows]
        assert len({r['group'] for r in rows}) == 1
        fixed, components = line_margin.components(edges)
        assert fixed == page['fixed'] and len(components) == len(page['components'])
        details = []
        for (ids, margins), original in zip(components, page['components']):
            budget()
            assert ids == original['slots']
            lines, nl = line_margin.choices(ids, edges, margins, 0)
            forms, nf = line_margin.choices(ids, edges, margins, 1)
            assert [nl, nf] == original['choice_bounds']
            record = dict(slots=ids, choice_bounds=[nl, nf])
            if max(nl, nf) > line_margin.CHOICE_CAP:
                assert original['status'] == 'OVER_CAP'
                over_cap += 1
                record['status'] = 'OVER_CAP'
            else:
                observed, counts = joint(ids, edges, flanks, margins, lines, forms, audit)
                moves = len({p-f for p, f, _ in counts}) > 1
                if moves:
                    variable += 1
                    groups.add(rows[0]['group'])
                record.update(observed=observed, counts=counts,
                              status='DIRECTION_VARIABLE' if moves else 'DIRECTION_CONSTANT')
            details.append(record)
        pages.append(dict(page=name, group=rows[0]['group'], fixed=fixed, components=details,
                          flanks=[list(flags[r['source_index'], r['position']]) for r in rows]))
    empty_pages = sorted(empty_by_page)
    for rows in empty_by_page.values():
        project(rows)
    support = dict(variable=variable, groups=len(groups), over_cap=over_cap, passes=variable >= 12 and len(groups) >= 6)
    return dict(pages=pages, empty_only_pages=empty_pages, support=support)


def effect(components, budget):
    distribution = Counter({(0, 0): 1})
    observed = [0, 0]
    for part in components:
        counts = part.get('counts', [])
        if len(counts) <= 1:
            continue
        budget()
        observed = [a+b for a, b in zip(observed, part['observed'])]
        extended = Counter()
        for (p, f), n in distribution.items():
            for a, b, m in counts:
                extended[p+a, f+b] += n*m
        distribution = extended
    weights = {name: sum(n << (a*p+b*f) for (p, f), n in distribution.items())
               for name, (a, b) in LAWS.items()}
    p0, f0 = observed
    ratios = {name: Fraction(weights['flat'] << (a*p0+b*f0), weights[name])
              for name, (a, b) in LAWS.items()}
    shared = [(p-f, n << (p+f)) for (p, f), n in distribution.items()]
    d = p0-f0
    upper = Fraction(sum(n for value, n in shared if value >= d), weights['shared'])
    lower = Fraction(sum(n for value, n in shared if value <= d), weights['shared'])
    mean = Fraction(sum(value*n for value, n in shared), weights['shared'])
    return dict(observed=observed, observed_difference=d, shared_mean=line_margin.rational(mean),
                upper=line_margin.rational(upper), lower=line_margin.rational(lower),
                ratios={k: dict(exact=str(v), log2=log2(v.numerator)-log2(v.denominator)) for k, v in ratios.items()},
                distribution=[[p, f, n] for (p, f), n in sorted(distribution.items())])


def analyze(results, budget):
    if not all(r['support']['passes'] for r in results.values()):
        return 'UNASSESSABLE_DIRECTION_SUPPORT', {}
    for result in results.values():
        result['effect'] = effect((p for row in result['pages'] for p in row['components']), budget)
    keys = [(view, direction) for view in results for direction in ('upper', 'lower')]
    tails = [Fraction(results[v]['effect'][d]['exact']) for v, d in keys]
    adjusted = dict(zip(keys, line_margin.holm(tails)))
    summaries = {}
    for view, result in results.items():
        result['effect']['holm'] = {d: line_margin.rational(adjusted[view, d]) for d in ('upper', 'lower')}
        summaries[view] = {k: v for k, v in result['effect'].items() if k != 'distribution'}
    for model, direction in (('preceding', 'upper'), ('following', 'lower')):
        if all(adjusted[view, direction] <= Fraction(1, 20)
               and Fraction(summary['ratios'][model]['exact']) >
               max(Fraction(r['exact']) for k, r in summary['ratios'].items() if k != model)
               for view, summary in summaries.items()):
            return model.upper() + '_DIRECTION_SUPPORTED', summaries
    return 'UNRESOLVED', summaries


def run(audit, read, write, budget, prior=None):
    results = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    outcome, summaries = analyze(results, budget)
    for view, result in results.items():
        if prior is not None:
            base.near(result, prior(view), view)
        write(view, result)
    return dict(outcome=outcome, summaries=summaries,
                support={view: r['support'] for view, r in results.items()})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1249_registration.json')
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
    from tests.test_q_flank_direction import fixture
    saved = {}
    inputs = fixture()
    produced = run(False, lambda _: inputs,
                   lambda view, result: saved.update({view: json.loads(json.dumps(result))}), lambda: None)
    audited = run(True, lambda _: inputs, lambda *_: None, lambda: None, saved.__getitem__)
    assert produced == audited and produced['outcome'] == 'PRECEDING_DIRECTION_SUPPORTED', produced
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)

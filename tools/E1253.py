"""Account for the original q-switch residual on shared and exclusive links."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1248 as margins
from tools.E1249 import project

base, opened = margins.base, margins.opened
OUT = 'results/E1253'
STUDIES = ('E1248', 'E1252')
TERMS = ('shared_observed', 'shared_reference', 'shared_IT_scored', 'shared_ZL_scored',
         'unmatched_IT', 'unmatched_ZL')


def expectation(sizes, marked, audit):
    no, yes = sizes
    k_no, k_yes = marked
    assert no > 0 and yes > 0
    if not audit:
        return Fraction(k_yes, yes)*Fraction(no-k_no, no)
    if not k_yes:
        return Fraction()
    return Fraction(comb(yes-1, k_yes-1)*comb(no-1, k_no), comb(yes, k_yes)*comb(no, k_no))


def page_rows(page, empty):
    rows = page['slots'] + empty
    flags = project(rows)
    by_slot, lines = {}, defaultdict(list)
    for row in rows:
        assert row['page'] == page['page']
        identity = row['source_index'], row['position']
        assert identity not in by_slot
        by_slot[identity] = row
        lines[row['source_index']].append(row)
    layouts, loci = {}, {}
    for i, values in lines.items():
        ordered = sorted(values, key=lambda r: r['position'])
        locus = ordered[0]['locus']
        layout = tuple(tuple(r['base']) for r in ordered)
        key = (page['page'], locus)
        assert key not in loci
        loci[key] = (ordered[0]['group'], layout)
        layouts[i] = layout
    return by_slot, layouts, loci, flags


def projection(original, saved, audit, budget):
    empty = defaultdict(list)
    for row in original['empty']:
        empty[row['page']].append(row)
    by_page = {page['page']: page for page in original['pages']}
    assert len(by_page) == len(original['pages'])
    assert set(by_page) == {page['page'] for page in saved['pages']}
    links, all_loci = {}, {}
    summed_observed, summed_expected = 0, Fraction()
    for page in saved['pages']:
        budget()
        name = page['page']
        rows, layouts, loci, flags = page_rows(by_page[name], empty.pop(name, []))
        assert not all_loci.keys() & loci.keys()
        all_loci.update(loci)
        for cell in page['cells']:
            form, role, following = cell['key']
            entries = [rows[index, position] for index, position, _ in cell['slots']]
            assert len(entries) == len(cell['previous_y']) and len(cell['links']) == len(entries)-1
            assert [(r['source_index'], r['position'], r['locus']) for r in entries] == [tuple(s) for s in cell['slots']]
            assert all(r['group'] == page['group'] and r['base'] == form and r['role'] == role
                       and (None if r['terminal'] else flags[r['source_index'], r['position']][1]) == following
                       for r in entries)
            prior = [r['previous_y'] for r in entries]
            assert prior == cell['previous_y']
            sizes = [prior.count(False), prior.count(True)]
            marked = [sum(r['q'] for r in entries if r['previous_y'] == y) for y in (False, True)]
            assert marked == cell['marked_by_context']
            assert cell['assignments'] == comb(sizes[0], marked[0])*comb(sizes[1], marked[1])
            scored = cell['status'] == 'VARIABLE'
            cell_expected, cell_observed = Fraction(), 0
            for a, b, active in zip(entries, entries[1:], cell['links']):
                distinct = a['source_index'] != b['source_index']
                assert active == (distinct and a['previous_y'] != b['previous_y'])
                if not active:
                    continue
                observed = int(a['q'] == a['previous_y'] and b['q'] == b['previous_y'])
                expected = expectation(sizes, marked, audit)
                cell_observed += observed
                cell_expected += expected
                positions = tuple((r['locus'], r['position']) for r in (a, b))
                line_forms = tuple(layouts[r['source_index']] for r in (a, b))
                key = (name, page['group'], positions, line_forms, tuple(form), role, following, a['previous_y'])
                assert key not in links
                links[key] = (observed, expected, scored)
            assert cell_observed == cell['observed'][1]
            if scored:
                counts = cell['counts']
                assert sum(n for _, _, n in counts) == cell['assignments']
                assert cell_expected == Fraction(sum(a*n for _, a, n in counts), cell['assignments'])
                summed_observed += cell_observed
                summed_expected += cell_expected
    for page, rows in empty.items():
        _, _, loci, _ = page_rows(dict(page=page, slots=[]), rows)
        assert not all_loci.keys() & loci.keys()
        all_loci.update(loci)
    assert len(links) == saved['support']['eligible_links']
    original_switch = saved['effect']['endpoints']['switch']
    assert summed_observed == original_switch['observed']
    assert summed_expected == Fraction(original_switch['expected']['exact'])
    assert summed_observed-summed_expected == Fraction(original_switch['excess']['exact'])
    return links, all_loci, (summed_observed, summed_expected)


def classify(key, other_loci):
    page, group, positions, line_forms, *_ = key
    counterparts = [other_loci.get((page, locus)) for locus, _ in positions]
    if any(value is None for value in counterparts):
        return 'MISSING_ADMITTED_LOCUS'
    if any(value[0] != group or value[1] != layout for value, layout in zip(counterparts, line_forms)):
        return 'DIFFERENT_TAIL_OR_GROUP'
    return 'NO_IDENTICAL_ELIGIBLE_LINK'


def serialize_link(key):
    page, group, positions, line_forms, form, role, following, after = key
    return dict(page=page, group=group, positions=[list(p) for p in positions],
                line_digests=[hashlib.sha256(json.dumps(line).encode()).hexdigest() for line in line_forms],
                form=list(form), role=role, following_y=following, first_previous_y=after)


def account(zl, it, budget):
    z_links, z_loci, (z_obs, z_exp) = zl
    i_links, i_loci, (i_obs, i_exp) = it
    terms = {name: Fraction() for name in TERMS}
    kinds, reasons = Counter(), {'IT': Counter(), 'ZL': Counter()}
    records = []
    for key in sorted(z_links.keys() | i_links.keys(), key=repr):
        budget()
        z = z_links.get(key)
        i = i_links.get(key)
        scored_z, scored_i = bool(z and z[2]), bool(i and i[2])
        if z is not None and i is not None:
            if scored_z and scored_i:
                terms['shared_observed'] += i[0]-z[0]
                terms['shared_reference'] += z[1]-i[1]
                kind = 'SHARED_BOTH_SCORED'
            elif scored_i:
                terms['shared_IT_scored'] += i[0]-i[1]
                kind = 'SHARED_IT_SCORED'
            elif scored_z:
                terms['shared_ZL_scored'] -= z[0]-z[1]
                kind = 'SHARED_ZL_SCORED'
            else:
                kind = 'SHARED_NEITHER_SCORED'
            reason = None
        elif i is not None:
            kind, reason = 'UNMATCHED_IT', classify(key, z_loci)
            reasons['IT'][reason] += 1
            if scored_i:
                terms['unmatched_IT'] += i[0]-i[1]
        else:
            assert z is not None
            kind, reason = 'UNMATCHED_ZL', classify(key, i_loci)
            reasons['ZL'][reason] += 1
            if scored_z:
                terms['unmatched_ZL'] -= z[0]-z[1]
        kinds[kind] += 1
        observed = {view: dict(observed=value[0], expected=str(value[1]), scored=value[2]) if value else None
                    for view, value in (('ZL', z), ('IT', i))}
        records.append(dict(serialize_link(key), kind=kind, reason=reason, **observed))
    delta = (i_obs-i_exp)-(z_obs-z_exp)
    remainder = delta-sum(terms.values())
    assert remainder == 0
    summary = dict(kinds=dict(kinds), unmatched_reasons={k: dict(v) for k, v in reasons.items()},
                   totals={'ZL': dict(observed=z_obs, expected=str(z_exp)), 'IT': dict(observed=i_obs, expected=str(i_exp))},
                   terms={k: margins.rational(v) for k, v in terms.items()},
                   delta=margins.rational(delta), remainder=str(remainder))
    return dict(summary=summary, links=records)


def run(audit, read, budget):
    projected = []
    for view in base.VIEWS:
        old = read('E1248', view)
        new = read('E1252', view)
        projected.append(projection(old, new, audit, budget))
    result = account(*projected, budget)
    if audit:
        for view, (_, _, (observed, expected)) in zip(('ZL', 'IT'), projected, strict=True):
            contributions = [row[view] for row in result['links'] if row[view] and row[view]['scored']]
            assert sum(row['observed'] for row in contributions) == observed
            assert sum(Fraction(row['expected']) for row in contributions) == expected
    return result


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1253_registration.json')
    assert not reg['sources'] and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['archives'][phase]
    original = {}
    for study, status in zip(STUDIES, ('LOCAL_SWITCH_SUPPORTED_AUDIT_PASS', 'UNRESOLVED_AUDIT_PASS'), strict=True):
        closure = base.load(f'data/metadata/{study}_exposure_and_closure.json')
        assert closure['result'] == status and closure['remaining'] == 0
        original.update(closure[phase]['outputs'])
    assert allowed == original
    assert set(allowed) == {f'results/{study}/{phase}/{view}.json.gz' for study in STUDIES for view in base.VIEWS}
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(study, view):
        path = f'results/{study}/{phase}/{view}.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{study}_{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'q witness accounting')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome='EXACT_ACCOUNTING_COMPLETE',
                       summary=result['summary'], outputs=outputs, sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_q_witness_accounting import fixture
    inputs = fixture()
    reader = lambda study, view: inputs[study, view]
    produced = run(False, reader, lambda: None)
    audited = run(True, reader, lambda: None)
    assert json.loads(json.dumps(produced)) == audited
    assert produced['summary']['kinds'] == {'SHARED_BOTH_SCORED': 72}
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)

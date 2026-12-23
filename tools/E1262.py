"""Compare immediate and opening-word information inside fixed-edge words."""

from collections import Counter, defaultdict
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1260 as common
from tools.E1249 import project

ordering, base, opened = common.ordering, common.base, common.opened
OUT = 'results/E1262'
STUDIES = ('E1248', 'E1255')
MODELS = ('near', 'open', 'reset')
CONTRASTS = (('near', 'open'), ('near', 'reset'), ('open', 'reset'))


def identity(row):
    return tuple(row[k] for k in ('source_index', 'position', 'locus', 'group', 'fold'))


def context_index(saved):
    by_page = defaultdict(list)
    for page in saved['pages']:
        assert page['page'] not in by_page
        assert all(r['page'] == page['page'] for r in page['slots'])
        by_page[page['page']].extend(page['slots'])
    for row in saved['empty']:
        assert row['base'] == [] and row['q']
        by_page[row['page']].append(row)
    contexts = {}
    for rows in by_page.values():
        project(rows)
        opening = {r['source_index']: r['previous_y'] for r in rows if r['position'] == 1}
        for row in rows:
            key = identity(row)
            assert key not in contexts
            word = (('q',) if row['q'] else ()) + tuple(row['base'])
            assert word
            contexts[key] = (word, row['previous_y'], opening[row['source_index']], row['terminal'])
    assert len(contexts) == saved['support']['eligible']+saved['support']['empty']
    return contexts


def prepare(contexts, archive, budget):
    index = context_index(contexts)
    words, cases, ledger = [], [], []
    groups, divergent_groups, directional = set(), set(), Counter()
    classes = 0
    for record in archive['classes']:
        budget()
        active_class = False
        bins = defaultdict(list)
        if record['status'] == 'VARIABLE':
            for w in map(tuple, record['variants']):
                assert ordering.exact.signature(w) == (record['first'], record['last'],
                                                        tuple(tuple(t) for t in record['transitions']))
                bins[w[1], w[-2]].append(w)
        for row in record['occurrences']:
            word, near, opening, terminal = index.pop(identity(row))
            assert word == tuple(row['word']) and terminal == row['terminal']
            words.append((row['fold'], word, near, opening))
            if record['status'] != 'VARIABLE':
                continue
            candidates = tuple(bins[word[1], word[-2]])
            assert word in candidates
            live = len(candidates) > 1
            entry = dict(source_index=row['source_index'], position=row['position'], locus=row['locus'],
                         group=row['group'], fold=row['fold'], near_y=near, open_y=opening,
                         near_edge=[word[1], word[-2]], n_candidates=len(candidates),
                         disposition='VARIABLE' if live else 'FIXED_EDGE_SINGLETON')
            ledger.append(entry)
            if live:
                active_class = True
                cases.append((entry, word, candidates))
                groups.add(row['group'])
                if near != opening:
                    directional[near] += 1
                    divergent_groups.add(row['group'])
        classes += active_class
    assert not index
    assert len(words) == archive['support']['eligible'] and len(ledger) == archive['support']['words']
    support = dict(fit_words=len(words), fixed_edge_words=len(cases), classes=classes, groups=len(groups),
                   near_only_y=directional[True], open_only_y=directional[False],
                   discordant_groups=len(divergent_groups), passes=(len(cases) >= 30 and len(groups) >= 8
                   and sum(directional.values()) >= 12 and len(divergent_groups) >= 6
                   and min(directional[True], directional[False]) >= 3))
    return words, cases, dict(support=support, ledger=ledger)


def fit(words, audit):
    reset = ordering.fit([(fold, word) for fold, word, _, _ in words], audit)
    events = []
    for fold, word, near, opening in words:
        triples = list(zip(word, word[1:], word[2:]))[:-2] if audit else [
            (word[i-2], word[i-1], word[i]) for i in range(2, len(word)-2)]
        events.append((fold, [((kind, flag, a, b), c) for a, b, c in triples
                              for kind, flag in (('near', near), ('open', opening))]))
    total = Counter(event for _, rows in events for event in rows) if audit else None
    result = []
    for target_fold in range(5):
        if audit:
            local = total-Counter(event for own, rows in events if own == target_fold for event in rows)
        else:
            local = Counter(event for own, rows in events if own != target_fold for event in rows)
        tables = defaultdict(Counter)
        for (key, glyph), n in local.items():
            tables[key][glyph] = n
        assert sum(n for (key, _), n in local.items() if key[0] == 'near') == sum(
            n for (key, _), n in local.items() if key[0] == 'open')
        result.append((reset[target_fold], dict(tables)))
    return result


def weights(word, model, near, opening, audit):
    reset, tables = model
    masses = []
    for i, target in enumerate(word[1:], 1):
        p = ordering.half_count(reset, ('bigram', word[i-1]), target)
        pair = word[i-2:i]
        if i >= 2:
            p = common.update(reset.get(('context', *pair), {}), target, p, audit)
        if 2 <= i < len(word)-2:
            n = common.update(tables.get(('near', near, *pair), {}), target, p, audit)
            o = common.update(tables.get(('open', opening, *pair), {}), target, p, audit)
        else:
            n = o = p
        masses.append((n, o, p))
    return tuple(prod(values) for values in zip(*masses))


def probabilities(candidates, model, near, opening, audit):
    vectors = []
    for weights_by_form in zip(*(weights(w, model, near, opening, audit) for w in candidates)):
        total = sum(weights_by_form)
        normalized = [p/total for p in weights_by_form]
        assert sum(normalized) == 1 and min(normalized) > 0
        vectors.append(normalized)
    return vectors


def evaluate(words, cases, result, audit, budget, view_index):
    models = fit(words, audit)
    rows, groups, discordant = [], defaultdict(list), defaultdict(list)
    cache = {}
    for entry, word, candidates in cases:
        budget()
        fold, near, opening = entry['fold'], entry['near_y'], entry['open_y']
        key = fold, near, opening, candidates
        if key not in cache:
            cache[key] = probabilities(candidates, models[fold], near, opening, audit)
        i = candidates.index(word)
        values = {name: ps[i] for name, ps in zip(MODELS, cache[key], strict=True)}
        gains = {a+'_'+b: ordering.bits(values[a]/values[b]) for a, b in CONTRASTS}
        groups[entry['group']].append(gains)
        if near != opening:
            discordant[entry['group']].append(gains['near_open'])
        rows.append(dict(entry, candidate=i, probabilities=[list(map(str, ps)) for ps in cache[key]], gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {a+'_'+b: sampler([dict(glyphs=len(rs), gain_bits=fsum(row[a+'_'+b] for row in rs))
                                    for _, rs in sorted(groups.items())], 1262000+view_index) for a, b in CONTRASTS}
    result.update(scored=rows, contrasts=contrasts,
                  discordant_near_open=fsum(fsum(v)/len(v) for v in discordant.values())/len(discordant))
    return {name: result['summary'] for name, result in contrasts.items()}


def decision(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            value = s[a+'_'+b]
            return value['mean'] > .02 and value['low'] > 0
        value = s[b+'_'+a]
        return value['mean'] < -.02 and value['high'] < 0
    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if b != a):
            return a.upper()+'_INTERIOR_ORDERING_GAIN'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {view: prepare(read('E1248', view), read('E1255', view), budget) for view in base.VIEWS}
    results = {view: values[2] for view, values in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, values) in enumerate(prepared.items()):
            summaries[view] = evaluate(*values, audit, budget, i)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_BOUNDARY_CARRY_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                discordant_near_open={v: r.get('discordant_near_open') for v, r in result['results'].items()},
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1262_registration.json')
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
            base.near(result, base.readgz(producer_path), 'fixed-edge boundary carry')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries', 'discordant_near_open')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_interior_boundary_carry import fixture
    inputs = fixture()
    reader = lambda study, view: inputs[study, view]
    produced = run(False, reader, lambda: None)
    audited = run(True, reader, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    p = receipt(produced, False, {'owned-producer': 'digest'}, ['owned'], 0.)
    a = receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
    assert p['status'] == 'COMPLETE' and a['status'] == 'AUDIT_PASS'
    for key in ('outcome', 'support', 'summaries', 'discordant_near_open'):
        base.near(json.loads(json.dumps(p))[key], json.loads(json.dumps(a))[key], 'fixture receipt')
    assert all(r['passes'] for r in p['support'].values()) and p['summaries']
    print('Invented producer, auditor, exact scores and real receipt JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)

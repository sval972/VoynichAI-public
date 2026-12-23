"""Evaluate position-aware prediction on spellings absent from every fit."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as archive, E1200 as laws

OUT = 'results/E1202'
PARTS = ('allowed', 'withheld')
MAPPING = {glyph: i for i, glyph in enumerate(base.UNITS)}
assert len(MAPPING) == laws.SIZE


def spelling(word):
    digest = hashlib.sha256(b'E1202-spelling-v1\0' + word.encode('ascii')).digest()
    return digest.hex(), 'withheld' if digest[0] < 64 else 'allowed'


def project(frame, audit):
    groups, lines, excluded = {}, [], []
    identities = {part: set() for part in PARTS}
    for row in frame:
        identity = {k: row[k] for k in ('source_index', 'locus', 'page', 'group', 'fold')}
        group = row['group']
        if group in base.EXCLUDED_GROUPS:
            excluded.append(dict(identity, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        raw_words = row['line'].split(' ')
        words = [base.segment(word, audit) for word in raw_words]
        if any(word is None for word in words):
            excluded.append(dict(identity, reason='UNSUPPORTED_UNIT_IN_LINE'))
            continue
        page = groups.setdefault(group, dict(fold=row['fold'], events={p: Counter() for p in PARTS},
                                              chars={p: Counter() for p in PARTS}, words=Counter()))
        assert page['fold'] == row['fold']
        entries = []
        for word, units in zip(raw_words[1:], words[1:]):
            digest, part = spelling(word)
            identities[part].add(digest)
            page['words'][part] += 1
            page['chars'][part].update(units)
            events = laws.triplets(units, audit)
            page['events'][part].update(events)
            entries.append(dict(type_sha256=digest, part=part, glyphs=len(units), targets=sum(age in laws.AGES for age, _ in events)))
        lines.append(dict(identity, words=entries))
    assert not identities['allowed'] & identities['withheld']
    return groups, lines, excluded, {part: len(ids) for part, ids in identities.items()}


def support(groups):
    targets = {g: sum(n for (age, _), n in record['events']['withheld'].items() if age in laws.AGES)
               for g, record in groups.items()}
    train = [sum(r['fold'] != i and r['words']['allowed'] > 0 for r in groups.values()) for i in range(5)]
    total = sum(targets.values())
    enough = sum(n >= 10 for n in targets.values())
    return dict(targets=total, groups_with_ten=enough, fitting_groups=train, by_group=targets,
                ready=total >= 600 and enough >= 20 and min(train) >= 10)


def evaluate(groups, view_index, audit, budget):
    scored, fits = [], {}
    for fold in range(5):
        fitting = [r for r in groups.values() if r['fold'] != fold]
        counts = laws.cube(fitting, 'allowed', MAPPING)
        fits[str(fold)] = dict(groups=sorted(g for g, r in groups.items() if r['fold'] != fold), counts=counts.tolist())
        model = laws.fit(counts, audit)
        for group, record in groups.items():
            if record['fold'] == fold:
                parts = {part: dict(laws.page_score(record, part, MAPPING, model, audit), words=record['words'][part])
                         for part in PARTS}
                assert all(r['other'] == 0 for r in parts.values())
                scored.append(dict(group=group, fold=fold, parts=parts))
        budget()
    scored.sort(key=lambda r: r['group'])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    effects = {}
    for part in PARTS:
        effects[part] = {}
        for contrast in laws.CONTRASTS:
            entries = [dict(group=row['group'], glyphs=row['parts'][part]['glyphs'], gain_bits=row['parts'][part]['bits'][contrast])
                       for row in scored if row['parts'][part]['glyphs']]
            effects[part][contrast] = sampler(entries, 1202000 + view_index)
    return dict(scored=scored, fits=fits, effects=effects)


def compare(current, old):
    assert current['fits'] == old['fits']
    base.near(current['effects'], old['effects'], 'bootstrap')
    for a, b in zip(current['scored'], old['scored'], strict=True):
        assert all(a[k] == b[k] for k in ('group', 'fold'))
        for part in PARTS:
            c, d = a['parts'][part], b['parts'][part]
            assert all(c[k] == d[k] for k in ('glyphs', 'targets', 'other', 'words'))
            assert all(abs(value - d['bits'][key]) < 2e-8 for key, value in c['bits'].items())


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1202_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        for path, digest in old['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, gates, summaries = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            prior = base.readgz(f'{OUT}/producer/{name}.json.gz')
            if 'fits' in result:
                compare(result, prior)
            else:
                assert result == prior
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}
        for view in base.VIEWS:
            source = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(source)
            frame = json.loads(archive.read_once(source, base.SOURCES[source]))
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            groups, lines, excluded, types = project(frame, audit)
            assert (len(lines), len(groups), sum(word['glyphs'] for line in lines for word in line['words'])) == expected[view]
            prepared[view], gates[view] = groups, support(groups)
            output(f'{view}_readiness', dict(original=original, excluded=excluded, lines=lines, types=types, support=gates[view]))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for i, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view], i, audit, budget)
                output(view, result)
                summaries[view] = {part: {k: r['summary'] for k, r in values.items()}
                                   for part, values in result['effects'].items()}
            primary = [view['withheld']['position_advantage'] for view in summaries.values()]
            outcome = 'POSITION_TRANSFERS_TO_WITHHELD_TYPES' if all(v['mean'] > .005 and v['low'] > 0 for v in primary) else 'MISSED'
        if audit:
            base.near(summaries, old['summaries'], 'summaries')
            assert outcome == old['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       gates=gates, seconds=time.monotonic() - start, sources_consumed=consumed,
                       output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'gates')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)

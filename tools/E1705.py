"""Calibrate exact within-page run alternatives on a paired historical edition."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1629 as historical, E1700 as lifecycle

base, page, encode = lifecycle.base, lifecycle.page, historical.encode
SOURCE = historical.SOURCE
FORMS = historical.FORMS
OUT = 'results/E1705'
REG = 'data/metadata/E1705_registration.json'
PROTOCOL = 'experiments/E1705_HISTORICAL_SCAFFOLD_CONFLICT_PROTOCOL.md'
CODE = 'tools/E1705.py'


def n_scaffolds(word, last, audit):
    runs = {}
    for c, a, b in historical.groups_of(word, audit):
        if c == 'n' and a > 0 and b < len(word):
            key = sha256(encode([word[:a], word[b:], last])).hexdigest()
            assert key not in runs
            runs[key] = (a, b)
    return runs


def project(raw, audit, budget):
    statuses, dispositions = Counter(), Counter()
    panels = {p: {v: defaultdict(Counter) for v in FORMS} for p in ('FULL', 'STABLE')}
    exclusions, pages, stable_changes = [], set(), []
    source_lineage = sha256()
    seen_ids, seen_lines = set(), set()
    previous, line_key, line = -1, None, []

    def process_line(key, rows):
        p, l = key
        for index, (rid, kind, texts, marks) in enumerate(rows):
            if texts is None:
                continue
            if index == 0:
                dispositions['FIRST_WORD_OMITTED'] += 1
                continue
            runs = {v: n_scaffolds(texts[v], index == len(rows) - 1, audit) for v in FORMS}
            shared = runs[FORMS[0]].keys() & runs[FORMS[1]].keys()
            for v in FORMS:
                for scaffold, (a, b) in runs[v].items():
                    panels['FULL'][v][p, scaffold][b-a] += 1
                    if scaffold in shared:
                        panels['STABLE'][v][p, scaffold][b-a] += 1
                    else:
                        dispositions['NONSTABLE_' + v] += 1
            for scaffold in sorted(shared):
                old, new = (runs[v][scaffold] for v in FORMS)
                assert old[0] == new[0]
                sizes = [b-a for a, b in (old, new)]
                if sizes[0] != sizes[1]:
                    assert kind == 'marked_changed'
                    assert any(a < y and x < b for v in FORMS for a, b in [runs[v][scaffold]]
                               for x, y in marks[v])
                    stable_changes.append([rid, p, l, scaffold, *sizes])

    for j, item in enumerate(raw.splitlines()):
        if j % 500 == 0:
            budget()
        r = json.loads(item)
        rid, start = r['record_id'], r['byte_start']
        assert rid not in seen_ids and start > previous
        seen_ids.add(rid)
        previous = start
        p, l = r['page_event_path'], r['line_event_path']
        statuses[r['status']] += 1
        if r['status'] == 'excluded':
            assert r['reason']
            exclusions.append([rid, start, p, l, r['reason']])
            entry = (rid, 'excluded', None, None)
        else:
            assert r['status'] == 'accepted' and p and l
            pages.add(p)
            kind, spans, chunks = r['class'], r['spans'], r['outside_chunks']
            statuses[kind] += 1
            assert len(chunks) == len(spans) + 1
            assert kind in ('unchanged', 'marked_changed') and (kind == 'marked_changed') == bool(spans)
            assert bool(spans) == (r['facs'] != r['dipl'])
            texts, marks = {}, {}
            for v in FORMS:
                changes = [m[v]['text'] for m in spans]
                assert all(changes)
                texts[v], marks[v] = historical.spans(chunks, changes, audit)
                assert texts[v] == r[v] and texts[v]
            source_lineage.update(encode([rid, start, p, l, kind, texts, marks]))
            entry = (rid, kind, texts, marks)
        if p and l:
            key = (p, l)
            if key != line_key:
                if line:
                    process_line(line_key, line)
                assert key not in seen_lines
                seen_lines.add(key)
                line_key, line = key, []
            line.append(entry)
        else:
            dispositions['NO_IDENTIFIED_LINE_EXCLUSION'] += 1
    if line:
        process_line(line_key, line)
    lineage = dict(statuses=dict(statuses), dispositions=dict(dispositions), accepted_digest=source_lineage.hexdigest(),
                   exclusions=exclusions, pages=sorted(pages), identified_line_events=len(seen_lines),
                   stable_length_changes=stable_changes)
    return panels, lineage


def oracle(counts, audit):
    pages, ledger = defaultdict(lambda: [0, 0, 0]), []
    for (p, key), histogram in sorted(counts.items()):
        n = histogram.total()
        missed = min(n - histogram[x] for x in histogram) if audit else n - max(histogram.values())
        pages[p][0] += n
        pages[p][1] += n if n > 1 else 0
        pages[p][2] += missed
        if n > 1:
            ledger.append([p, key, sorted(histogram.items()), missed])
    n, opportunities, paid = [sum(vals[i] for vals in pages.values()) for i in range(3)]
    repeated_pages = sum(bool(v[1]) for v in pages.values())
    conflicting_pages = sum(bool(v[2]) for v in pages.values())
    passes = (opportunities >= 200 and repeated_pages >= 20 and paid >= 20 and
              conflicting_pages >= 10 and 50*paid >= opportunities)
    return dict(runs=n, repeat_cell_events=opportunities, paid=paid, pages_with_repeated_cells=repeated_pages,
                conflicting_pages=conflicting_pages, passes=passes, per_page=dict(pages), repeat_cells=ledger,
                pooled_rate=str(Fraction(paid, opportunities)) if opportunities else None)


def compare(views, seed, audit):
    a, b = [views[v]['per_page'] for v in FORMS]
    pages = [p for p in sorted(a.keys() & b.keys()) if a[p][1] and b[p][1]]
    n, m = (sum(d[p][1] for p in pages) for d in (a, b))
    passes = min(n, m) >= 100 and len(pages) >= 20
    row = dict(pages=pages, repeated_events=dict(zip(FORMS, (n, m), strict=True)), passes=passes)
    if not passes:
        return row
    gains, exact = [], []
    for p in pages:
        x, y = (Fraction(d[p][2], d[p][1]) for d in (a, b))
        exact.append(y-x)
        gains.append(dict(group=p, glyphs=1, gain_bits=float(y-x)))
    delta = sum(exact)/len(exact)
    boot = base.reference_bootstrap if audit else base.bootstrap
    uncertainty = boot(gains, seed)
    stats = uncertainty['summary']
    stats['negative_groups'] = sum(d < 0 for d in exact)
    shifted = abs(delta) >= Fraction(1, 20) and (stats['low'] > 1e-10 or stats['high'] < -1e-10)
    return row | dict(delta=str(delta), uncertainty=uncertainty, shifted=shifted)


def evaluate(raw, audit, budget, checkpoint, owned):
    panels, lineage = project(raw, audit, budget)
    assert owned or (lineage['statuses'] == historical.historical.historical.historical.EXPECTED
                     and len(lineage['pages']) == 123)
    out = {}
    for i, (name, panel) in enumerate(panels.items()):
        budget()
        views = {v: oracle(rows, audit) for v, rows in panel.items()}
        comparison = compare(views, 1705000+i, audit)
        out[name] = dict(views=views, comparison=comparison)
        checkpoint(dict(panel=name, support={v: z['repeat_cell_events'] for v, z in views.items()},
                        comparison_supported=comparison['passes']))
    outcome = 'HISTORICAL_SCAFFOLD_COUNTEREXAMPLE' if any(x['passes'] for x in out['FULL']['views'].values()) else (
        'NO_HISTORICAL_SCAFFOLD_COUNTEREXAMPLE' if out['FULL']['comparison']['passes'] else
        'UNASSESSABLE_HISTORICAL_SCAFFOLD_SUPPORT')
    return dict(outcome=outcome, panels=out, lineage=lineage)


def fixture():
    for p in range(123):
        for j in range(512):
            index = 512*p + j
            first = j % 16 == 0
            n = 'nn' if j % 3 and not first else 'n'
            changed = n != 'n'
            common = dict(record_id=f'owned{index}', byte_start=index*3,
                          page_event_path=f'p{p}', line_event_path=f'l{p}-{j//16}')
            if j % 47 == 0:
                yield common | dict(status='excluded', reason='invented')
            else:
                yield common | dict(status='accepted', **{'class':'marked_changed' if changed else 'unchanged'},
                    facs='ana', dipl='a'+n+'a', outside_chunks=['a','a'] if changed else ['ana'],
                    spans=[dict(facs=dict(text='n'), dipl=dict(text=n))] if changed else [])


def qualify():
    assert historical.FORMS == ('facs', 'dipl')
    w = 'ännána'
    assert n_scaffolds(w, False, False) == n_scaffolds(w, False, True)
    assert sorted(n_scaffolds(w, True, True).values()) == [(1,3), (4,5)]
    assert n_scaffolds('nnan', False, True) == {}
    short = b''.join(map(encode, list(fixture())[:32]))
    panels, lineage = project(short, True, lambda: None)
    assert lineage['statuses']['excluded'] == 1 and lineage['dispositions']['FIRST_WORD_OMITTED'] == 1
    assert len(lineage['stable_length_changes']) > 0
    assert sum(oracle(panels['FULL']['facs'], False)['per_page']['p0']) > 0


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
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            result = evaluate(historical.historical.read(path, digest), audit, budget, checkpoint, owned)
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
    path = out + '/invented.jsonl.gz'
    with gzip.open(ROOT / path, 'xb') as f:
        for r in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, out, audit, '0' * 40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out + '/producer.json.gz')
    assert r['outcome'] == 'HISTORICAL_SCAFFOLD_COUNTEREXAMPLE'
    assert all(z['comparison']['shifted'] for z in r['panels'].values())
    assert not r['panels']['FULL']['views']['facs']['paid']
    base.write(out + '/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['literal Unicode boundaries and excluded endpoints', '62976 invented word events',
                'known answer inside stable scaffolds and independent complete audit']))
    print(out + '/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(*next(iter(SOURCE.items())), OUT, audit, freeze)))


if __name__=='__main__':
    main()

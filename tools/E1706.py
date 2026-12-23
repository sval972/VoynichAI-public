"""Check two Voynich-motivated run constraints jointly in known writing."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import islice
from pathlib import Path
import gzip
from io import BytesIO
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.corpus.control_views import VIEWS
from tools import E1705 as historical

base, page, encode = historical.base, historical.page, historical.encode
OUT = 'results/E1706'
REG = 'data/metadata/E1706_registration.json'
PROTOCOL = 'experiments/E1706_JOINT_RUN_SIGNATURE_CONTROLS_PROTOCOL.md'
CODE = 'tools/E1706.py'
CONTROL_MANIFEST = 'results/E055/report_artifact_manifest.json'
BOOKS = ('GEN', 'EXO')
SCALES = (125, 250)
HISTORICAL = next(iter(historical.SOURCE))


def inputs():
    doc = base.load(CONTROL_MANIFEST)
    table, = [d for d in doc.values() if isinstance(d, dict)
              and 'results/E055/v1/Hebrew_GEN_tokens.jsonl.gz' in d]
    paths = [f'results/E055/v1/{language}_{book}_tokens.jsonl.gz' for language in VIEWS for book in BOOKS]
    return historical.SOURCE | {path: table[path] for path in paths}


def project_word(out, word, group, last, audit):
    for c, a, b in historical.historical.groups_of(word, audit):
        if c.isalpha() and a > 0 and b < len(word):
            key = sha256(encode([word[:a], word[b:], last])).hexdigest()
            out[c][group, key][b-a] += 1


def empty_projection():
    return defaultdict(lambda: defaultdict(Counter))


def historical_words(raw, audit, budget, owned):
    values = {v: empty_projection() for v in historical.FORMS}
    lineage = sha256()
    statuses, excluded, pages, lines, ids = Counter(), [], set(), set(), set()
    current, previous, pending = None, -1, []

    def flush():
        for index, texts in enumerate(pending):
            if index and texts is not None:
                for v, word in texts.items():
                    project_word(values[v], word, current[0], index == len(pending)-1, audit)

    for i, line in enumerate(raw.splitlines()):
        if i % 500 == 0:
            budget()
        r = json.loads(line)
        rid, start = r['record_id'], r['byte_start']
        p, l = r['page_event_path'], r['line_event_path']
        assert rid not in ids and start > previous
        ids.add(rid)
        previous = start
        statuses[r['status']] += 1
        texts = None
        if r['status'] == 'accepted':
            assert p and l
            pages.add(p)
            cls, marks, chunks = r['class'], r['spans'], r['outside_chunks']
            assert cls in ('unchanged', 'marked_changed') and (cls == 'marked_changed') == bool(marks)
            assert len(chunks) == len(marks)+1 and bool(marks) == (r['facs'] != r['dipl'])
            statuses[cls] += 1
            texts = {}
            for v in historical.FORMS:
                changes = [s[v]['text'] for s in marks]
                assert all(changes)
                word, _ = historical.historical.spans(chunks, changes, audit)
                assert word == r[v] and word
                texts[v] = word
            lineage.update(encode([rid, start, p, l, cls, texts]))
        else:
            assert r['status'] == 'excluded' and r['reason']
            excluded.append([rid, start, p, l, r['reason']])
        if p and l:
            key = (p, l)
            if key != current:
                flush()
                assert key not in lines
                lines.add(key)
                current, pending = key, []
            pending.append(texts)
    flush()
    assert owned or (dict(statuses) == {'accepted':59158, 'excluded':4068, 'unchanged':37883,
                                        'marked_changed':21275} and len(pages) == 123)
    return values, dict(statuses=dict(statuses), exclusions=excluded, pages=len(pages), lineage=lineage.hexdigest())


def fitting_words(path, digest, language, book, budget):
    raw = (ROOT / path).read_bytes()
    assert sha256(raw).hexdigest() == digest
    out = {view: [] for view in VIEWS[language]}
    with gzip.GzipFile(fileobj=BytesIO(raw)) as stream:
        for j, line in enumerate(stream):
            if j % 50 == 0:
                budget()
            r = json.loads(line)
            assert (r['candidate'], r['book'], r['role']) == (language, book, 'fit')
            for i, token in enumerate(r['tokens']):
                if token['eligible']:
                    for view, data in out.items():
                        w = token['outputs'][view]
                        if w and len(data) < 5000:
                            data.append((token['token_id'], w, i == 0, i == len(r['tokens'])-1))
                if all(len(data) == 5000 for data in out.values()):
                    return out
    raise ValueError('fitting book lacks 5000 selected words per original view')


def signature(rows, audit):
    groups, repeated = defaultdict(Counter), defaultdict(lambda:[0, 0])
    for (g, key), c in rows.items():
        groups[g].update(c)
        n = c.total()
        if n > 1:
            repeated[g][0] += n
            repeated[g][1] += min(n - c[k] for k in c) if audit else n - max(c.values())
    counts = {g: [c.total(), sum(n for k,n in c.items() if k >= 2), sum(n for k,n in c.items() if k >= 3)]
              for g,c in sorted(groups.items())}
    n = sum(z[0] for z in counts.values())
    m, paid = (sum(z[i] for z in repeated.values()) for i in range(2))
    x, y = (sum(Fraction(z[i],z[0]) for z in counts.values())/len(counts) for i in (1,2))
    d = x*x-y
    f = Fraction(paid,m) if m else None
    supported = n >= 200 and len(counts) >= 20 and m >= 100 and len(repeated) >= 10
    return dict(runs=n, groups=len(counts), repeated=m, repeat_groups=len(repeated), paid=paid,
                supported=supported, D=str(d), floor=None if f is None else str(f),
                joint=bool(supported and d >= Fraction(2,5) and f >= Fraction(3,20)),
                group_counts=counts, repeat_counts=dict(sorted(repeated.items())))


def describe(values, audit):
    rows = {f'U+{ord(c):04X}': signature(z, audit) for c,z in sorted(values.items())}
    return dict(symbols=rows, supported=sum(z['supported'] for z in rows.values()),
                joint=[c for c,z in rows.items() if z['joint']])


def evaluate(source, out, phase, audit, budget, checkpoint, owned, consumed):
    def mark(path):
        base.write(f'{out}/{phase}_source_{len(consumed)}.json', dict(path=path, sha256=source[path]))
        consumed.append(path)
        return source[path]

    hpath = next(iter(source))
    values, lineage = historical_words(historical.historical.historical.read(hpath, mark(hpath)), audit, budget, owned)
    result = {'HISTORICAL': {v: describe(data,audit) for v,data in values.items()}, 'FITTING': {}}
    checkpoint(dict(stage='HISTORICAL', supported={v:r['supported'] for v,r in result['HISTORICAL'].items()}))
    receipts = {}
    for language in VIEWS:
        by_book = {}
        for book in BOOKS:
            path = next(p for p in source if p.endswith(f'{language}_{book}_tokens.jsonl.gz'))
            data = fitting_words(path, mark(path), language, book, budget)
            by_book[book] = data
            receipts[language,book] = {v: sha256(encode([row[0] for row in words])).hexdigest()
                                       for v,words in data.items()}
        for view in VIEWS[language]:
            scales = {}
            for width in SCALES:
                table = empty_projection()
                for book in BOOKS:
                    for i, (_, word, first, last) in enumerate(by_book[book][view]):
                        if not first:
                            project_word(table, word, f'{book}|{i//width}', last, audit)
                scales[str(width)] = describe(table, audit)
                budget()
            result['FITTING'][view] = scales
        checkpoint(dict(stage=language, views=list(VIEWS[language])))
    assert list(consumed) == list(source)
    historical_hits = {v:r['joint'] for v,r in result['HISTORICAL'].items() if r['joint']}
    modern_hits = {v: sorted(set(d['125']['joint']) & set(d['250']['joint']))
                   for v,d in result['FITTING'].items()}
    modern_hits = {v:x for v,x in modern_hits.items() if x}
    any_supported = any(z['supported'] for z in result['HISTORICAL'].values()) or any(
        z['supported'] for d in result['FITTING'].values() for z in d.values())
    outcome = ('JOINT_SIGNATURE_IN_KNOWN_WRITING' if historical_hits or modern_hits else
               'NO_CONTROL_JOINT_SIGNATURE' if any_supported else 'UNASSESSABLE_CONTROL_SUPPORT')
    return dict(outcome=outcome, historical_hits=historical_hits, modern_hits=modern_hits,
                panels=result, historical_lineage=lineage,
                fitting_selection_digests={'|'.join(k):v for k,v in receipts.items()})


def qualify():
    cases = (
        (['anna']*12, False),
        (['anna']*9 + ['ana']*3, True),
        (['anna']*6 + ['ana']*6, False),
    )
    for words, wanted in cases:
        a, b = empty_projection(), empty_projection()
        mapping = str.maketrans({'a':'þ','n':'ß'})
        for g in range(23):
            for w in words:
                project_word(a, w, str(g), False, False)
                project_word(b, w.translate(mapping), str(g), False, True)
        assert signature(a['n'], False) == signature(b['ß'], True)
        assert signature(a['n'], False)['joint'] == wanted


def run_once(source, out, audit, freeze, owned=False):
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
            result = evaluate(source, out, phase, audit, budget, checkpoint, owned, consumed)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(freeze=freeze,
                   error_type=type(error).__name__, error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT + '/owned/' + str(time.time_ns())
    base.write(out + '/started.json', dict(native_payload_reads=0))
    qualify()
    source = {}
    path = out + '/invented_historical.jsonl.gz'
    with gzip.open(ROOT / path, 'xb') as f:
        for row in historical.fixture():
            f.write(encode(row))
    source[path] = base.sha(path)
    for lang in VIEWS:
        for book in BOOKS:
            path = f'{out}/{lang}_{book}_tokens.jsonl.gz'
            with gzip.open(ROOT / path, 'xb') as f:
                for j in range(250):
                    tokens = [dict(eligible=True, token_id=f'{lang}:{book}:{j}:{i}',
                                   outputs={v:'ana' if i%4==0 else 'anna' for v in VIEWS[lang]}) for i in range(20)]
                    f.write(encode(dict(candidate=lang, book=book, role='fit', tokens=tokens)))
            source[path] = base.sha(path)
    for audit in (False, True):
        receipt = run_once(source, out, audit, '0' * 40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out + '/producer.json.gz')
    assert 'dipl' in r['historical_hits'] and len(r['modern_hits']) == 8
    base.write(out + '/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['bijective renaming, both decoys and conjunctive positive', '62976 historical and 80000 view tokens',
                'all 18 passes across nine invented artifacts', 'exact full-output audit']))
    print(out + '/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == inputs() and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(inputs(), OUT, audit, freeze)))


if __name__=='__main__':
    main()

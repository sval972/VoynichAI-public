"""Test a marked paired historical intervention on the conditional stretch score."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1629 as historical, E1653 as stretch

base, encode = stretch.base, stretch.encode
SOURCE = historical.SOURCE
FORMS = historical.FORMS
OUT = 'results/E1658'
REG = 'data/metadata/E1658_registration.json'
PROTOCOL = 'experiments/E1658_HISTORICAL_STRETCH_PROTOCOL.md'
CODE = 'tools/E1658.py'


def eligible(shape):
    length, count, runs = shape
    return runs >= 2 and min(count, length - count + 1) >= 3


def project(raw, audit, budget, owned):
    statuses, seen, digests = Counter(), set(), defaultdict(sha256)
    totals = defaultdict(Counter)
    tables = defaultdict(Counter)
    selected = defaultdict(list)
    pages = set()
    previous = -1
    for i, line in enumerate(raw.splitlines()):
        if i % 1000 == 0:
            budget()
        row = json.loads(line)
        rid, start = row['record_id'], row['byte_start']
        page = row['page_event_path']
        assert rid not in seen and start > previous
        seen.add(rid)
        previous = start
        digests[page].update(line + b'\n')
        status = row['status']
        statuses[status] += 1
        if status == 'excluded':
            assert row['reason']
            totals[page]['excluded'] += 1
            continue
        assert status == 'accepted' and page and row['line_event_path']
        pages.add(page)
        kind = row['class']
        chunks, changes = row['outside_chunks'], row['spans']
        assert len(chunks) == len(changes) + 1
        assert kind in ('unchanged', 'marked_changed')
        assert (kind == 'marked_changed') == bool(changes) == (row['facs'] != row['dipl'])
        statuses[kind] += 1
        shapes = []
        for form in FORMS:
            marks = [span[form]['text'] for span in changes]
            assert all(marks)
            word, _ = historical.spans(chunks, marks, audit)
            assert word and word == row[form]
            _, k, r = stretch.observed(word, audit)
            shape = len(word), k, r
            shapes.append(shape)
            tables[form, *shape[:2]][page, r] += 1
        flags = [eligible(shape) for shape in shapes]
        totals[page][kind + ':' + ''.join(str(int(flag)) for flag in flags)] += 1
        if kind == 'marked_changed' and all(flags):
            selected[page].append([rid, shapes])
    assert owned or (dict(statuses) == historical.historical.historical.historical.EXPECTED and len(pages) == 123)
    lineage = {p: dict(sha256=d.hexdigest(), transitions=dict(totals[p]))
               for p, d in sorted(digests.items(), key=lambda item: str(item[0]))}
    # An excluded record can have no page. Encode it separately from literal page paths.
    return dict(statuses), [[p, d] for p, d in lineage.items()], tables, selected


def off_page(cells, page, audit):
    if audit:
        result = Counter()
        for (p, r), count in cells.items():
            if p != page:
                result[r] += count
        return result
    whole = Counter()
    held = Counter()
    for (p, r), count in cells.items():
        whole[r] += count
        if p == page:
            held[r] += count
    return whole - held


def classify(mean, low, high):
    if mean > .05 and low > 1e-10:
        return 'INCREASE'
    if mean < -.05 and high < -1e-10:
        return 'DECREASE'
    if -.05 < low <= high < .05:
        return 'SMALL'
    return 'UNRESOLVED'


def evaluate(raw, audit, budget, checkpoint, owned=False, limits=(30, 10)):
    statuses, lineage, tables, selected = project(raw, audit, budget, owned)
    support = dict(pairs=sum(map(len, selected.values())), pages=len(selected))
    checkpoint(dict(stage='SUPPORT', **support, statuses=statuses))
    result = dict(statuses=statuses, lineage=lineage, support=support)
    if support['pairs'] < limits[0] or support['pages'] < limits[1]:
        return result | dict(outcome='UNASSESSABLE_HISTORICAL_STRETCH_SUPPORT')
    fits, ledger, means = {}, [], []
    for page, occurrences in sorted(selected.items()):
        budget()
        rows = []
        for rid, shapes in occurrences:
            scores = []
            for form, (length, count, runs) in zip(FORMS, shapes, strict=True):
                key = page, form, length, count
                if key not in fits:
                    hist = off_page(tables[form, length, count], page, audit)
                    _, laws, p1, coefficient = stretch.fit_cell(length, count, hist, audit)
                    fits[key] = dict(hist=dict(sorted(hist.items())), laws=laws,
                                     p1=p1, coefficient=coefficient)
                laws = fits[key]['laws']
                scores.append((laws['CHAIN'][runs] - laws['ONE'][runs]) / stretch.LN2)
            rows.append([rid, shapes, scores])
        short, long = [fsum(row[2][j] for row in rows) / len(rows) for j in range(2)]
        means.append([short, long, fsum(row[2][0] - row[2][1] for row in rows) / len(rows)])
        ledger.append([page, rows])
    short, long, mean = [fsum(row[j] for row in means) / len(means) for j in range(3)]
    rng = Random(1658100)
    n = len(means)
    draws = [fsum(means[rng.randrange(n)][2] for _ in range(n)) / n for _ in range(2000)]
    ordered = sorted(draws)
    low, high = ordered[49], ordered[1949]
    return result | dict(outcome=classify(mean, low, high), gains=[short, long], mean=mean,
                         interval=[low, high], draws=draws, ledger=ledger,
                         fits=[[list(k), v] for k, v in sorted(fits.items())])


def run_once(path, digest, out, audit, freeze, owned=False, limits=(30, 10)):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, stretch.working_set())
        assert peak < 512*1024**2 and time.monotonic() - start < 180

    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() <= 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            output = evaluate(historical.historical.read(path,digest), audit, budget, checkpoint, owned, limits)
        budget()
        return stretch.finalize(output, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
                   consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    folder = OUT + '/owned/' + str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    sample = folder+'/invented.jsonl.gz'
    header = lambda i: dict(record_id='owned-'+str(i), byte_start=i, page_event_path='p'+str(i%123), line_event_path='l')
    with gzip.open(ROOT/sample, 'xb') as handle:
        for i in range(63226):
            row = header(i)
            if i >= 59158:
                row |= dict(status='excluded', reason='owned')
            else:
                a, b = ('iaiea','iaiai') if i < 21275 else ('iaiea','iaiea')
                changes = [dict(facs=dict(text=a),dipl=dict(text=b))] if a!=b else []
                row |= dict(status='accepted', **{'class':'marked_changed' if changes else 'unchanged'},
                            facs=a,dipl=b,spans=changes,outside_chunks=['',''] if changes else [a])
            handle.write(encode(row))
    assert eligible((5,3,2)) and not eligible((4,3,2))
    assert [classify(*args) for args in ((.1,.02,.2),(-.1,-.2,-.02),(0,-.04,.04),(.02,-.03,.09))] == [
        'INCREASE','DECREASE','SMALL','UNRESOLVED']
    digest = base.sha(sample)
    for audit in (False,True):
        refused = evaluate(encode(dict(header(1),status='excluded',reason='owned')), audit, lambda:None,
                           lambda _:None, True)
        assert refused['outcome']=='UNASSESSABLE_HISTORICAL_STRETCH_SUPPORT'
        receipt = run_once(sample,digest,folder,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    result = base.readgz(folder+'/producer.json.gz')
    assert result['support']==dict(pairs=21275,pages=123)
    assert result['statuses']==dict(accepted=59158,excluded=4068,marked_changed=21275,unchanged=37883)
    base.write(folder+'/qualification.json',dict(status='PASS',owned_source_sha256=digest,
        source_payload_reads=0,checks=['full size intake and finalization','paired transitions','off-page two ways',
        'independent stretch counts','refusal','increase decrease small unresolved','complete audited candidate'],
        complete=receipt))
    print(folder+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(*next(iter(SOURCE.items())), OUT, audit, freeze)))


if __name__ == '__main__':
    main()

"""Calibrate which one-edit relationships explicit historical abbreviation creates."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import abbreviation_near_pairs as model
from tools import E1265 as historical, E1597 as current
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base, encode = current.base, current.prior.encode
OUT = 'results/E1602'
REG = 'data/metadata/E1602_registration.json'
PROTOCOL = 'experiments/E1602_HISTORICAL_NEAR_PROTOCOL.md'
SOURCES = historical.SOURCES
ALIGNED, RUNS = historical.historical.SOURCE, historical.RUNS
CHANNELS = ('ALL','ADJACENT','SEPARATED')


def read(path,digest):
    return current.prior.archive.read_once(path,digest,cap=192*1024**2)


def evaluate(aligned, runs, audit, budget, checkpoint, owned=False, minimum=(100,15)):
    rows, lineage = historical.paired_runs(BytesIO(aligned),BytesIO(runs),audit,budget,not owned)
    checkpoint(dict(stage='HISTORICAL_PAIRED_INPUT',runs=len(rows),statuses=lineage['statuses']))
    pages = defaultdict(lambda:{c:Counter() for c in CHANNELS})
    ledger = []
    for row in rows:
        budget()
        fac,dipl = (row['forms'][form] for form in historical.FORMS)
        matrices = model.classify(fac,dipl,audit)
        assert sum(sum(v.values()) for v in matrices.values())==comb(len(fac),2)
        assert sum(matrices['ADJACENT'].values())==len(fac)-1
        matrices['ALL'] = matrices['ADJACENT'] + matrices['SEPARATED']
        for channel in CHANNELS:
            pages[row['page']][channel].update(matrices[channel])
        ledger.append({k:row[k] for k in ('run','page','line','fold')} | dict(n=len(row['ids']),
            occurrence_ids_sha256=sha256(encode(row['ids'])).hexdigest(),
            readings_sha256={form:sha256(encode(row['forms'][form])).hexdigest() for form in historical.FORMS},
            transitions=matrices))
    overall = {c:sum((p[c] for p in pages.values()),Counter()) for c in CHANNELS}
    totals = dict(words=sum(r['n'] for r in ledger),runs=len(ledger),pages=len(pages),
                  pairs=sum(overall['ALL'].values()),adjacent=sum(overall['ADJACENT'].values()))
    if not owned:
        assert totals['adjacent']==47811 and totals['words']==59158
    support = {c:dict(new_pairs=sum(model.introduced(overall[c])),
                      pages=sum(any(model.introduced(p[c])) for p in pages.values())) for c in CHANNELS}
    checkpoint(dict(stage='HISTORICAL_NEAR_SUPPORT',support=support,totals=totals))
    output = dict(totals=totals,support=support,transitions=overall,pages=dict(pages),
                  run_ledger=ledger,source_lineage=lineage)
    if support['ALL']['new_pairs']<minimum[0] or support['ALL']['pages']<minimum[1]:
        return output | dict(outcome='UNASSESSABLE_HISTORICAL_NEAR_SUPPORT')
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,channel in enumerate(CHANNELS):
        groups = []
        for page,matrices in sorted(pages.items()):
            same,distinct = model.introduced(matrices[channel])
            if same+distinct:
                groups.append(dict(group=page,glyphs=same+distinct,gain_bits=same,
                                   same_expanded=same,distinct_expanded=distinct))
        if not groups:
            summaries[channel] = dict(status='NO_NEW_PAIRS')
            continue
        exact = sum(Fraction(g['same_expanded'],g['glyphs']) for g in groups)/len(groups)
        r = bootstrap(groups,1602000+i)
        summaries[channel] = r | dict(groups=groups,exact_page_mean=str(exact))
    main = summaries['ALL']['summary']
    if main['low']>.5:
        outcome = 'NEW_NEAR_PAIRS_MAINLY_SAME_EXPANSION'
    elif main['high']<.5:
        outcome = 'NEW_NEAR_PAIRS_MAINLY_DISTINCT_EXPANSIONS'
    else:
        outcome = 'UNRESOLVED_HISTORICAL_NEAR_COMPOSITION'
    return output | dict(outcome=outcome,summaries=summaries)


def fixture():
    alignment, runs = [], []
    cases = (
        (('qz','qza','ax','bt'),('qza','qza','ax','bt')),
        (('az','bz','dx','ee'),('apqr','bz','dx','ee')),
        (('az','bz','ex','ex'),('az','bz','ex','ex')),
        (('pr','xy','zz','zr'),('pqr','xy','zz','qr')),
    )
    for i,(written,expanded) in enumerate(cases):
        page,line = f'owned{i}',f'line{i}'
        ids = []
        for f,d in zip(written,expanded,strict=True):
            rid = str(len(alignment))
            ids.append(rid)
            marked = f!=d
            alignment.append(dict(record_id=rid,byte_start=len(alignment)*3,page_event_path=page,
                line_event_path=line,status='accepted',facs=f,dipl=d,
                **{'class':'marked_changed' if marked else 'unchanged'},
                outside_chunks=['',''] if marked else [f],
                spans=[dict(facs=dict(text=f),dipl=dict(text=d))] if marked else []))
        runs.append(dict(run_id=f'run{i}',record_ids=ids,page_event_path=page,line_event_path=line))
    alignment.append(dict(record_id='barrier',byte_start=1000,page_event_path='owned3',line_event_path='line3',
                          status='excluded',reason='invented barrier'))
    return b''.join(map(encode,alignment)),b''.join(map(encode,runs))


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q = folder+'/alignment.jsonl.gz',folder+'/runs.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        alignment,runs = fixture()
        for path,data in ((p,alignment),(q,runs)):
            with (ROOT/path).open('xb') as stream:
                stream.write(gzip.compress(data,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(read(p,base.sha(p)),read(q,base.sha(q)),audit,noop,noop,True,(1,1))
            assert model.introduced(result['transitions']['ALL']) == (1,2)
            assert result['totals']['pairs']==24 and result['totals']['adjacent']==12
            assert result['source_lineage']['excluded'][0]['id']=='barrier'
            assert result['summaries']['ALL']['exact_page_mean']=='1/3'
            assert model.distance_class('ä','a\u0308',audit)==2
            assert model.distance_class('baa','ba',audit)==1
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(alignment,runs,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_HISTORICAL_NEAR_SUPPORT' and 'summaries' not in refused
        checks = dict(status='PASS', actual_both_multirecord_gzip_json_lines=True, independent_distance_rules=True,
                      same_and_distinct_created=True, original_barrier_retained=True, unicode_untouched=True,
                      coverage_and_gate=True, complete_candidate_saved=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1602.py','src/statistics/abbreviation_near_pairs.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES,role='HISTORICAL_DERIVED_ONLY'))
    start, peak, consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path in (ALIGNED,RUNS):
                budget()
                journal.write(encode(dict(path=path,sha256=SOURCES[path])))
                journal.flush()
                consumed.append(path)
                inputs.append(read(path,SOURCES[path]))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(*inputs,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()

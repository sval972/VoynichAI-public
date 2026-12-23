"""Test full width-unsupplied word forecasts with first words omitted."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1971 as complete
from tools import E1937 as projection

base,page,encode,markers=complete.base,complete.page,complete.encode,complete.markers
full,half,parity=complete.full,complete.half,complete.parity
SOURCE,VIEWS=complete.SOURCE,complete.VIEWS
OUT="results/E1976"
REG="data/metadata/E1976_registration.json"
PROTOCOL="experiments/E1976_NONINITIAL_HIDDEN_WIDTH_PROTOCOL.md"
CODE="tools/E1976.py"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        ff={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert ff.setdefault(g,f)==f
            words=r["tokens"]
            if audit:
                retained=list(half.span(locus,words))[1:]
            else:
                retained=list(projection.tail_slots(locus,words[1:]))
            groups[g][r["page"]].extend(retained)
        shape=[len(entries[v]),sum(len(r) for b in groups.values() for r in b.values())]
        if not owned:
            assert tuple(shape)==tuple(projection.EXPECTED["TRAIN"][v])
        checkpoint(dict(view=v,stage="NONINITIAL_FRAME",lines=shape[0],slots=shape[1]))
        led={}
        for f in sorted(set(ff.values())):
            fitting=[r for g,b in groups.items() if ff[g]!=f for seq in b.values() for r in seq]
            fit=complete.WidthFit(fitting)
            for g,b in sorted(groups.items()):
                if ff[g]!=f:
                    continue
                budget()
                led[g]={p:complete.page_result(rows,fit,audit) for p,rows in b.items()}
                checkpoint(dict(view=v,group=g,stage="NONINITIAL_HIDDEN_WIDTH_GROUP",pages=len(b)))
        flat={g:full.all_parts(b) for g,b in led.items()}
        support={}
        for i,k in enumerate(("WIDTH","SPELLING")):
            n=[sum(u["active"][i] for u in parts) for parts in flat.values()]
            a,b=sum(n),sum(x>0 for x in n)
            support[k]=dict(slots=a,groups=b,passes=a>=200 and b>=25)
        views[v]=dict(ledger=led,source_shape=shape,support=support)
    prefix="NONINITIAL_HIDDEN_WIDTH_"
    result=dict(views=views,source_policy_counts=policy,protected_access=False)
    if not all(q["passes"] for p in views.values() for q in p["support"].values()):
        return result | dict(outcome=prefix+"UNASSESSABLE",transport_consideration=False)
    for i,v in enumerate(VIEWS):
        seq=views[v]
        seq["comparison"]=complete.compare({g:full.all_parts(x) for g,x in seq["ledger"].items()},
                                           1976000+100*i,audit)
    tests=[x["comparison"] for x in views.values()]
    w=all(p["score"]["WIDTH"]["positive"] for p in tests)
    spell=all(p["score"]["SPELLING"]["positive"] for p in tests)
    rate=all(p["rate_residual"]["BOTH_LOCAL"]["equivalent"] for p in tests)
    verdict=("JOINT" if w and spell and rate else "BOTH_SCORE_COMPONENTS" if w and spell else
             "WIDTH_SCORE" if w else "SPELLING_SCORE" if spell else "OPEN")
    return result | dict(outcome=prefix+verdict,transport_consideration=w and spell)


def qualify():
    complete.qualify()
    words=["a","aaaa","aaa","bbaaa"]
    original=list(half.span("owned.4",words))
    retained=list(projection.tail_slots("owned.4",words[1:]))
    assert original[1:]==retained
    assert all(r.index>0 and r.cell[1]>0 for r in retained)


def fixture():
    yield from complete.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(s['passes'] for v in result['views'].values() for s in v['support'].values())
        assert all(v['comparison']['score']['WIDTH']['positive'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['original role and noninitial projection equality',
                'proper normalized width and word probabilities',
                'planted page width after first-word omission','both complete invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

"""Bound the union of two saved donor support margins on identical targets."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1839 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
OUT = 'results/E1843'
REG = 'data/metadata/E1843_registration.json'
PROTOCOL = 'experiments/E1843_UNION_ENDING_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1843.py'
SOURCE = {
    'results/E1839/producer.json.gz':'5a95f2d91e1962c0ef6d0b4a59fc5887cb803e7bd04019c1ec446b835a0895e8',
    'results/E1840/producer.json.gz':'6ad9464d459c897ddd5e37e6282fa409950df74011116c7064f10d6b36429c79',
}
VIEWS = tuple(w+'_'+m for w in ('ZL_EVA','IT_EVA') for m in ('EVA','STA1'))


def bounds(n, a, b, audit):
    assert 0 <= a <= n and 0 <= b <= n and n > 0
    if audit:
        return n-min(n-a,n-b), n-max(0,n-a-b)
    return max(a,b), min(n,a+b)


def panel(left, right, seed, audit):
    by_group = left['capacity']['group_states']
    other = right['ledger']
    assert by_group.keys() == other.keys()
    ledger = {}
    for g,z in sorted(by_group.items()):
        n = sum(z)
        a = z[1]+z[3]
        b = sum(bool(r['same'] or r['earlier']) for r in other[g])
        assert n == len(other[g])
        lo,hi = bounds(n,a,b,audit)
        ledger[g] = dict(targets=n,familiar=a,local=b,lower=lo,upper=hi)
    totals = {k:sum(r[k] for r in ledger.values()) for k in next(iter(ledger.values()))}
    assert totals['targets'] == sum(left['capacity']['counts']) == right['capacity']['targets']
    assert totals['familiar'] == sum(left['capacity']['counts'][i] for i in (1,3))
    assert totals['local'] == right['capacity']['counts']['union']
    lo,hi = [earlier.statistics({g:F(r[k],r['targets']) for g,r in ledger.items()},seed,audit)
             for k in ('lower','upper')]
    rates = [float(F(totals[k],totals['targets'])) for k in ('lower','upper')]
    excludes = max(rates[1],hi['mean'],*hi['deletion'],*hi['range']) < .5
    return dict(ledger=ledger,groups=len(ledger),totals=totals,occurrence=rates,
                lower=lo,upper=hi,majority_excluded=excludes)


def evaluate(left, right, audit, checkpoint):
    assert set(left['views']) == set(right['views']) == set(VIEWS)
    views = {}
    for i,v in enumerate(VIEWS):
        z = panel(left['views'][v],right['views'][v],1843000+i,audit)
        views[v] = z
        checkpoint(dict(view=v,groups=z['groups'],counts=z['totals']))
    outcome = 'HYBRID_MAJORITY_EXCLUDED' if all(z['majority_excluded'] for z in views.values()) else 'HYBRID_MAJORITY_OPEN'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views)


def run_once(source, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<256*1024**2 and time.monotonic()-start<120
    try:
        with ((ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal,
              (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress):
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            data = []
            for path,digest in source.items():
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                raw = edits.archive.read_once(path,digest,cap=16*1024**2)
                data.append(json.loads(raw))
                checkpoint(dict(archive=path,views=len(data[-1]['views'])))
            result = evaluate(*data,audit,checkpoint)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                  error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def qualify(audit):
    for n in range(1,7):
        universe = set(range(n))
        for a in range(n+1):
            for b in range(n+1):
                sizes = [len(set(x)|set(y)) for x in combinations(universe,a) for y in combinations(universe,b)]
                assert bounds(n,a,b,audit)==(min(sizes),max(sizes))


def fixture():
    left,right = {},{}
    for v in VIEWS:
        groups = {str(i):[8,1,0,1] for i in range(20)}
        rows = {str(i):[dict(same=[2] if j==0 else [],earlier=[]) for j in range(10)]
                for i in range(20)}
        left[v] = dict(capacity=dict(group_states=groups,counts=[160,20,0,20]))
        right[v] = dict(ledger=rows,capacity=dict(targets=200,counts=dict(union=20)))
    return dict(views=left),dict(views=right)


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        paths = {}
        for i,data in enumerate(fixture()):
            path = out+f'/invented_{i}.json.gz'
            base.write(path,data,True)
            paths[path] = base.sha(path)
        for audit in (False,True):
            qualify(audit)
            receipt = run_once(paths,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='HYBRID_MAJORITY_EXCLUDED'
        data = base.readgz(out+'/producer.json.gz')
        assert all(z['occurrence']==[.2,.3] for z in data['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive finite union bounds','matched group arithmetic','both invented finalizers']))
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
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    for path,digest in SOURCE.items():
        old = path.split('/')[1]
        closure = base.load(f'data/metadata/{old}_closure.json')
        assert closure['artifacts'][path]==digest and closure['audit']=='PASS' and closure['passes_remaining']==0
        assert closure['source']==earlier.SOURCE and closure['protected_passes']==0
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()

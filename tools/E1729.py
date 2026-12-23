"""Exact conditional tail bounds for three high-rate optional width laws."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1716 as whole

base,page,edits,aligned,encode = whole.base,whole.page,whole.edits,whole.aligned,whole.encode
SOURCE = whole.SOURCE
OUT = 'results/E1729'
REG = 'data/metadata/E1729_registration.json'
PROTOCOL = 'experiments/E1729_OPTIONAL_WIDTH_TAIL_BOUNDS_PROTOCOL.md'
CODE = 'tools/E1729.py'
CAPS = {'WHOLE_WORD':Fraction(2,5),'WHOLE_LINE':Fraction(2,5),'PER_MARK':Fraction(4,7)}
THRESHOLD = Fraction(1,300)


@lru_cache(maxsize=4096)
def tail(n,k,p,audit):
    assert 0<=k<=n and 0<p<1
    a,b = p.numerator,p.denominator
    c = b-a
    denominator = b**n
    if audit:
        term = c**n
        below = 0
        for j in range(k):
            below += term
            term,r = divmod(term*(n-j)*a,(j+1)*c)
            assert r==0
        return Fraction(denominator-below,denominator)
    return Fraction(sum(comb(n,j)*a**j*c**(n-j) for j in range(k,n+1)),denominator)


def counts(rows,audit):
    by_group = {m:defaultdict(lambda:[0,0]) for m in CAPS}
    lines = defaultdict(set)
    for r in rows:
        g,k = r['group'],r['kind'][1]
        if k in (3,6):
            by_group['WHOLE_WORD'][g][0] += 1
            by_group['WHOLE_WORD'][g][1] += (k==3)
            lines[g,r['locus']].add(k)
        if k>=3:
            by_group['PER_MARK'][g][0] += 1
            by_group['PER_MARK'][g][1] += (k==3)
    if audit:
        groups = defaultdict(lambda:defaultdict(list))
        for r in rows:
            groups[r['group']][r['locus']].append(r['kind'][1])
        for g,ls in groups.items():
            s = sum(3 in k for k in ls.values())
            n = sum(3 in k or 6 in k for k in ls.values())
            if n:
                by_group['WHOLE_LINE'][g] = [n,s]
    else:
        for (g,_),sizes in lines.items():
            by_group['WHOLE_LINE'][g][0] += 1
            by_group['WHOLE_LINE'][g][1] += (3 in sizes)
    return {m:dict(sorted(rs.items())) for m,rs in by_group.items()}


def test(groups,p,audit):
    n = sum(x[0] for x in groups.values())
    k = sum(x[1] for x in groups.values())
    b = tail(n,k,p,audit)
    deletion = {g:tail(n-m,k-j,p,audit) for g,(m,j) in groups.items()}
    worst = max(deletion.values(),default=Fraction(1))
    flips = next(s for s in range(k+1) if tail(n,k-s,p,audit)>THRESHOLD)
    supported = n>=15 and len(groups)>=8
    return dict(units=n,successes=k,groups=len(groups),cap=str(p),supported=supported,upper_tail=str(b),
                upper_tail_float=float(b),worst_deleted=str(worst),worst_deleted_float=float(worst),
                most_influential_groups=[g for g,q in deletion.items() if q==worst],
                flips_to_exceed=flips,contradicts=supported and max(b,worst)<=THRESHOLD,
                group_counts=groups,group_deleted={g:str(q) for g,q in deletion.items()})


def describe(rows,audit,with_test):
    g = counts(rows,audit)
    hist = Counter(r['kind'][1] for r in rows)
    record = dict(runs=len(rows),groups=len({r['group'] for r in rows}),width_counts={str(k):v for k,v in sorted(hist.items())},
                  per_law_counts=g,width_identity_sha=sha256(encode([[r['locus'],r['i'],r['group'],r['kind'][1]] for r in rows])).hexdigest())
    if with_test:
        record['tests'] = {m:test(g[m],cap,audit) for m,cap in CAPS.items()}
    return record


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    first,second = entries.values()
    shared = set()
    for l in first.keys()&second.keys():
        a,b = first[l],second[l]
        assert all(a[k]==b[k] for k in ('page','group','fold'))
        if a['tokens'][1:]==b['tokens'][1:]:
            shared.add(l)
    views = {}
    for v,recs in entries.items():
        rows = [r for r in whole.project(recs,audit,budget) if r['kind']]
        views[v] = dict(full=describe(rows,audit,True),agreed=describe([r for r in rows if r['locus'] in shared],audit,False))
        checkpoint(dict(view=v,runs=len(rows)))
    a,b = (z['agreed'] for z in views.values())
    assert all(a[k]==b[k] for k in ('runs','groups','width_counts','per_law_counts'))
    incompatible = [m for m in CAPS if all(z['full']['tests'][m]['contradicts'] for z in views.values())]
    unassessable = [m for m in CAPS if any(not z['full']['tests'][m]['supported'] for z in views.values())]
    status = 'ALL_THREE_TAIL_BOUNDS_CONTRADICTED' if len(incompatible)==3 else 'PARTIAL_TAIL_CONTRADICTION' if incompatible else 'UNASSESSABLE' if len(unassessable)==3 else 'UNRESOLVED'
    return dict(outcome=status,decision=dict(incompatible=incompatible,unassessable=unassessable),
                views=views,shared_complete_tails=len(shared),source_policy_counts=policy)


def qualify():
    limits = (Fraction(3,5),Fraction(4,5))
    for rate in limits:
        for sizes in product(range(1,8),repeat=3):
            choices = [(tuple(m*k for k in sizes),w) for m,w in ((1,1-rate),(2,rate))]
            eligible = sum(w for row,w in choices if 3 in row or 6 in row)
            success = sum(w for row,w in choices if 3 in row)
            assert not eligible or success/eligible<=CAPS['WHOLE_LINE']
            if len(set(sizes))==1:
                assert not eligible or success/eligible<=CAPS['WHOLE_WORD']
    for n in range(1,7):
        for rates in product(limits,repeat=n):
            masses = Counter()
            for bits in product((0,1),repeat=n):
                p = Fraction(1)
                for q,b in zip(rates,bits,strict=True):
                    p *= q if b else 1-q
                masses[n+sum(bits)] += p
            eligible = sum(v for k,v in masses.items() if k>=3)
            assert masses.total()==1
            assert not eligible or masses[3]/eligible<=CAPS['PER_MARK']
    for p in set(CAPS.values()):
        for n in range(30):
            for j in range(n+1):
                assert tail(n,j,p,False)==tail(n,j,p,True)
    assert tail(2,2,CAPS['WHOLE_WORD'],True)==Fraction(4,25)
    assert not test({'g':[20,20]},CAPS['WHOLE_WORD'],False)['supported']
    rows = [dict(group='G',locus='L',kind=((),k)) for k in (3,6,3,4)]
    expected = {'WHOLE_WORD':{'G':[3,2]},'WHOLE_LINE':{'G':[1,1]},'PER_MARK':{'G':[4,2]}}
    assert counts(rows,False)==counts(rows,True)==expected


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in whole.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='ALL_THREE_TAIL_BOUNDS_CONTRADICTED'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['exhaustive conditional caps','heterogeneous rates and shared-line dependence',
                       'independent exact binomial recurrence','full invented replay and support']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

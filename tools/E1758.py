"""Certify triple lower bounds for arbitrary independent nonnegative anchors."""
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import io
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1757 as previous

base,page,encode = previous.base,previous.page,previous.encode
SOURCE = {'results/E1757/producer.json.gz':'5a02a1cf6ffa0bf0ddeed7c8445cba4680659a08a696a71d188ce1e2eb5926b5'}
OUT = 'results/E1758'
REG = 'data/metadata/E1758_registration.json'
PROTOCOL = 'experiments/E1758_ARBITRARY_PAGE_ANCHOR_BOUND_PROTOCOL.md'
CODE = 'tools/E1758.py'
CAP = F(1)
PAIR_MARGIN = F(2,1000)
TRIPLE_MARGIN = F(25,100000)
GUARD = F(1,10**9)
VIEWS = ('ZL_EVA','IT_EVA')


def read(path,digest):
    assert path in SOURCE or path.startswith(OUT+'/owned/')
    b = (ROOT/path).read_bytes()
    assert len(b)<=16*1024**2 and sha256(b).hexdigest()==digest
    with gzip.GzipFile(fileobj=io.BytesIO(b)) as f:
        raw = f.read(16*1024**2+1)
    assert len(raw)<=16*1024**2
    return json.loads(raw,parse_float=Decimal)


def minimizers(r,lam):
    w,a,b = r
    z = lam*w-a
    if b:
        x = min(CAP,max(F(0),z/(2*b)))
        return x,x
    if z<0:
        return F(0),F(0)
    if z>0:
        return CAP,CAP
    return F(0),CAP


def coverage(rows,lam):
    q = [minimizers(r,lam) for r in rows]
    lo,hi = (sum(r[0]*x[j] for r,x in zip(rows,q,strict=True)) for j in (0,1))
    return lo,hi,q


def select_dual(rows,target,audit):
    if target==0:
        return F(0)
    cuts = sorted({F(0)}|{(a+2*b*x)/w for w,a,b in rows if w for x in (F(0),CAP)})
    if audit:
        possible = [k for k in cuts if (lambda q:q[0]<=target<=q[1])(coverage(rows,k))]
        for left,right in zip(cuts,cuts[1:]):
            mid = (left+right)/2
            slope,offset = F(0),F(0)
            for r in rows:
                w,a,b = r
                x,_ = minimizers(r,mid)
                if 0<x<CAP:
                    assert b
                    slope += w*w/(2*b)
                    offset -= w*a/(2*b)
                else:
                    offset += w*x
            if slope:
                k = (target-offset)/slope
                if left<=k<=right:
                    possible.append(k)
        assert possible
        return min(possible)
    last = None
    for k in cuts:
        lo,hi,_ = coverage(rows,k)
        if lo<=target<=hi:
            return k
        if target<lo:
            assert last is not None
            before,high = last
            assert high<target<lo
            return before+(k-before)*(target-high)/(lo-high)
        last = k,hi
    raise AssertionError('DUAL_TARGET_UNBRACKETED')


def bound(rows,target,audit):
    if target>CAP*sum(r[0] for r in rows):
        return None
    lam = select_dual(rows,target,audit)
    lo,hi,solutions = coverage(rows,lam)
    assert lo<=target<=hi or target==0
    extra = max(F(0),target-lo)
    allocation = []
    for (w,_,_),(a,b) in zip(rows,solutions,strict=True):
        add = min(b-a,extra/w) if w else F(0)
        extra -= w*add
        allocation.append(a+add)
    assert not extra
    mass = sum(w*x for (w,_,_),x in zip(rows,allocation,strict=True))
    cost = sum(a*x+b*x*x for (_,a,b),x in zip(rows,allocation,strict=True))
    dual = lam*target+sum(a*x+b*x*x-lam*w*x for (w,a,b),(x,_) in zip(rows,solutions,strict=True))
    assert mass>=target and cost==dual and all(0<=x<=CAP for x in allocation)
    return lam,cost,allocation


def group_rows(view):
    assert view['support'] is True
    out = {}
    for g,r in sorted(view['group_table'].items()):
        n,h,t,u = r['counts']
        assert n>0 and t>0 and 0<=h<=n and 0<=u<=t
        _,p2,g2,_,p3,c2,c3 = map(F,r['rate'])
        assert all(0<=x<=1 for x in (p2,g2,p3)) and c2>=0 and c3>=0
        out[g] = (F(h,n),p2,g2,F(u,t),p3,c2,c3)
    assert len(out)==view['groups'] and len(out)>=20
    return out


def assess(rows,audit,guard):
    n = len(rows)
    pair,p2,g2,triple,p3,c2,c3 = [sum(x) for x in zip(*rows,strict=True)]
    target = max(F(0),pair-p2-n*(PAIR_MARGIN+guard))
    if target>g2*CAP:
        return dict(pair_capacity=False)
    s = target/g2 if g2 else F(0)
    common = (p3+c2*s+c3*s*s)/n
    inputs = [(r[2],r[5],r[6]) for r in rows]
    lam,cost,alloc = bound(inputs,target,audit)
    adaptive = (p3+cost)/n
    assert adaptive<=common
    observed = triple/n
    upper = observed+TRIPLE_MARGIN+guard
    return dict(pair_capacity=True,observed=str(observed),observed_pair=str(pair/n),pair_target=str(target/n),
                lower_common=str(common),lower_adaptive=str(adaptive),dual=str(lam),s2_common=str(s),
                allocation_sha=sha256(encode([str(x) for x in alloc])).hexdigest(),
                common_excess=common>upper,adaptive_excess=adaptive>upper)


def evaluate(raw,_,__,audit,budget,checkpoint,owned):
    assert raw['outcome']=='BOTH_TRIPLE_INADEQUATE' and set(raw['views'])==set(VIEWS)
    views = {}
    for v in VIEWS:
        original = raw['views'][v]
        rows = group_rows(original)
        outcomes = {}
        for omit in (None,*rows):
            budget()
            q = [r for g,r in rows.items() if g!=omit]
            a,b,c = [assess(q,audit,k) for k in (-GUARD,F(0),GUARD)]
            fields = ('pair_capacity','common_excess','adaptive_excess')
            stable = all(a.get(k)==c.get(k) for k in fields)
            outcomes[omit or 'FULL'] = b | dict(stable=stable)
        views[v] = dict(groups=len(rows),counts=original['counts'],scenarios=outcomes)
        checkpoint(dict(view=v,groups=len(rows),scenarios=len(outcomes)))
    x = [r for v in views.values() for r in v['scenarios'].values()]
    outcome = 'UNRESOLVED'
    if not all(r['stable'] for r in x):
        outcome = 'NUMERIC_BOUNDARY_UNRESOLVED'
    elif not all(r['pair_capacity'] for r in x):
        outcome = 'PAIR_CAPACITY_INADEQUATE'
    elif all(r['adaptive_excess'] for r in x):
        outcome = 'GROUP_ADAPTIVE_ANCHOR_OBSTRUCTION'
    elif all(v['scenarios']['FULL']['adaptive_excess'] for v in views.values()):
        outcome = 'GROUP_ADAPTIVE_POINT_OBSTRUCTION'
    elif all(r['common_excess'] for r in x):
        outcome = 'COMMON_WEIGHT_ANCHOR_OBSTRUCTION'
    return dict(outcome=outcome,decision=dict(anchor_family=outcome),views=views)


def qualify():
    for audit in (False,True):
        assert bound([(F(1),F(0),F(1))]*2,F(1),audit)==(F(1),F(1,2),[F(1,2)]*2)
        rows = [(F(1),F(1),F(0)),(F(1),F(2),F(0))]
        assert bound(rows,F(1,2),audit)==(F(1),F(1,2),[F(1,2),F(0)])
        assert bound(rows,F(3),audit) is None
        assert bound(rows,F(0),audit)==(F(0),F(0),[F(0),F(0)])


def fixture():
    views = {}
    for v in VIEWS:
        table = {}
        for i in range(36):
            table[f'G{i}'] = dict(counts=[1000,40,10000,8],
                rate=[.04,.01,.9,.0008,.0001,.038+(i%4)*.001,.9])
        views[v] = dict(support=True,groups=36,counts=[36000,1440,360000,288],group_table=table)
    return dict(outcome='BOTH_TRIPLE_INADEQUATE',views=views)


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
            result = evaluate(read(path,digest),split,folds,audit,budget,checkpoint,owned)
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
        f.write(encode(fixture()))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,None,None,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='GROUP_ADAPTIVE_ANCHOR_OBSTRUCTION'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact group-adaptive primal and dual equality','linear and quadratic boundary cases','independent dual selection','full authored-format fixture and audit']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),None,None,OUT,audit,freeze)))


if __name__=='__main__':
    main()

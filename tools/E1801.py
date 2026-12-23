"""Certify an outer bound for flexible static one-site scaffold laws."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack, kron, vstack

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1800 as fixed

geometry,outer = fixed.geometry,fixed.outer
base,page,edits,aligned,encode = fixed.base,fixed.page,fixed.edits,fixed.aligned,fixed.encode
matched,bound,units = fixed.matched,fixed.bound,fixed.units
SOURCE,RUNTIME = fixed.SOURCE,fixed.RUNTIME
OUT = 'results/E1801'
REG = 'data/metadata/E1801_registration.json'
PROTOCOL = 'experiments/E1801_FLEXIBLE_STATIC_SCAFFOLD_BOUND_PROTOCOL.md'
CODE = 'tools/E1801.py'
SCALE,ERROR,GUARD = outer.SCALE,outer.ERROR,outer.GUARD
STEPS = 16


def repeat_floor(p,forms,audit):
    keys = {w:fixed.signatures(forms[w]) for w in sorted(p)}
    if audit:
        inverse = defaultdict(set)
        for w,z in keys.items():
            for k in z:
                inverse[k].add(w)
        size = {k:len(z) for k,z in inverse.items()}
    else:
        size = Counter(k for z in keys.values() for k in z)
    largest = {w:max(size[k] for k in z) for w,z in keys.items()}
    size_floor = sum(p[w]/n for w,n in largest.items())
    baseline = sum(x*x for x in p.values())
    floor = max(size_floor,baseline)
    assert 0<floor<=1
    return floor,dict(size_floor=str(size_floor),largest_family=max(largest.values()),
                      singleton_types=sum(n==1 for n in largest.values()))


def law_bounds(law,forms,adjacency,audit):
    weights = {w:max(1,round(x*outer.fixed.relaxed.SCALE)) for w,x in law.items()}
    total = sum(weights.values())
    p = {w:F(x,total) for w,x in weights.items()}
    deg = {w:sum(p.get(v,0) for v in adjacency.get(w,())) for w in p}
    iid = (sum(x*x for x in p.values()),sum(p[w]*d for w,d in deg.items()),
           sum(p[w]*d*d for w,d in deg.items()))
    floor,info = repeat_floor(p,forms,audit)
    return outer.quantize([iid])[0],1-floor,info


def fit_laws(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    groups = {}
    for rs in rows.values():
        for r in rs:
            assert groups.setdefault(r['group'],r['fold'])==r['fold']
    rates,fit_receipts = {},{}
    for k in sorted(set(groups.values())):
        budget()
        fits = {}
        for v,rs in rows.items():
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        rates[k],fit_receipts[str(k)] = {},{}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            p = units.learned.marginal(fits[v],stock,audit)
            rates[k][v],fit_receipts[str(k)][v] = {},{}
            for m,forms,graph in zip(outer.MODES,({w:tuple(w) for w in stock},atoms),(eva,sta),strict=True):
                adjacency = units.prior.neighbors(graph)
                rates[k][v][m],fit_receipts[str(k)][v][m] = {},[]
                for cell,law in sorted(p.items()):
                    budget()
                    iid,r,info = law_bounds(law,forms,adjacency,audit)
                    rates[k][v][m][cell] = iid,r
                    fit_receipts[str(k)][v][m].append(dict(cell=list(cell),iid=iid,max_edit=str(r),**info))
        checkpoint(dict(fold=k,known_types=len(stock)))
    return rates,groups,fit_receipts,policy


def support(row,price):
    p = tuple(price)+(F(0),)*(3-len(price))
    s,e,b = p
    cap = F(row['cap'])
    iid = sum(q*F(x,SCALE) for q,x in zip(p,row['iid'],strict=True))
    if b>=0:
        r = cap if e-s+b>0 else F(0)
        w = r
    else:
        r = min(cap,max(F(0),(e-s)/(-2*b)))
        w = r*r
    scaffold = s*(1-r)+e*r+b*w
    return max(iid,scaffold)


def nomination_points(row,d):
    base = tuple(F(x,SCALE) for x in row['iid'])
    r = F(row['cap'])
    if d==2:
        return [base[:2],(F(1),F(0)),(1-r,r)]
    points = [base]
    for i in range(STEPS+1):
        q = r*i/STEPS
        points.extend(((1-q,q,q*q),(1-q,q,q)))
    return points


def nominate(rows,weights,actual,d):
    values = np.array([nomination_points(r,d) for r in rows],dtype=float)
    k,n,_ = values.shape
    points = values.reshape(-1,d)
    capacities = -kron(eye(k,format='csr'),np.ones((n,1)),format='csr')
    c = csr_matrix(np.column_stack([points,-points]))
    A = vstack([hstack([c,capacities],format='csr'),csr_matrix([[1.]*(2*d)+[0.]*k])],format='csr')
    box = geometry.target_box(actual,d)
    objective = [-float(a) for a,_ in box]+[float(b) for _,b in box]+list(map(float,weights))
    fit = linprog(objective,A_ub=A,b_ub=[0.]*(n*k)+[1.],
                  bounds=[(0.,1.)]*(2*d)+[(-1.,1.)]*k,
                  method='highs-ds',options={'time_limit':3.,'maxiter':2000})
    if not fit.success:
        return None
    return tuple(F(round(SCALE*(x-y)),SCALE) for x,y in zip(fit.x[:d],fit.x[d:2*d],strict=True))


def certify(rows,weights,actual,price,audit):
    if price is None:
        return None
    box = geometry.target_box(actual,len(price))
    lower = sum(q*(a if q>=0 else b) for q,(a,b) in zip(price,box,strict=True))
    upper = F(0)
    for r,w in zip(rows,weights,strict=True):
        m = support(r,price)
        if audit:
            assert all(sum(x*y for x,y in zip(p,price,strict=True))<=m
                       for p in nomination_points(r,len(price)))
        upper += w*m
    upper += ERROR*sum(map(abs,price))
    gap = lower-upper
    if gap<=GUARD:
        return None
    return dict(prices=list(map(str,price)),target_lower=str(lower),model_upper=str(upper),gap=str(gap))


def panel(rows,audit,old_prices):
    weights,actual = outer.weighted(rows)
    used,unsolved = {},[]
    for d in (2,3):
        price = old_prices.get(d)
        cert = certify(rows,weights,actual,price,audit)
        if cert is None:
            price = nominate(rows,weights,actual,d)
            if price is None:
                unsolved.append(d)
            cert = certify(rows,weights,actual,price,audit)
        if cert is not None:
            used[d] = price
            status = 'PAIR_OUTER_OBSTRUCTION' if d==2 else 'JOINT_OUTER_OBSTRUCTION'
            return dict(actual=list(map(str,actual)),status=status,certificate=cert,
                        unsolved_dimensions=unsolved),used
    status = 'UNASSESSABLE_CERTIFICATION' if unsolved else 'OUTER_OPEN'
    return dict(actual=list(map(str,actual)),status=status,certificate=None,
                unsolved_dimensions=unsolved),used


def summarize(source,fit,folds,view,mode,audit,budget):
    rows = []
    for r in source['ledger']:
        iid,cap = fit[folds[r['group']]][view][mode][tuple(r['cell'])]
        assert iid==r['law'][0]
        rows.append(dict(group=r['group'],cell=r['cell'],counts=r['counts'],iid=iid,cap=str(cap)))
    counts = [sum(r['counts'][i] for r in rows) for i in range(4)]
    groups = sorted({r['group'] for r in rows})
    assert source['counts']==counts and source['groups']==len(groups)
    panels = {}
    if source['support']:
        full,prices = panel(rows,audit,{})
        panels['FULL'] = full
        for g in groups:
            budget()
            panels[g],_ = panel([r for r in rows if r['group']!=g],audit,prices)
    return dict(counts=counts,groups=len(groups),support=source['support'],panels=panels,ledger=rows)


def evaluate(raw,record,split,folds,audit,budget,checkpoint,owned):
    rates,groups,receipts,policy = fit_laws(raw,split,folds,audit,budget,checkpoint,owned)
    if not owned:
        assert record['outcome']=='UNRESOLVED_DOUBLE_EDIT_CAPACITY'
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,z in q.items():
            views[v][m] = summarize(z,rates,groups,v,m,audit,budget)
            checkpoint(dict(view=v,mode=m,panels=len(views[v][m]['panels'])))
    panels = [z for v in views.values() for z in v.values()]
    outcome = 'UNASSESSABLE_FLEXIBLE_STATIC_SCAFFOLD'
    if all(z['support'] for z in panels):
        outcomes = {p['status'] for z in panels for p in z['panels'].values()}
        outcome = 'UNRESOLVED_FLEXIBLE_STATIC_SCAFFOLD'
        if outcomes<={'PAIR_OUTER_OBSTRUCTION','JOINT_OUTER_OBSTRUCTION'}:
            outcome = 'ROBUST_FLEXIBLE_STATIC_SCAFFOLD_OBSTRUCTION'
        elif outcomes=={'OUTER_OPEN'}:
            outcome = 'FLEXIBLE_STATIC_SCAFFOLD_OUTER_OPEN'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,fit=receipts,source_policy_counts=policy)


def qualify():
    p = {w:F(1,4) for w in ('a','ab','ac','zzzz')}
    forms = {w:tuple(w) for w in p}
    a,b = [repeat_floor(p,forms,q) for q in (False,True)]
    assert a==b and a[0]==F(1,2)
    row = dict(group='invented',iid=[SCALE//4,3*SCALE//8,3*SCALE//16],cap='1/2')
    assert support(row,(F(1,10),F(7,10),F(-1)))==F(19,100)
    examples = (([10000,5000,10000,2500],'PAIR_OUTER_OBSTRUCTION'),
                ([10000,10000,10000,1900],'JOINT_OUTER_OBSTRUCTION'),
                ([10000,5000,7500,1875],'OUTER_OPEN'))
    for counts,status in examples:
        x,y = [panel([row|dict(counts=counts)],q,{})[0] for q in (False,True)]
        assert x==y and x['status']==status


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                journal.write(encode(dict(path=path,sha256=digest,role=role)));journal.flush()
                consumed.append(path)
            (path,h),(archive,digest) = sources.items()
            mark(path,h,'DERIVED_TRAIN_FITTING')
            raw = edits.read_archive(path,h,True)
            mark(archive,digest,'AUTHORED_TRAIN_OBSERVATIONS')
            record = json.loads(edits.archive.read_once(archive,digest,cap=16*1024**2))
            result = evaluate(raw,record,split,folds,audit,budget,checkpoint,owned)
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
    p = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    h = base.sha(p)
    invented = edits.read_archive(p,h,True)
    record = outer.evaluate(invented,split,folds,False,lambda:None,lambda row:None,True)
    saved = out+'/invented_reference.json.gz'
    base.write(saved,record,True)
    sources = {p:h,saved:base.sha(saved)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['family size floor','analytic interior support optimum','exact pair and joint separation',
                         'known open case','invented archive join and both phases']))
    print(out+'/qualification.json')


def main():
    runtime = dict(interpreter=Path(sys.executable).relative_to(ROOT).as_posix(),
                   python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__)
    assert base.load(RUNTIME)==runtime
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

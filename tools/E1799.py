"""Construct or exclude fixed edit-link laws under actual line geometry."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import floor
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, kron, vstack

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1798 as outer

base,page,edits,aligned,encode = outer.base,outer.page,outer.edits,outer.aligned,outer.encode
matched,aligned_scope,bound = outer.matched,outer.aligned_scope,outer.bound
ARCHIVE = 'results/E1798/producer.json.gz'
ARCHIVE_SHA = '5850a0214d7907a249102b15d2c4a43c22a0c5dc43dad01709a5fb2a1c109c93'
SOURCE = outer.SOURCE | {ARCHIVE:ARCHIVE_SHA}
OUT = 'results/E1799'
REG = 'data/metadata/E1799_registration.json'
PROTOCOL = 'experiments/E1799_TRUE_TRIPLE_LINK_GEOMETRY_PROTOCOL.md'
CODE = 'tools/E1799.py'
RUNTIME = outer.RUNTIME
SCALE,ERROR,GUARD = outer.SCALE,outer.ERROR,outer.GUARD
MARGINS = (outer.MATCH,outer.MATCH,outer.MARGIN)


def matching(sizes,audit):
    n = sum(sizes)
    total = sum(a*b*c for a,b,c in combinations(sizes,3))
    order = sorted(range(len(sizes)),key=lambda i:(sizes[i],i))
    best,choice = 0,[0]*len(sizes)
    for m in range(1,min(n//2,n-max(sizes))+1):
        caps = [min(m,k) for k in sizes]
        remain,take = 2*m,[0]*len(sizes)
        for i in order:
            take[i] = min(caps[i],remain)
            remain -= take[i]
            if not remain:
                break
        assert remain==0
        cost = sum(a*b for a,b in zip(take,sizes,strict=True))
        if audit:
            cutoff = sizes[i]
            lower = cutoff*2*m-sum(k*max(cutoff-s,0) for k,s in zip(caps,sizes,strict=True))
            assert lower==cost
        value = m*n-cost
        if value>best:
            best,choice = value,take
    slots = [(i,j) for i,k in enumerate(choice) for j in range(k)]
    m = len(slots)//2
    pairs = list(zip(slots[:m],slots[m:],strict=True))
    assert all(a[0]!=b[0] for a,b in pairs)
    assert best==sum(n-sizes[a[0]]-sizes[b[0]] for a,b in pairs)<=total
    return total,best,choice


def geometry(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    assert lineage['passes']
    sites,identities = aligned_scope.match_slots(rows,lineage)
    views = {v:[] for v in rows}
    for k in sorted({r['fold'] for rs in rows.values() for r in rs}):
        budget()
        stock = set.intersection(*({r['word'] for r in rs if r['fold']!=k} for rs in rows.values()))
        for v,rs in rows.items():
            pages,identity = outer.triple.prior.projection([r for r in rs if r['fold']==k],sites[v],stock)
            for p,lines in sorted(pages.items()):
                budget()
                for cell in sorted(set().union(*(set(z) for z in lines.values()))):
                    locus_sizes = [(l,z[cell].total()) for l,z in sorted(lines.items()) if cell in z]
                    if len(locus_sizes)<3:
                        continue
                    total,cap,choice = matching(tuple(n for _,n in locus_sizes),audit)
                    views[v].append(dict(page=p,group=identity[p],fold=k,cell=list(cell),
                                         line_sizes=[list(x) for x in locus_sizes],triples=total,
                                         projected_links=cap,endpoints=choice))
        checkpoint(dict(fold=k,stock=len(stock)))
    left,right = views.values()
    assert left==right
    return left,dict(source_policy_counts=policy,aligned_lines=lineage['lines'],agreed_roles=len(identities))


def cap_rows(receipt,ledger):
    geometry = defaultdict(lambda:[0,0])
    for r in receipt:
        c = geometry[r['group'],tuple(r['cell'])]
        c[0] += r['triples']
        c[1] += r['projected_links']
    assert {(r['group'],tuple(r['cell'])) for r in ledger}==geometry.keys()
    result = []
    for r in ledger:
        total,links = geometry[r['group'],tuple(r['cell'])]
        assert r['counts'][0]==3*total
        cap = F(links,total)
        b,a,e = r['law']
        law = [b,*[[x+cap*(y-x) for x,y in zip(b,z,strict=True)] for z in (a,e)]]
        result.append(r|dict(law=law,cap=str(cap)))
    return result


def target_box(actual,dimensions,tightened=False):
    margin = outer.MATCH_BUFFER if tightened else F(0)
    return [(max(F(0),a-m+margin),min(F(1),a+m-margin))
            for a,m in zip(actual[:dimensions],MARGINS[:dimensions],strict=True)]


def primal(rows,weights,actual,d):
    values = np.array([r['law'] for r in rows],dtype=float)[:,:,:d]/SCALE
    w = np.array(weights,dtype=float)
    base_rate = np.sum(values[:,0,:]*w[:,None],axis=0)
    deltas = ((values[:,1:,:]-values[:,:1,:])*w[:,None,None]).reshape(-1,d).T
    cap = kron(eye(len(rows),format='csr'),np.array([[1.,1.]]),format='csr')
    A = vstack([cap,csr_matrix(deltas),csr_matrix(-deltas)],format='csr')
    box = target_box(actual,d,True)
    rhs = [1.]*len(rows)+[float(h)-b for (_,h),b in zip(box,base_rate,strict=True)]
    rhs += [b-float(l) for (l,_),b in zip(box,base_rate,strict=True)]
    fit = linprog(np.zeros(2*len(rows)),A_ub=A,b_ub=rhs,bounds=(0.,1.),
                  method='highs-ds',options={'time_limit':3.,'maxiter':2000})
    if not fit.success:
        return None
    vals,points = [F(0)]*3,[]
    for row,w,(x,y) in zip(rows,weights,fit.x.reshape(-1,2),strict=True):
        a = min(SCALE,max(0,floor(float(x)*SCALE)))
        b = min(SCALE-a,max(0,floor(float(y)*SCALE)))
        points.append([a,b])
        for j,z in enumerate(zip(*row['law'],strict=True)):
            vals[j] += w*F((SCALE-a-b)*z[0]+a*z[1]+b*z[2],SCALE**2)
    if any(abs(vals[i]-actual[i])+ERROR>MARGINS[i] for i in range(d)):
        return None
    return dict(points=points,rates=list(map(str,vals)))


def separate(rows,weights,actual,d,audit):
    values = np.array([r['law'] for r in rows],dtype=float)[:,:,:d]/SCALE
    k = len(rows)
    directions = values.reshape(-1,d)
    supports = -kron(eye(k,format='csr'),np.ones((3,1)),format='csr')
    cols = csr_matrix(np.column_stack([directions,-directions]))
    from scipy.sparse import hstack
    A = vstack([hstack([cols,supports],format='csr'),
                csr_matrix([[1.]* (2*d)+[0.]*k])],format='csr')
    box = target_box(actual,d)
    objective = [-float(l) for l,_ in box]+[float(h) for _,h in box]+list(map(float,weights))
    result = linprog(objective,A_ub=A,b_ub=[0.]*(3*k)+[1.],
                     bounds=[(0.,1.)]*(2*d)+[(-1.,1.)]*k,
                     method='highs-ds',options={'time_limit':3.,'maxiter':2000})
    if not result.success:
        return None
    price = [F(round(SCALE*(x-y)),SCALE) for x,y in zip(result.x[:d],result.x[d:2*d],strict=True)]
    lower = sum(x*(l if x>=0 else h) for x,(l,h) in zip(price,box,strict=True))
    upper = F(0)
    for r,w in zip(rows,weights,strict=True):
        candidates = [sum(F(c,SCALE)*p for c,p in zip(z[:d],price,strict=True)) for z in r['law']]
        support = sorted(candidates)[-1] if audit else max(candidates)
        assert all(x<=support for x in candidates)
        upper += w*support
    upper += ERROR*sum(map(abs,price))
    gap = lower-upper
    if gap<=GUARD:
        return None
    return dict(prices=list(map(str,price)),target_lower=str(lower),
                model_upper=str(upper),certified_gap=str(gap))


def panel(rows,audit):
    w,a = outer.weighted(rows)
    joint = primal(rows,w,a,3)
    out = dict(actual=list(map(str,a)),joint_witness=joint)
    if joint is not None:
        return out|dict(status='CONSTRUCTIBLE')
    pair = primal(rows,w,a,2)
    if pair is not None:
        gap = separate(rows,w,a,3,audit)
        return out|dict(status='DOUBLE_EDIT_OBSTRUCTION' if gap else 'UNRESOLVED',
                        pair_witness=pair,separator=gap)
    gap = separate(rows,w,a,2,audit)
    return out|dict(status='PAIR_OBSTRUCTION' if gap else 'UNASSESSABLE_PAIR',
                    pair_witness=None,separator=gap)


def summarize(receipt,archive,audit,budget):
    rows = cap_rows(receipt,archive['ledger'])
    groups = sorted({r['group'] for r in rows})
    counts = [sum(r['counts'][i] for r in rows) for i in range(4)]
    assert counts==archive['counts'] and len(groups)==archive['groups']
    panels = {}
    if archive['support']:
        for name in (None,*groups):
            budget()
            panels[name or 'FULL'] = panel([r for r in rows if r['group']!=name],audit)
    compact = [dict(id=r['id'],group=r['group'],cell=r['cell'],cap=r['cap'],
                    counts=r['counts'],law=[[str(x) for x in z] for z in r['law']]) for r in rows]
    return dict(counts=counts,groups=len(groups),support=archive['support'],panels=panels,ledger=compact)


def evaluate(raw,prior_result,split,folds,audit,budget,checkpoint,owned):
    receipt,source = geometry(raw,split,folds,audit,budget,checkpoint,owned)
    if not owned:
        assert prior_result['outcome']=='UNRESOLVED_DOUBLE_EDIT_CAPACITY'
    views = {}
    for v,q in prior_result['views'].items():
        views[v] = {}
        for m,z in q.items():
            views[v][m] = summarize(receipt,z,audit,budget)
            checkpoint(dict(view=v,mode=m,panels=len(views[v][m]['panels'])))
    panels = [z for v in views.values() for z in v.values()]
    outcome = 'UNASSESSABLE_TRUE_GEOMETRY'
    if all(z['support'] for z in panels):
        statuses = {r['status'] for z in panels for r in z['panels'].values()}
        outcome = 'UNRESOLVED_TRUE_GEOMETRY'
        if len(statuses)==1:
            outcome = {'CONSTRUCTIBLE':'JOINT_TRUE_GEOMETRY_CONSTRUCTIBLE',
                       'PAIR_OBSTRUCTION':'ROBUST_TRUE_GEOMETRY_PAIR_OBSTRUCTION',
                       'DOUBLE_EDIT_OBSTRUCTION':'ROBUST_TRUE_GEOMETRY_DOUBLE_EDIT_OBSTRUCTION',
                       'UNRESOLVED':outcome,'UNASSESSABLE_PAIR':'UNASSESSABLE_TRUE_GEOMETRY'}[statuses.pop()]
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,geometry=receipt,**source)


def qualify():
    for sizes in ((1,1,1),(2,2,1),(3,1,1),(2,3,1,2),(4,1,2)):
        n = sum(sizes)
        slots = tuple(i for i,k in enumerate(sizes) for _ in range(k))
        @lru_cache(None)
        def brute(left):
            if not left:
                return 0
            a,*tail = left
            best = brute(tuple(tail))
            for j,b in enumerate(tail):
                if a!=b:
                    best = max(best,n-sizes[a]-sizes[b]+brute(tuple(tail[:j]+tail[j+1:])))
            return best
        a,b = [matching(sizes,audit) for audit in (False,True)]
        assert a==b and a[1]==brute(slots)
    k = outer.fixed.kernel(dict.fromkeys('abc',1/3),{('a','b'),('a','c'),('b','c')},True)
    adj = {'a':['b','c'],'b':['a','c'],'c':['a','b']}
    v = outer.quantize(outer.components(k,adj,True))
    for count,status in (([15000,10000,20000,6667],'CONSTRUCTIBLE'),
                         ([15000,10000,20000,10000],'DOUBLE_EDIT_OBSTRUCTION'),
                         ([15000,24000,6000,3000],'PAIR_OBSTRUCTION')):
        row = dict(group='toy',counts=count,law=v)
        a,b = [panel([row],audit) for audit in (False,True)]
        assert a==b and a['status']==status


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
            (path,h),(saved,digest) = sources.items()
            mark(path,h,'DERIVED_TRAIN_GEOMETRY')
            raw = edits.read_archive(path,h,True)
            mark(saved,digest,'AUTHORED_TRAIN_COEFFICIENTS')
            record = json.loads(edits.archive.read_once(saved,digest,cap=16*1024**2))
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
    g,_ = geometry(edits.read_archive(p,h,True),split,folds,False,lambda:None,lambda r:None,True)
    triples = defaultdict(int)
    for r in g:
        triples[r['group'],tuple(r['cell'])] += r['triples']
    rows = [dict(group=g,cell=list(c),counts=[3*n,0,0,0],id=i,law=[[0,0,0]]*3)
            for i,((g,c),n) in enumerate(triples.items())]
    saved = out+'/invented_coefficients.json.gz'
    v = dict(support=False,groups=len({r['group'] for r in rows}),ledger=rows,
             counts=[sum(r['counts'][0] for r in rows),0,0,0])
    base.write(saved,dict(views={x:{m:v for m in outer.MODES} for x in edits.VIEWS}),True)
    sources = {p:h,saved:base.sha(saved)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    result = base.readgz(out+'/producer.json.gz')
    assert result['geometry'] and len(result['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['matching optimum and explicit endpoints','small exhaustive matching oracle',
                         'exact constructive and separating certificates','full invented geometry join and audit']))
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

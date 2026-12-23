"""Test a relaxed exact rate envelope for two independent binary sites."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import floor
from pathlib import Path
import json
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack, kron, vstack

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1799 as prior

outer = prior.outer
base,page,edits,encode = prior.base,prior.page,prior.edits,prior.encode
SOURCE = {prior.ARCHIVE:prior.ARCHIVE_SHA}
RUNTIME,SCALE,ERROR,GUARD,MARGINS = prior.RUNTIME,prior.SCALE,prior.ERROR,prior.GUARD,prior.MARGINS
OUT = 'results/E1816'
REG = 'data/metadata/E1816_registration.json'
PROTOCOL = 'experiments/E1816_BIASED_BINARY_SITE_RATE_ENVELOPE_PROTOCOL.md'
CODE = 'tools/E1816.py'
CORNERS = ((SCALE,0,0),(SCALE//2,SCALE//2,SCALE//4),(SCALE//4,SCALE//2,SCALE//4))
OPTIONS = dict(time_limit=3.,maxiter=2000)


def primal(rows,weights,actual,d):
    arrays = np.asarray([r['law'] for r in rows],dtype=float)[:,:,:d]/SCALE
    w = np.asarray(weights,dtype=float)
    n,k,_ = arrays.shape
    ref = np.sum(arrays[:,0,:]*w[:,None],axis=0)
    delta = ((arrays[:,1:,:]-arrays[:,:1,:])*w[:,None,None]).reshape(-1,d).T
    cap = kron(eye(n,format='csr'),np.ones((1,k-1)),format='csr')
    A = vstack([cap,csr_matrix(delta),csr_matrix(-delta)],format='csr')
    box = prior.target_box(actual,d,True)
    rhs = [1.]*n+[float(h)-b for (_,h),b in zip(box,ref,strict=True)]
    rhs += [b-float(l) for (l,_),b in zip(box,ref,strict=True)]
    fit = linprog(np.zeros(n*(k-1)),A_ub=A,b_ub=rhs,bounds=(0.,1.),method='highs-ds',options=OPTIONS)
    if not fit.success:
        return None
    exact = [F(0)]*3
    points = []
    for row,wt,values in zip(rows,weights,fit.x.reshape(-1,k-1),strict=True):
        left = SCALE
        weights_at_cell = []
        for x in values:
            q = min(left,max(0,floor(float(x)*SCALE)))
            weights_at_cell.append(q)
            left -= q
        full = [left,*weights_at_cell]
        points.append(full)
        assert min(full)>=0 and sum(full)==SCALE
        for j,z in enumerate(zip(*row['law'],strict=True)):
            exact[j] += wt*F(sum(x*y for x,y in zip(full,z,strict=True)),SCALE**2)
    if any(abs(exact[i]-actual[i])+ERROR>MARGINS[i] for i in range(d)):
        return None
    return dict(points=points,rates=list(map(str,exact)))


def separator(rows,weights,actual,d,audit):
    arrays = np.asarray([r['law'] for r in rows],dtype=float)[:,:,:d]/SCALE
    n,k,_ = arrays.shape
    values = arrays.reshape(-1,d)
    supports = -kron(eye(n,format='csr'),np.ones((k,1)),format='csr')
    cols = csr_matrix(np.column_stack([values,-values]))
    A = vstack([hstack([cols,supports],format='csr'),
                csr_matrix([[1.]*(2*d)+[0.]*n])],format='csr')
    box = prior.target_box(actual,d)
    cost = [-float(l) for l,_ in box]+[float(h) for _,h in box]+list(map(float,weights))
    fit = linprog(cost,A_ub=A,b_ub=[0.]*(k*n)+[1.],bounds=[(0.,1.)]*(2*d)+[(-1.,1.)]*n,
                  method='highs-ds',options=OPTIONS)
    if not fit.success:
        return None
    prices = [F(round(SCALE*(x-y)),SCALE) for x,y in zip(fit.x[:d],fit.x[d:2*d],strict=True)]
    target = sum(p*(l if p>=0 else h) for p,(l,h) in zip(prices,box,strict=True))
    limit = ERROR*sum(map(abs,prices))
    for row,w in zip(rows,weights,strict=True):
        candidates = [sum(F(x,SCALE)*p for x,p in zip(z[:d],prices,strict=True)) for z in row['law']]
        bound = sorted(candidates)[-1] if audit else max(candidates)
        assert all(z<=bound for z in candidates)
        limit += w*bound
    gap = target-limit
    if gap<=GUARD:
        return None
    return dict(prices=list(map(str,prices)),target_lower=str(target),model_upper=str(limit),gap=str(gap))


def panel(rows,audit):
    weights,actual = outer.weighted(rows)
    out = dict(actual=list(map(str,actual)))
    match = primal(rows,weights,actual,3)
    if match is not None:
        return out|dict(status='OPEN_ENVELOPE',witness=match)
    bad_pair = separator(rows,weights,actual,2,audit)
    if bad_pair is not None:
        return out|dict(status='PAIR_OBSTRUCTION',separator=bad_pair)
    bad_joint = separator(rows,weights,actual,3,audit)
    if bad_joint is not None:
        pair = primal(rows,weights,actual,2)
        return out|dict(status='DOUBLE_EDIT_OBSTRUCTION' if pair is not None else 'JOINT_OBSTRUCTION',
                        separator=bad_joint,pair_witness=pair)
    return out|dict(status='INDETERMINATE')


def evaluate(record,audit,budget,checkpoint,owned):
    if not owned:
        assert record['outcome']=='UNRESOLVED_DOUBLE_EDIT_CAPACITY'
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,s in q.items():
            rows = [r|dict(law=[r['law'][0],*CORNERS]) for r in s['ledger']]
            assert s['counts']==[sum(r['counts'][i] for r in rows) for i in range(4)]
            groups = sorted({r['group'] for r in rows})
            assert len(groups)==s['groups']
            panels = {}
            if s['support']:
                for g in (None,*groups):
                    budget()
                    panels[g or 'FULL'] = panel([r for r in rows if r['group']!=g],audit)
            views[v][m] = dict(support=s['support'],groups=len(groups),counts=s['counts'],panels=panels,ledger=rows)
            checkpoint(dict(view=v,mode=m,panels=len(panels)))
    all_views = [z for q in views.values() for z in q.values()]
    outcomes = {r['status'] for z in all_views for r in z['panels'].values()}
    out = 'UNASSESSABLE_BIASED_BINARY_ENVELOPE'
    if all(z['support'] for z in all_views):
        out = 'MIXED_BIASED_BINARY_ENVELOPE'
        if outcomes=={'OPEN_ENVELOPE'}:
            out = 'BIASED_BINARY_ENVELOPE_OPEN_ALL'
        elif outcomes and all(s.endswith('_OBSTRUCTION') for s in outcomes):
            out = 'BIASED_BINARY_ENVELOPE_OBSTRUCTED_ALL'
    return dict(outcome=out,decision=dict(status=out),views=views)


def verify_bias(u,v):
    distribution = {(i,j):a*b for i,a in enumerate((u,1-u)) for j,b in enumerate((v,1-v))}
    def near(a,b):
        return sum(x!=y for x,y in zip(a,b,strict=True))==1
    q = distribution
    exact = sum(x*x for x in q.values())
    edit = sum(x*y for (a,x),(b,y) in product(q.items(),repeat=2) if near(a,b))
    double = sum(x*y*z for (a,x),(b,y),(c,z) in product(q.items(),repeat=3) if near(a,b) and near(a,c))
    a,b = u*u+(1-u)**2,v*v+(1-v)**2
    assert (exact,edit,double)==(a*b,a+b-2*a*b,edit/2)
    i,j = 2*a-1,2*b-1
    mass = [i*j,i*(1-j)+j*(1-i),(1-i)*(1-j)]
    assert min(mass)>=0 and sum(mass)==1
    assert [sum(m*F(x,SCALE) for m,x in zip(mass,z,strict=True)) for z in zip(*CORNERS,strict=True)]==[
        exact,edit,double]


def fixture():
    base = [100000000,200000000,50000000]
    def group_set(counts):
        rows = [dict(group=f'G{i:02}',counts=counts,law=[base,base,base]) for i in range(36)]
        return dict(support=True,groups=len(rows),counts=[n*len(rows) for n in counts],ledger=rows)
    return dict(views={
        'ZL_EVA':{'EVA':group_set([1000,1200,600,150]),'STA1':group_set([1000,20,1800,100])},
        'IT_EVA':{'EVA':group_set([1000,700,800,20]),'STA1':group_set([1000,1200,600,150])}})


def qualify():
    weights = (F(0),F(1,10),F(1,3),F(1,2),F(2,3),F(4,5),F(1))
    for a,b in product(weights,repeat=2):
        verify_bias(a,b)
    r = fixture()
    for v,m,expected in (('ZL_EVA','EVA','OPEN_ENVELOPE'),('ZL_EVA','STA1','PAIR_OBSTRUCTION'),
                         ('IT_EVA','EVA','DOUBLE_EDIT_OBSTRUCTION')):
        row = r['views'][v][m]['ledger'][0]
        for audit in (False,True):
            assert panel([row|dict(law=[row['law'][0],*CORNERS])],audit)['status']==expected


def run_once(path,digest,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            record = json.loads(edits.archive.read_once(path,digest,cap=16*1024**2))
            result = evaluate(record,audit,budget,checkpoint,owned)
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
    path = out+'/invented.json.gz'
    base.write(path,fixture(),True)
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['views'])==2 and r['outcome']=='MIXED_BIASED_BINARY_ENVELOPE'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
         checks=['49 arbitrary rational bias pair and triple laws','exact corner envelope identity',
                 'constructible, pair-excluded and double-excluded controls','full invented audit']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()

"""Certify bounds on double edits at matched three-line pair rates."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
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
from tools import E1797 as triple, E1777 as fixed

base,page,edits,aligned,encode = triple.base,triple.page,triple.edits,triple.aligned,triple.encode
matched,aligned_scope,bound,units = triple.matched,triple.aligned_scope,triple.bound,triple.units
SOURCE,MODES = triple.SOURCE,triple.MODES
OUT = 'results/E1798'
REG = 'data/metadata/E1798_registration.json'
PROTOCOL = 'experiments/E1798_MATCHED_DOUBLE_EDIT_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1798.py'
RUNTIME = 'data/metadata/E1798_runtime.json'
SCALE = 10**9
ERROR = F(1,2*SCALE)
MATCH = F(5,1000)
MATCH_BUFFER = F(1,10**7)
MARGIN = F(1,1000)
GUARD = F(1,10**9)


def components(kernel,adjacency,audit):
    p,q = kernel['p'],kernel['q']
    s,r,_,equal_link,edit_link,_ = kernel['moments']
    N = {w:set(adjacency.get(w,()))&p.keys() for w in p}
    degree = {w:sum(p[x] for x in z) for w,z in N.items()}
    assert sum(p[w]*d for w,d in degree.items())==r
    base_double = sum(p[w]*d*d for w,d in degree.items())
    if audit:
        linked = sum(x*(int(b in N[a])*degree[a]+int(a in N[b])*degree[b]
                     +sum(p[w] for w in N[a] if w in N[b])) for (a,b),x in q.items())/3
        assert sum(x for (a,b),x in q.items() if a==b)==equal_link
        assert sum(x for (a,b),x in q.items() if b in N[a])==edit_link
    else:
        linked = sum(x*((degree[a]+degree[b])*(b in N[a])+sum(p[w] for w in N[a]&N[b]))
                     for (a,b),x in q.items())/3
    out = ((s,r,base_double),
           ((1+2*s)/3,2*r/3,r/3),
           ((equal_link+2*s)/3,(edit_link+2*r)/3,linked))
    assert all(0<=z<=1 for row in out for z in row)
    return out


def quantize(values):
    return [[round(x*SCALE) for x in z] for z in values]


def project_counts(pages,identity,adjacency,stock,audit,budget):
    near = triple.collect(pages,identity,adjacency,audit,budget)
    exact = triple.collect(pages,identity,{w:[w] for w in stock},audit,budget)
    assert near.keys()==exact.keys()
    out = {}
    for g,z in near.items():
        assert z.keys()==exact[g].keys()
        result = defaultdict(lambda:(0,0,0,0))
        for key,(n,h,w) in z.items():
            m,e,_ = exact[g][key]
            assert n==m and h+e<=2*n
            result[key[0]] = triple.add(result[key[0]],(n,e,h,w))
        out[g] = dict(sorted(result.items()))
    return out


def weighted(rows):
    by_group = defaultdict(int)
    for r in rows:
        by_group[r['group']] += r['counts'][0]
    weights,actual = [],[F(0)]*3
    for r in rows:
        n,h,e,w = r['counts']
        q = F(n,len(by_group)*by_group[r['group']])
        weights.append(q)
        actual = [x+q*y for x,y in zip(actual,(F(h,2*n),F(e,2*n),F(w,n)),strict=True)]
    assert sum(weights)==1
    return weights,actual


def match_box(actual,margin):
    return [(max(F(0),p-margin),min(F(1),p+margin)) for p in actual[:2]]


def nominate(rows,weights,actual,direction):
    # Floating optimization proposes witnesses and prices. All decisions below
    # use exact rational verification, including the coefficient rounding bound.
    values = np.array([r['law'] for r in rows],dtype=float)/SCALE
    w = np.array(weights,dtype=float)
    baseline = np.sum(values[:,0,:]*w[:,None],axis=0)
    delta = ((values[:,1:,:]-values[:,:1,:])*w[:,None,None]).reshape(-1,3)
    a,b = delta[:,:2].T
    cap = kron(eye(len(rows),format='csr'),np.array([[1.,1.]]),format='csr')
    constraints = vstack([cap,csr_matrix(np.array([a,-a,b,-b]))],format='csr')
    (sl,su),(rl,ru) = match_box(actual,MATCH-MATCH_BUFFER)
    rhs = [1.]*len(rows)+[float(su)-baseline[0],baseline[0]-float(sl),
                          float(ru)-baseline[1],baseline[1]-float(rl)]
    fit = linprog(-direction*delta[:,2],A_ub=constraints,b_ub=rhs,bounds=(0.,1.),
                  method='highs-ds',options={'time_limit':3.,'maxiter':2000})
    if not fit.success:
        return None,(F(0),F(0))
    points = {}
    for r,(x,y) in zip(rows,fit.x.reshape(-1,2),strict=True):
        u = min(SCALE,max(0,floor(float(x)*SCALE)))
        v = min(SCALE-u,max(0,floor(float(y)*SCALE)))
        points[r['id']] = [u,v]
    prices = fit.ineqlin.marginals[-4:]
    p = (F(round(SCALE*(-prices[0]+prices[1])),SCALE),
         F(round(SCALE*(-prices[2]+prices[3])),SCALE))
    return points,p


def certify_points(rows,weights,actual,points):
    if points is None:
        return None
    value = [F(0)]*3
    for row,w in zip(rows,weights,strict=True):
        a,b = points[row['id']]
        mix = (SCALE-a-b,a,b)
        assert min(mix)>=0
        v = [F(sum(q*x for q,x in zip(mix,z,strict=True)),SCALE**2)
             for z in zip(*row['law'],strict=True)]
        value = [p+w*q for p,q in zip(value,v,strict=True)]
    if any(abs(x-y)+ERROR>MATCH for x,y in zip(value[:2],actual[:2],strict=True)):
        return None
    return dict(values=[str(x) for x in value],points=[points[r['id']] for r in rows])


def dual(rows,weights,actual,prices,direction,audit):
    box = match_box(actual,MATCH)
    total = sum(l*(b if l>=0 else a) for l,(a,b) in zip(prices,box,strict=True))
    for row,w in zip(rows,weights,strict=True):
        vertices = [F(direction*z-prices[0]*x-prices[1]*y,SCALE) for x,y,z in row['law']]
        if audit:
            best = sorted(vertices)[-1]
            assert all(v<=best for v in vertices)
        else:
            best = max(vertices)
        total += w*best
    rounding = ERROR*(1+sum(map(abs,prices)))
    return total+rounding


def summarize(cells,audit,budget):
    rows = [r|dict(id=i) for i,r in enumerate(cells)]
    counts = [sum(r['counts'][i] for r in rows) for i in range(4)]
    groups = sorted({r['group'] for r in rows})
    support = len(groups)>=20 and counts[0]>=10000 and min(counts[1:3])>=100 and counts[3]>=25
    out = dict(counts=counts,groups=len(groups),support=support,ledger=rows)
    if not support:
        return out
    weights,actual = weighted(rows)
    u,upper_prices = nominate(rows,weights,actual,1)
    l,lower_prices = nominate(rows,weights,actual,-1)
    panels = {}
    for name in (None,*groups):
        budget()
        selected = [r for r in rows if r['group']!=name]
        w,p = weighted(selected)
        witness = certify_points(selected,w,p,u) or certify_points(selected,w,p,l)
        if witness is None:
            q,_ = nominate(selected,w,p,0)
            witness = certify_points(selected,w,p,q)
        upper = min(F(1),dual(selected,w,p,upper_prices,1,audit))
        lower = max(F(0),-dual(selected,w,p,lower_prices,-1,audit))
        gap = max(p[2]-upper,lower-p[2])
        status = 'PAIR_WITNESS_MISSING'
        if witness is not None:
            assert lower<=upper
            status = 'OUTER_BOUND_OPEN'
            if p[2]-upper>MARGIN+GUARD:
                status = 'DOUBLE_EDIT_EXCESS'
            elif lower-p[2]>MARGIN+GUARD:
                status = 'DOUBLE_EDIT_DEFICIT'
        panels[name or 'FULL'] = dict(actual=list(map(str,p)),range=list(map(str,(lower,upper))),
                                       gap=str(gap),status=status,pair_witness=witness)
    return out|dict(panels=panels,upper_prices=list(map(str,upper_prices)),
                    lower_prices=list(map(str,lower_prices)))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},source_policy_counts=policy,alignment=lineage)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    cell_rows = {v:{m:[] for m in MODES} for v in rows}
    fits = {}
    for k in sorted({r['fold'] for rs in rows.values() for r in rs}):
        budget()
        training = {v:[r for r in rs if r['fold']!=k] for v,rs in rows.items()}
        held = {v:[r for r in rs if r['fold']==k] for v,rs in rows.items()}
        models = {}
        for v,z in training.items():
            assert not ({r['group'] for r in z}&{r['group'] for r in held[v]})
            models[v],_ = matched.prior.fit(z,audit,budget)
        stock = set.intersection(*(r['stock'] for r in models.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        fits[str(k)] = {}
        for v,rs in rows.items():
            forms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(forms,audit,budget)
            p = units.learned.marginal(models[v],stock,audit)
            pages,identity = triple.prior.projection(held[v],sites[v],stock)
            fits[str(k)][v] = {}
            for m,edges in zip(MODES,(eva,sta),strict=True):
                adjacency = units.prior.neighbors(edges)
                observations = project_counts(pages,identity,adjacency,stock,audit,budget)
                laws,keys = {},{}
                for c,probabilities in sorted(p.items()):
                    budget()
                    kernel = fixed.kernel(probabilities,edges,audit)
                    laws[c] = quantize(components(kernel,adjacency,audit))
                    keys[str(c)] = kernel['sha']
                for g,z in observations.items():
                    for c,count in z.items():
                        cell_rows[v][m].append(dict(group=g,cell=list(c),counts=list(count),law=laws[c]))
                fits[str(k)][v][m] = dict(kernels=keys,edges=len(edges),
                                          zero_distance=len(collisions) if m=='STA1' else 0)
        checkpoint(dict(fold=k,stock=len(stock)))
    views = {v:{m:summarize(z,audit,budget) for m,z in q.items()} for v,q in cell_rows.items()}
    panels = [r for v in views.values() for r in v.values()]
    for m in MODES:
        assert len({tuple(z[m]['counts']) for z in views.values()})==1
    status = 'UNASSESSABLE_DOUBLE_EDIT_CAPACITY'
    if all(r['support'] for r in panels):
        outcomes = {z['status'] for r in panels for z in r['panels'].values()}
        status = 'UNRESOLVED_DOUBLE_EDIT_CAPACITY'
        if len(outcomes)==1:
            status = {'DOUBLE_EDIT_EXCESS':'ROBUST_DOUBLE_EDIT_EXCESS',
                      'DOUBLE_EDIT_DEFICIT':'ROBUST_DOUBLE_EDIT_DEFICIT',
                      'OUTER_BOUND_OPEN':'DOUBLE_EDIT_OUTER_BOUND_OPEN',
                      'PAIR_WITNESS_MISSING':'PAIR_WITNESS_UNASSESSABLE'}[outcomes.pop()]
    return dict(outcome=status,decision=dict(status=status),views=views,fits=fits,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    k = fixed.kernel({'a':.5,'b':.5},{('a','b')},True)
    adjacency = {'a':['b'],'b':['a']}
    a,b = [components(k,adjacency,q) for q in (False,True)]
    assert a==b==((F(1,2),F(1,2),F(1,4)),(F(2,3),F(1,3),F(1,6)),(F(1,3),F(2,3),F(1,3)))
    row = dict(group='toy',id=0,counts=[10000,10000,10000,4000],law=quantize(a))
    rows = [row]
    w,p = weighted(rows)
    x,price = nominate(rows,w,p,1)
    assert certify_points(rows,w,p,x) is not None
    assert dual(rows,w,p,price,1,False)==dual(rows,w,p,price,1,True)
    assert F(25249,100000)<dual(rows,w,p,price,1,False)<F(25251,100000)
    x,price = nominate(rows,w,p,-1)
    assert certify_points(rows,w,p,x) is not None
    assert F(24749,100000)<-dual(rows,w,p,price,-1,False)<F(24751,100000)
    triangle = {('a','b'),('a','c'),('b','c')}
    linked = fixed.kernel(dict.fromkeys('abc',1/3),triangle,True)
    connected = {'a':['b','c'],'b':['a','c'],'c':['a','b']}
    law = quantize(components(linked,connected,True))
    # A mixture of all-equal and all-distinct triples gives the same pair
    # rates as independent words, but two relatives co-occur more often.
    groups = [dict(group=f'G{i}',counts=[15000,10000,20000,10000],law=law) for i in range(20)]
    for audit in (False,True):
        panel = summarize(groups,audit,lambda:None)
        assert len(panel['panels'])==21
        assert {x['status'] for x in panel['panels'].values()}=={'DOUBLE_EDIT_EXCESS'}
    triple.qualify()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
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
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    z = base.readgz(out+'/producer.json.gz')
    assert len(z['fits'])==5 and len(z['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['three conditional laws','matched pair witness','exact rounded dual limits',
                         'all-deletion capacity on a feasible invented rival','independent projected counts',
                         'full invented archive audit']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

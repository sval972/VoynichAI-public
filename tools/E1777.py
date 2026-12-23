"""Forecast aligned cross-line word pairs with learned exact and edit link weights."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1776 as capacity

prior = capacity.prior
base,page,edits,aligned,encode = capacity.base,capacity.page,capacity.edits,capacity.aligned,capacity.encode
matched,aligned_scope,bound,learned,relaxed = capacity.matched,capacity.aligned_scope,capacity.bound,capacity.learned,capacity.relaxed
SOURCE = capacity.SOURCE
OUT = 'results/E1777'
REG = 'data/metadata/E1777_registration.json'
PROTOCOL = 'experiments/E1777_HELD_EXACT_EDIT_LINK_FORECAST_PROTOCOL.md'
CODE = 'tools/E1777.py'
MODES = ('IID','EXACT','EDIT','MIX')
CAP = F(1,2)
MARGINS = (prior.PAIR_MARGIN,prior.EDIT_MARGIN,relaxed.TRIPLE_MARGIN)


def kernel(law,edges,audit):
    weights = {w:max(1,round(p*relaxed.SCALE)) for w,p in law.items()}
    total = sum(weights.values())
    mass,cert = capacity.edit_transport(weights,edges,False)
    lookup = {edits.word_hash(w):w for w in weights}
    assert len(lookup)==len(weights)
    joint = Counter()
    for a,b,x in cert['flow']:
        joint[lookup[a],lookup[b]] += x
        joint[lookup[b],lookup[a]] += x
    out = Counter()
    for (a,_),x in joint.items():
        out[a] += x
    for w,x in weights.items():
        q = 2*x-out[w]
        assert q>=0
        if q:
            joint[w,w] = q
    if audit:
        row,col = Counter(),Counter()
        for (a,b),x in joint.items():
            row[a] += x
            col[b] += x
            assert joint[b,a]==x
        assert row==col==Counter({w:2*x for w,x in weights.items()})
    p = {w:F(x,total) for w,x in weights.items()}
    q = {key:F(x,2*total) for key,x in joint.items()}
    diag = sum(q.get((w,w),0) for w in p)
    assert sum(q.values())==1 and diag+mass==1
    p2,p3 = (sum(x**j for x in p.values()) for j in (2,3))
    e = sum(2*p.get(a,0)*p.get(b,0) for a,b in edges)
    diag3 = sum(p[w]*q.get((w,w),0) for w in p)
    moments = (p2,e,p3,diag,mass,diag3)
    return dict(p=p,q=q,moments=moments,sha=sha256(encode(cert)).hexdigest())


def prepare(rows,exclusions,audit,budget):
    fits,identity = {},{}
    for v,rs in rows.items():
        build = [r for r in rs if r['fold'] not in exclusions]
        assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold'] in exclusions})
        fits[v],_ = matched.prior.fit(build,audit,budget)
        identity[v] = sha256(encode(sorted({r['group'] for r in build}))).hexdigest()
    stock = set.intersection(*(x['stock'] for x in fits.values()))
    edges = edits.model.edges({w:w for w in stock},audit,budget)
    adjacency = prior.neighbors(edges)
    laws = {}
    for v,f in fits.items():
        laws[v] = {}
        for c,p in learned.marginal(f,stock,audit).items():
            budget()
            laws[v][c] = kernel(p,edges,audit)
    return stock,adjacency,laws,dict(fitting_groups=identity,
            kernels={v:{str(c):r['sha'] for c,r in z.items()} for v,z in laws.items()})


def cell(rows, law, adjacency, weights, audit):
    n,h,e,m = prior.exact_edit_counts(rows,adjacency,audit)
    if not n:
        return None
    _,_,t,u = learned.previous.count_lines(rows,audit)
    p2,ed,p3,diag,mass,diag3 = law['moments']
    factor = F(m,n)
    effects = ((factor*(1-p2),-factor*ed,3*factor*(p2-p3) if t else F(0)),
               (factor*(diag-p2),factor*(mass-ed),3*factor*(diag3-p3) if t else F(0)))
    output = dict(counts=(n,h,e,t,u),base=(p2,ed,p3),effects=effects)
    if weights is None:
        return output
    total_slots = sum(r.total() for r in rows)
    rounds = total_slots-1 if total_slots%2==0 else total_slots
    assert all(factor*sum(w)*rounds<=1 for w in weights.values())
    p,q = law['p'],law['q']
    word_pairs = Counter()
    for a,b in combinations(rows,2):
        for (x,c),(y,d) in product(a.items(),b.items()):
            word_pairs[tuple(sorted((x,y)))] += c*d
    assert word_pairs.total()==n
    gains = [[] for _ in MODES]
    predicted = []
    for tx,te in (weights[m] for m in MODES):
        predicted.append(tuple(z+tx*a+te*b for z,a,b in zip(output['base'],*effects,strict=True)))
    assert all(all(0<=x<=1 for x in r) for r in predicted)
    local = [[factor*v for v in weights[mode]] for mode in MODES]
    for (a,b),count in sorted(word_pairs.items()):
        fresh = p[a]*p[b]
        x = p[a] if a==b else F(0)
        y = q.get((a,b),F(0))
        for j,(copy,edit) in enumerate(local):
            if audit:
                gain = ((1-copy-edit)*fresh+copy*x+edit*y)/fresh
            else:
                gain = 1+copy*(x/fresh-1)+edit*(y/fresh-1)
            assert gain>0
            gains[j].append(count*log2(float(gain)))
    return output | dict(score=[fsum(x) for x in gains],predicted=predicted)


def project(rows,sites,stock,laws,adjacency,weights,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,w = (r[k] for k in ('page','group','locus','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    groups = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            q = cell([z[c] for z in lines.values() if c in z],laws[c],adjacency,weights,audit)
            if q:
                groups[identity[p]].append(q)
    return dict(sorted(groups.items()))


def combine(groups,scored):
    out = {}
    for g,rows in groups.items():
        n,h,e,t,u = [sum(r['counts'][j] for r in rows) for j in range(5)]
        denominators = (n,n,t)
        observed = (F(h,n),F(e,n),F(u,t) if t else None)
        base = tuple(sum(r['counts'][0 if i<2 else 3]*r['base'][i] for r in rows)/d if d else None
                     for i,d in enumerate(denominators))
        effects = [tuple(sum(r['counts'][0 if i<2 else 3]*r['effects'][k][i] for r in rows)/d if d else None
                         for i,d in enumerate(denominators)) for k in (0,1)]
        result = dict(counts=(n,h,e,t,u),observed=observed,base=base,effects=effects)
        if scored:
            result['score'] = [fsum(r['score'][j] for r in rows) for j in range(len(MODES))]
            result['predicted'] = [tuple(sum(r['counts'][0 if i<2 else 3]*r['predicted'][j][i] for r in rows)/d
                                        if d else None for i,d in enumerate(denominators)) for j in range(len(MODES))]
        out[g] = result
    return out


def fit_strength(target,x,y):
    zero = F(0)
    def dot(a,b):
        return sum(u*v for u,v in zip(a,b,strict=True))
    def along(t,d):
        return min(CAP,max(zero,dot(t,d)/dot(d,d))) if any(d) else zero
    a,b = along(target,x),along(target,y)
    edge = tuple(u-v for u,v in zip(x,y,strict=True))
    c = along(tuple(t-CAP*v for t,v in zip(target,y,strict=True)),edge)
    candidates = {(a,zero),(zero,b),(c,CAP-c)}
    det = x[0]*y[1]-x[1]*y[0]
    if det:
        u = (target[0]*y[1]-target[1]*y[0])/det
        v = (x[0]*target[1]-x[1]*target[0])/det
        if u>=0 and v>=0 and u+v<=CAP:
            candidates.add((u,v))
    def loss(s):
        return sum((t-s[0]*u-s[1]*v)**2 for t,u,v in zip(target,x,y,strict=True))
    fit = min(candidates,key=lambda s:(loss(s),s))
    models = dict(IID=(zero,zero),EXACT=(a,zero),EDIT=(zero,b),MIX=fit)
    for m,(u,v) in models.items():
        if m=='IID':
            continue
        residual = tuple(t-u*dx-v*dy for t,dx,dy in zip(target,x,y,strict=True))
        gradients = (-dot(residual,x),-dot(residual,y))
        vertices = ((0,0),(CAP,0),(0,CAP)) if m=='MIX' else ((0,0),(CAP,0)) if m=='EXACT' else ((0,0),(0,CAP))
        assert all(gradients[0]*(q-u)+gradients[1]*(r-v)>=0 for q,r in vertices)
    return models


def weight_fit(pseudo):
    counts = {v:[len(z),*[sum(r['counts'][j] for r in z.values()) for j in (0,1,2)]] for v,z in pseudo.items()}
    supported = all(g>=20 and n>=10000 and h>=100 and e>=100 for g,n,h,e in counts.values())
    if not supported:
        return {m:(F(0),F(0)) for m in MODES},dict(support=False,counts=counts)
    def avg(fn):
        return sum(sum(fn(r) for r in z.values())/len(z) for z in pseudo.values())/len(pseudo)
    target = tuple(avg(lambda r:r['observed'][j]-r['base'][j])/MARGINS[j] for j in range(2))
    x,y = [tuple(avg(lambda r:r['effects'][k][j])/MARGINS[j] for j in range(2)) for k in (0,1)]
    exact = fit_strength(target,x,y)
    models = {m:tuple(F(int(q*relaxed.SCALE),relaxed.SCALE) for q in z) for m,z in exact.items()}
    return models,dict(support=True,counts=counts,target=list(map(str,target)),
                        coefficients=[list(map(str,q)) for q in (x,y)],
                        exact_minimizers={m:list(map(str,q)) for m,q in exact.items()})


def rate_summary(groups, model_index, event):
    diffs = [r['observed'][event]-r['predicted'][model_index][event] for r in groups.values()
             if r['observed'][event] is not None]
    n = len(diffs)
    if n<2:
        return dict(passes=False)
    total = sum(diffs)
    full = total/n
    deleted = [(total-q)/(n-1) for q in diffs]
    return dict(gap=str(full),deletions=list(map(str,(min(deleted),max(deleted)))),
                passes=max(abs(x) for x in (full,*deleted))<=MARGINS[event],groups=n)


def summarize(groups, seed, audit):
    counts = [sum(r['counts'][j] for r in groups.values()) for j in range(5)]
    n,h,e,t,u = counts
    support = len(groups)>=20 and n>=10000 and h>=100 and e>=100
    triple_support = sum(r['counts'][3]>0 for r in groups.values())>=20 and t>=10000 and u>=25
    out = dict(groups=len(groups),counts=counts,support=support,triple_support=triple_support)
    if not support:
        return out
    boot = base.reference_bootstrap if audit else base.bootstrap
    forecasts,rates = {},{}
    for i,a in enumerate(MODES):
        for j,b in enumerate(MODES):
            if i==j:
                continue
            values = [dict(group=g,glyphs=r['counts'][0],gain_bits=r['score'][i]-r['score'][j])
                      for g,r in groups.items()]
            forecasts[a+'-'+b] = boot(values,seed)['summary']
        rates[a] = {event:rate_summary(groups,i,k) for k,event in enumerate(('EXACT','EDIT','TRIPLE'))}
    ledger = {g:dict(counts=r['counts'],score=r['score'],
        observed=[None if x is None else str(x) for x in r['observed']],
        predicted=[[None if x is None else str(x) for x in q] for q in r['predicted']]) for g,r in groups.items()}
    return out | dict(contrasts=forecasts,rates=rates,ledger=ledger)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    queries = {k:{v:[r for r in rs if r['fold']==k] for v,rs in rows.items()} for k in fold_numbers}
    pseudo = {k:{v:{} for v in rows} for k in fold_numbers}
    nested = {}
    for a,b in combinations(fold_numbers,2):
        stock,adjacency,laws,receipt = prepare(rows,{a,b},audit,budget)
        nested[f'{a},{b}'] = receipt
        for outer,target in ((a,b),(b,a)):
            for v,rs in queries[target].items():
                q = combine(project(rs,sites[v],stock,laws[v],adjacency,None,audit,budget),False)
                assert not pseudo[outer][v].keys()&q.keys()
                pseudo[outer][v].update(q)
        checkpoint(dict(exclusions=[a,b],kernel_fits=2))
    held = {v:{} for v in rows}
    parameters = {}
    for outer in fold_numbers:
        weights,fit = weight_fit(pseudo[outer])
        stock,adjacency,laws,receipt = prepare(rows,{outer},audit,budget)
        parameters[str(outer)] = fit | dict(fit_receipt=receipt,
                                           weights={m:list(map(str,z)) for m,z in weights.items()})
        signatures = []
        for v,rs in queries[outer].items():
            q = combine(project(rs,sites[v],stock,laws[v],adjacency,weights,audit,budget),True)
            assert not held[v].keys()&q.keys()
            held[v].update(q)
            signatures.append({g:r['counts'] for g,r in q.items()})
        assert signatures[0]==signatures[1]
        checkpoint(dict(outer=outer,qualified=fit['support']))
    views = {v:summarize(q,1777000+i,audit) for i,(v,q) in enumerate(held.items())}
    supported = sum(p['support'] for p in parameters.values())>=4 and all(z['support'] for z in views.values())
    winners,calibrated = [],[]
    if supported:
        winners = [a for a in MODES if all(z['contrasts'][a+'-'+b]['mean']>.005 and
                                          z['contrasts'][a+'-'+b]['low']>1e-10
                                          for z in views.values() for b in MODES if a!=b)]
        calibrated = [m for m in MODES if all(z['triple_support'] and all(r['passes'] for r in z['rates'][m].values())
                                             for z in views.values())]
    outcome = winners[0]+'_ADVANTAGE' if winners else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    return dict(outcome=outcome,decision=dict(status=outcome,calibrated=calibrated),views=views,
                nested=nested,parameters=parameters,alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),
                source_policy_counts=policy)


def qualify():
    capacity.qualify()
    p = {'aa':.25,'ab':.5,'bb':.25}
    edges = {('aa','ab'),('ab','bb')}
    law = kernel(p,edges,True)
    assert law==kernel(p,edges,False) and law['moments'][4]==1 and law['moments'][3]==0
    fit = fit_strength((F(1,5),F(1,10)),(F(1),F(0)),(F(0),F(1)))
    assert fit['MIX']==(F(1,5),F(1,10))
    fit = fit_strength((F(1),F(1)),(F(1),F(0)),(F(0),F(1)))
    assert fit['MIX']==(F(1,4),F(1,4))
    rates = {m:(F(0),F(0)) for m in MODES}
    rates['MIX'] = (F(1,5),F(3,10))
    x = [Counter(aa=1,ab=2),Counter(aa=1,bb=1),Counter(ab=1,bb=1)]
    a,b = [cell(x,law,prior.neighbors(edges),rates,audit) for audit in (False,True)]
    assert a==b and a['counts'][3]==12
    alpha,beta = [v*F(3,a['counts'][0]) for v in rates['MIX']]
    for w in p:
        q = sum((1-alpha-beta)*law['p'][v]+alpha*(v==w)+
                beta*law['q'].get((w,v),0)/law['p'][w] for v in p)
        assert q==1
    expected = F(0)
    for w in p:
        z = law['p'][w]
        expected += (1-3*alpha-3*beta)*z**3+3*alpha*z*z+3*beta*law['q'].get((w,w),0)*z
    assert expected==a['predicted'][3][2]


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
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(v['support'] and v['triple_support'] for v in r['views'].values())
    assert len(r['nested'])==10 and sum(x['support'] for x in r['parameters'].values())>=4
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['normalized sparse edit and exact link laws','exact convex weight solution and stationarity','direct complete pair and triple formulas','full invented nested alignment and forecast audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

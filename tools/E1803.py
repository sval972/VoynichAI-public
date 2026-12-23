"""Compare held leaf-category forecasts after fitting only pair relations."""
from collections import defaultdict
from fractions import Fraction as F
from math import fsum, log2
from pathlib import Path
from hashlib import sha256
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1802 as wedges, E1800 as scaffold, E1751 as optimizer

geometry,outer,triple = wedges.geometry,wedges.outer,wedges.triple
base,page,edits,aligned,encode = wedges.base,wedges.page,wedges.edits,wedges.aligned,wedges.encode
matched,aligned_scope,bound,units = wedges.matched,wedges.aligned_scope,wedges.bound,wedges.units
SOURCE,RUNTIME,MODES = wedges.SOURCE,wedges.RUNTIME,wedges.MODES
OUT = 'results/E1803'
REG = 'data/metadata/E1803_registration.json'
PROTOCOL = 'experiments/E1803_HELD_LEAF_CATEGORY_PROTOCOL.md'
CODE = 'tools/E1803.py'
MODELS = ('INDEPENDENT','STATIC','DISJOINT')
TOLERANCES = (.005,.005,.001,.001)
SCORE_MARGIN = .001


def probability_vector(exact,edit,double,equal,open_rate):
    p = (exact,edit,1-exact-edit,1-double,equal,double-equal-open_rate,open_rate)
    assert min(p)>=0 and sum(p[:3])==sum(p[3:])==1
    return p


def dynamic_components(kernel,links,audit):
    stats = outer.components(kernel,links,audit)
    p,q = kernel['p'],kernel['q']
    neighbors = {w:set(links.get(w,()))&p.keys() for w in p}
    degree = {w:sum(p[z] for z in v) for w,v in neighbors.items()}
    o0,oe = wedges.rates(kernel,links,audit)
    c0 = sum(p[w]*sum(p[z]*p[z] for z in n) for w,n in neighbors.items())
    ce = F(0)
    for (a,b),weight in q.items():
        if a==b:
            ce += weight*degree[a]/3
        else:
            assert b in neighbors[a]
            ce += weight*(p[a]+p[b])/3
    equal = (c0,stats[1][2],ce)
    return [probability_vector(*x,y,z) for x,y,z in zip(stats,equal,(o0,F(0),oe),strict=True)]


def static_components(p,forms,independent,audit):
    buckets = defaultdict(list)
    keys = {w:scaffold.signatures(forms[w]) for w in sorted(p)}
    for w,z in keys.items():
        for k in z:
            buckets[k].append(w)
    active = {k:z for k,z in sorted(buckets.items()) if len(z)>1}
    degree = {w:sum(k in active for k in z) for w,z in keys.items()}
    single_mass = sum(p[w] for w,n in degree.items() if not n)
    assert sum(p.values())==1
    # Accumulate positive category masses without expanding unrelated state denominators.
    s,e,c,t = [float(single_mass)],[],[],[]
    total = single_mass
    for words in active.values():
        masses = [p[u]/degree[u] for u in words]
        mass = sum(masses)
        total += mass
        q = [x/mass for x in masses]
        pair = sum(x*x for x in q)
        cube = sum(x*x*x for x in q)
        double = 1-2*pair+cube
        equal = pair-cube
        if audit:
            assert double==sum(x*(1-x)**2 for x in q)
            assert equal==sum(x*x*(1-x) for x in q)
        for z,val in zip((s,e,c,t),(pair,1-pair,equal,double-equal),strict=True):
            z.append(float(mass*val))
    assert total==1
    exact,edit,equal,near = map(fsum,(s,e,c,t))
    exact_state = [1.,0.,0.,1.,0.,0.,0.]
    family = [exact,edit,0.,1-equal-near,equal,near,0.]
    assert abs(sum(family[:3])-1)<1e-12 and abs(sum(family[3:])-1)<1e-12
    return np.array([list(map(float,independent)),exact_state,family])


def cases(rows,sites,stock,links,laws,with_topology,audit,budget):
    pages,identity = triple.prior.projection(rows,sites,stock)
    out = []
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            inv = [z[c] for z in lines.values() if c in z]
            if len(inv)<3:
                continue
            if with_topology:
                n,h,w,e,t,o = wedges.cell_counts(inv,links,audit)
                topology = (n-w,e,t,o)
            else:
                ns = triple.counts_by_center(inv,links,audit)
                n,h,_ = (sum(z[j] for z in ns.values()) for j in range(3))
                topology = None
            identity_links = {word:(word,) for word in set().union(*(r.keys() for r in inv))}
            exact = triple.counts_by_center(inv,identity_links,audit)
            h0 = sum(r[1] for r in exact.values())
            count = (h0,h,2*n-h0-h)
            assert n>0 and min(count)>=0
            t,m,_ = geometry.matching(tuple(r.total() for r in inv),audit)
            assert n==3*t
            static,dynamic = laws[c]
            cap = m/t
            matrix = dynamic[0]+cap*(dynamic-dynamic[0])
            out.append((identity[p],count,topology,static,matrix))
    return out


def fit(cases,audit):
    groups = defaultdict(int)
    for g,pair,*_ in cases:
        groups[g] += sum(pair)
    qualified = len(groups)>=20 and sum(groups.values())>=10000
    if not qualified:
        return None,dict(qualified=False,groups=len(groups),pairs=sum(groups.values()))
    weights,features = [],[[],[]]
    for g,pair,_,static,dynamic in cases:
        for i,n in enumerate(pair):
            if n:
                assert static[0,i]>0 and static[0,i]==dynamic[0,i]
                weights.append(n/(len(groups)*groups[g]))
                features[0].append(static[1:,i]/static[0,i]-1)
                features[1].append(dynamic[1:,i]/dynamic[0,i]-1)
    penalty = optimizer.centered.RIDGE/len(groups)
    parameters = [optimizer.optimize(x,weights,penalty,audit)['MIX'] for x in features]
    return parameters,dict(qualified=True,groups=len(groups),pairs=sum(groups.values()),penalty=penalty,
                           static=parameters[0],disjoint=parameters[1])


def mix(matrix,x):
    a,b = x
    v = (1-a-b)*matrix[0]+a*matrix[1]+b*matrix[2]
    assert abs(sum(v[:3])-1)<1e-12 and abs(sum(v[3:])-1)<1e-12 and min(v)>=-1e-14
    return v


def test(cases,weights):
    groups = {}
    for g,pair,topology,static,dynamic in cases:
        n = sum(topology)
        vectors = [static[0],mix(static,weights[0]),mix(dynamic,weights[1])]
        bits = [fsum(k*log2(q) for k,q in zip(topology,p[3:],strict=True) if k) for p in vectors]
        predicted = np.array([[n*p[0],n*p[1],n*sum(p[4:]),n*p[6]] for p in vectors])
        row = groups.setdefault(g,dict(contexts=0,pairs=[0]*3,categories=[0]*4,
                                       score=np.zeros(3),expected=np.zeros((3,4))))
        row['contexts'] += n
        row['pairs'] = list(triple.add(row['pairs'],pair))
        row['categories'] = list(triple.add(row['categories'],topology))
        row['score'] += bits
        row['expected'] += predicted
    return groups


def summarize(groups,seed,audit):
    totals = [sum(r['categories'][i] for r in groups.values()) for i in range(4)]
    n = sum(totals)
    support = len(groups)>=20 and n>=10000 and min(totals[1:])>=25
    ledger = {g:r|dict(score=r['score'].tolist(),expected=r['expected'].tolist()) for g,r in sorted(groups.items())}
    out = dict(support=support,groups=len(groups),contexts=n,categories=totals,ledger=ledger)
    if not support:
        return out
    ng = len(groups)
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a,b in ((1,0),(2,0),(1,2),(2,1)):
        values = {g:float((r['score'][a]-r['score'][b])/r['contexts']) for g,r in sorted(groups.items())}
        total = fsum(values.values())
        interval = bootstrap([dict(group=g,glyphs=1,gain_bits=y) for g,y in values.items()],seed)['summary']
        omit = [(total-y)/(ng-1) for y in values.values()]
        contrasts[MODELS[a]+'-'+MODELS[b]] = dict(mean=total/ng,low=interval['low'],high=interval['high'],
                                                   deletion=[min(omit),max(omit)])
    calibration = {}
    for i,mode in enumerate(MODELS):
        residuals = []
        for r in groups.values():
            n = r['contexts']
            observed = np.array([r['pairs'][0]/2,r['pairs'][1]/2,sum(r['categories'][1:]),r['categories'][-1]])
            residuals.append((observed-r['expected'][i])/n)
        x = np.array(residuals)
        totals = x.sum(axis=0)
        deletion = (totals-x)/(ng-1)
        full = totals/ng
        ranges = np.stack([deletion.min(axis=0),deletion.max(axis=0)],axis=1)
        maxima = np.maximum(np.abs(full),np.max(np.abs(ranges),axis=1))
        calibration[mode] = dict(gaps=full.tolist(),deletion=ranges.tolist(),
                                 passes=bool(np.all(maxima<=TOLERANCES)))
    return out|dict(contrasts=contrasts,calibration=calibration)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    folds_output = {v:{m:{} for m in MODES} for v in rows}
    fit_receipts = {}
    for k in sorted({r['fold'] for rs in rows.values() for r in rs}):
        budget()
        training = {v:[r for r in rs if r['fold']!=k] for v,rs in rows.items()}
        held = {v:[r for r in rs if r['fold']==k] for v,rs in rows.items()}
        fits = {}
        for v,z in training.items():
            assert not ({r['group'] for r in z}&{r['group'] for r in held[v]})
            fits[v],_ = matched.prior.fit(z,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        fit_receipts[str(k)] = {}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = units.atomic_edges(atoms,audit,budget)
            assert not collisions
            p = units.learned.marginal(fits[v],stock,audit)
            fit_receipts[str(k)][v] = {}
            for mode,forms,graph in zip(MODES,({w:tuple(w) for w in stock},atoms),(eva,sta),strict=True):
                links = units.prior.neighbors(graph)
                laws,keys = {},{}
                for c,law in sorted(p.items()):
                    budget()
                    kernel = outer.fixed.kernel(law,graph,audit)
                    dynamic = dynamic_components(kernel,links,audit)
                    static = static_components(kernel['p'],forms,dynamic[0],audit)
                    laws[c] = (static,np.array(dynamic,dtype=float))
                    keys[str(c)] = kernel['sha']
                a = cases(training[v],sites[v],stock,links,laws,False,audit,budget)
                parameters,receipt = fit(a,audit)
                fit_receipts[str(k)][v][mode] = receipt|dict(kernels=keys)
                if parameters is not None:
                    b = cases(held[v],sites[v],stock,links,laws,True,audit,budget)
                    score = test(b,parameters)
                    assert not score.keys()&folds_output[v][mode].keys()
                    folds_output[v][mode].update(score)
        checkpoint(dict(fold=k,known_types=len(stock)))
    views = {v:{m:summarize(g,1803000+10*i+j,audit) for j,(m,g) in enumerate(z.items())}
             for i,(v,z) in enumerate(folds_output.items())}
    panels = [p for z in views.values() for p in z.values()]
    complete = all(r['qualified'] for f in fit_receipts.values() for z in f.values() for r in z.values())
    outcome = 'UNASSESSABLE_LEAF_FORECAST'
    if complete and all(z['support'] for z in panels):
        outcome = 'UNRESOLVED_LEAF_FORECAST'
        def earns(p,w,r):
            c = [p['contrasts'][w+'-'+x] for x in ('INDEPENDENT',r)]
            return all(a['mean']>SCORE_MARGIN and a['low']>1e-10 and a['deletion'][0]>1e-10 for a in c)
        for w,r in (('STATIC','DISJOINT'),('DISJOINT','STATIC')):
            if all(earns(p,w,r) and p['calibration'][w]['passes'] for p in panels):
                outcome = w+'_LEAF_FORECAST_FAVORED'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,fit=fit_receipts,
                source_policy_counts=policy,alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    links = {'a':['b'],'b':['a','c'],'c':['b']}
    k = outer.fixed.kernel(dict.fromkeys('abc',1/3),{('a','b'),('b','c')},True)
    a,b = [dynamic_components(k,links,q) for q in (False,True)]
    assert a==b and a[0][-1]==F(2,27)
    expected = [F(0)]*4
    for (x,y),r in k['q'].items():
        for z,p in k['p'].items():
            words = [x,y,z]
            for i,u in enumerate(words):
                v,w = words[:i]+words[i+1:]
                c = 0 if v not in links[u] or w not in links[u] else 1 if v==w else 2 if w in links[v] else 3
                expected[c] += r*p/3
    assert list(a[2][3:])==expected
    forms = {w:tuple(w) for w in ('aa','ab','ac','ba')}
    edges = edits.model.edges({w:w for w in forms})
    assert edges=={('aa','ab'),('aa','ac'),('ab','ac'),('aa','ba')}
    k = outer.fixed.kernel(dict.fromkeys(forms,.25),edges,True)
    d = dynamic_components(k,units.prior.neighbors(edges),True)
    static = static_components(k['p'],forms,d[0],True)
    dynamic = np.array(d,dtype=float)
    assert np.array_equal(static[0],dynamic[0]) and static[2][-1]==0
    train = [(f'G{i}',(500,250,250),None,static,dynamic) for i in range(25)]
    models,receipt = fit(train,False)
    assert receipt['qualified'] and models is not None
    z = [(g,p,(450,20,10,20),s,d) for g,p,_,s,d in train]
    assert summarize(test(z,models),1803000,True)['support']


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
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['enumerated complete dynamic category law','normalized static law',
                         'pair-only fit and proper held scoring','full invented fold audit']))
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

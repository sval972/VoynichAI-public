"""Score transferable substitution affinities on held spelling templates."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import exp, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1794 as agreement, E1806 as counts, E1809 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound,learned = prior.matched,prior.bound,prior.learned
SOURCE = prior.SOURCE
RUNTIME = 'data/metadata/E1798_runtime.json'
OUT = 'results/E1810'
REG = 'data/metadata/E1810_registration.json'
PROTOCOL = 'experiments/E1810_SUBSTITUTION_TEMPLATE_TRANSFER_PROTOCOL.md'
CODE = 'tools/E1810.py'
MODELS = ('BASE','SIGN','PAIR')
SCALE = 10**9


def signatures(graph):
    out = {}
    for a,b in sorted(graph):
        if len(a)!=len(b):
            continue
        sites = [i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
        assert len(sites)==1
        i, = sites
        out[a,b] = ((len(a),i,a[:i]+a[i+1:]),tuple(sorted((a[i],b[i]))))
    return out


def alternative_pools(laws,edges):
    pools = {v:{} for v in laws}
    reference = next(iter(laws.values()))
    for c in sorted(reference):
        stock = set.intersection(*(set(z[c]) for z in laws.values()))
        cells = defaultdict(dict)
        for (a,b),(t,pair) in edges.items():
            if a in stock and b in stock:
                assert pair not in cells[t]
                cells[t][pair] = a,b
        for t,z in sorted(cells.items()):
            if len(z)<3:
                continue
            for v,p in laws.items():
                pools[v][c,t] = {k:p[c][a]*p[c][b] for k,(a,b) in sorted(z.items())}
    return pools


def observed(rows,stock,mapping,stage,pages,edges,audit,budget):
    common = {l for _,_,lines in pages for l in lines}
    inventories,_ = prior.inventory(rows,stock,mapping,stage,common)
    neighbors = defaultdict(list)
    for a,b in edges:
        neighbors[a].append(b)
    out = Counter()
    for fold,g,lines in pages:
        budget()
        cells = [inventories[l] for l in lines]
        for c in sorted(set().union(*(z.keys() for z in cells))):
            loc = [z[c] for z in cells if c in z]
            _,_,pairs = counts.cell_counts(loc,edges,neighbors,audit)
            for edge,n in pairs.items():
                t,k = edges[edge]
                out[fold,g,(c,t),k] += n
    return out


def features(pair,interaction):
    a,b = pair
    keys = [('s',a),('s',b)]
    if interaction:
        keys.append(('p',a,b))
    return keys


def objective(cases,pool,interaction):
    observed = defaultdict(Counter)
    for _,k,p,n in cases:
        observed[k][p] += n
    keys = sorted({j for k in observed for p in pool[k] for j in features(p,interaction)})
    index = {key:i for i,key in enumerate(keys)}
    locations,edge_features,base_weights,events,totals = [],[],[],[],[]
    for i,(k,z) in enumerate(sorted(observed.items())):
        total = sum(pool[k].values())
        totals.append(z.total())
        for p,w in pool[k].items():
            locations.append(i)
            edge_features.append([index[j] for j in features(p,interaction)])
            base_weights.append(np.log(w/total))
            events.append(z[p])
    locations = np.array(locations)
    fs = np.array(edge_features)
    base_weights = np.array(base_weights)
    events = np.array(events)
    totals = np.array(totals)
    size = len(keys)
    n = sum(totals)

    def function(beta):
        logw = base_weights+beta[fs].sum(axis=1)
        top = np.full(len(totals),-np.inf)
        np.maximum.at(top,locations,logw)
        raw = np.exp(logw-top[locations])
        denominator = np.bincount(locations,weights=raw)
        expected = totals[locations]*raw/denominator[locations]
        diff = expected-events
        gradient = np.bincount(fs.ravel(),weights=np.repeat(diff,fs.shape[1]),minlength=size)
        loss = totals@(top+np.log(denominator))-events@logw+2*(beta@beta)
        return loss/n,(gradient+4*beta)/n

    return keys,function,observed


def weights(pool,coef,interaction):
    if not coef:
        return pool
    return {k:x*exp(fsum(coef.get(j,0) for j in features(k,interaction))) for k,x in pool.items()}


def fitted(cases,pool,interaction,audit):
    keys,loss,observed = objective(cases,pool,interaction)
    result = minimize(loss,np.zeros(len(keys)),jac=True,method='L-BFGS-B',
                      options=dict(ftol=1e-15,gtol=1e-9,maxiter=200))
    assert result.success and np.max(np.abs(result.jac))<2e-6
    coef = dict(zip(keys,map(float,result.x),strict=True))
    if audit:
        gradient = {j:4*x for j,x in coef.items()}
        n = sum(z.total() for z in observed.values())
        for k,z in sorted(observed.items()):
            raw = weights(pool[k],coef,interaction)
            denom = fsum(raw.values())
            for p,x in raw.items():
                diff = z.total()*x/denom-z[p]
                for j in features(p,interaction):
                    gradient[j] += diff
        assert max(abs(gradient[j]/n-x) for j,x in zip(keys,result.jac,strict=True))<1e-10
    return coef


def partition(template):
    return sha256(encode(template)).digest()[0]%2


def compare(cases,pool,models,audit):
    groups = {}
    cache = {}
    for g,k,p,n in cases:
        if k not in cache:
            refs = [pool[k],*(weights(pool[k],z,i==1) for i,z in enumerate(models))]
            cache[k] = []
            for raw in refs:
                denom = fsum(raw.values())
                q = {x:y/denom for x,y in raw.items()}
                assert abs(fsum(q.values())-1)<1e-12 and min(q.values())>0
                score = {x:log2(raw[x])-log2(denom) if audit else log2(y) for x,y in q.items()}
                cache[k].append((score,fsum(y for x,y in q.items() if {'i','e'}.intersection(x))))
        probs = cache[k]
        out = groups.setdefault(g,dict(n=0,observed=0,score=[0.]*3,expected=[0.]*3))
        out['n'] += n
        out['observed'] += n*bool({'i','e'}.intersection(p))
        for i,(score,rate) in enumerate(probs):
            out['score'][i] += n*score[p]
            out['expected'][i] += n*rate
    return groups


def summarize(groups,templates,seed,audit):
    n = sum(z['n'] for z in groups.values())
    ng = len(groups)
    support = ng>=20 and n>=250 and len(templates)>=30
    out = dict(support=support,groups=ng,events=n,templates=len(templates),ledger=groups)
    if not support:
        return out
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts,calibration = {},{}
    for a in (1,2):
        for b in range(3):
            if a==b:
                continue
            vals = {g:(z['score'][a]-z['score'][b])/z['n'] for g,z in sorted(groups.items())}
            total = fsum(vals.values())
            deletion = [(total-x)/(ng-1) for x in vals.values()]
            interval = boot([dict(group=g,glyphs=1,gain_bits=x) for g,x in vals.items()],seed)['summary']
            contrasts[MODELS[a]+'-'+MODELS[b]] = dict(mean=total/ng,range=[interval['low'],interval['high']],
                                                     deletion=[min(deletion),max(deletion)])
    for i,m in enumerate(MODELS):
        vals = [(z['observed']-z['expected'][i])/z['n'] for z in groups.values()]
        total = fsum(vals)
        deletion = [(total-x)/(ng-1) for x in vals]
        full = total/ng
        calibration[m] = dict(gap=full,deletion=[min(deletion),max(deletion)],
                              passes=max(map(abs,[full,*deletion]))<=.05)
    return out|dict(contrasts=contrasts,calibration=calibration)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    sites,scope = agreement.shared_tails(*entries.values(),audit)
    common = {l for l,_ in sites}
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    pages = []
    for f,z in sorted(prior.tails.common_lines(entries).items()):
        for (g,p),lines in sorted(z.items()):
            pages.append((f,g,[l for l,_ in lines if l in common]))
    groups = {v:{} for v in rows}
    template_ids = {v:set() for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        fits = {}
        for v,z in rows.items():
            build = [r for r in z if r['fold']!=held]
            assert not ({r['group'] for r in build}&{r['group'] for r in z if r['fold']==held})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        forms = {w:prior.spelling(w,audit) for w in sorted(stock)}
        stage = {w:x for w,(x,_) in forms.items()}
        mapping = {w:x for w,(_,x) in forms.items()}
        graph = edits.model.edges({w:w for w in set(mapping.values())},audit,budget)
        edges = signatures(graph)
        laws = {v:{c:{w:max(1,round(x*SCALE)) for w,x in prior.normalized.pushforward(p,mapping,audit).items()}
                    for c,p in learned.marginal(f,stock,audit).items()} for v,f in fits.items()}
        pools = alternative_pools(laws,edges)
        observed_views = [observed(z,stock,mapping,stage,pages,edges,audit,budget) for z in rows.values()]
        a,b = observed_views
        assert a==b
        support_pool = next(iter(pools.values()))
        actual = [(f,g,k,p,n,partition(k[1])) for (f,g,k,p),n in sorted(a.items())
                  if k in support_pool and p in support_pool[k]]
        receipt = dict(observed=a.total(),informative=sum(r[4] for r in actual),fits={})
        for v,pool in pools.items():
            fold_scores = {}
            receipt['fits'][v] = {}
            for half in (0,1):
                training = [(g,k,p,n) for f,g,k,p,n,h in actual if f!=held and h!=half]
                testing = [(g,k,p,n) for f,g,k,p,n,h in actual if f==held and h==half]
                n = sum(q[3] for q in training)
                ng = len({q[0] for q in training})
                nt = len({q[1][1] for q in training})
                passed = n>=75 and ng>=10 and nt>=10
                fit = dict(qualified=passed,events=n,groups=ng,templates=nt,
                           held=sum(q[3] for q in testing))
                receipt['fits'][v][str(half)] = fit
                if not passed:
                    continue
                assert not ({q[0] for q in training}&{q[0] for q in testing})
                assert not ({q[1][1] for q in training}&{q[1][1] for q in testing})
                models = [fitted(training,pool,m,audit) for m in (False,True)]
                fit['parameters'] = [[[list(k),x] for k,x in z.items()] for z in models]
                template_ids[v].update(q[1][1] for q in testing)
                for g,z in compare(testing,pool,models,audit).items():
                    if g not in fold_scores:
                        fold_scores[g] = z
                    else:
                        old = fold_scores[g]
                        old['n'] += z['n']
                        old['observed'] += z['observed']
                        for key in ('score','expected'):
                            old[key] = [x+y for x,y in zip(old[key],z[key],strict=True)]
            assert not (groups[v].keys()&fold_scores.keys())
            groups[v].update(fold_scores)
        receipts[str(held)] = receipt
        checkpoint(dict(fold=held,observed=receipt['observed'],informative=receipt['informative']))
    views = {v:summarize(z,template_ids[v],1810000+i,audit) for i,(v,z) in enumerate(groups.items())}
    out = 'UNASSESSABLE_SUBSTITUTION_TRANSFER'
    fits_ok = all(r['qualified'] for f in receipts.values() for z in f['fits'].values() for r in z.values())
    if fits_ok and all(r['support'] for r in views.values()):
        out = 'UNRESOLVED_SUBSTITUTION_TRANSFER'
        def wins(m,z):
            scores = [z['contrasts'][m+'-'+r] for r in MODELS if r!=m]
            return z['calibration'][m]['passes'] and all(x['mean']>.02 and x['range'][0]>0
                    and x['deletion'][0]>0 for x in scores)
        for m in ('SIGN','PAIR'):
            if all(wins(m,z) for z in views.values()):
                out = m+'_SUBSTITUTION_TRANSFER_FAVORED'
    return dict(outcome=out,decision=dict(status=out),views=views,fits=receipts,
                agreement=scope,source_policy_counts=policy)


def qualify():
    pairs = list(combinations('abce',2))
    k = (('r',0),(3,1,'aa'))
    pool = {k:dict.fromkeys(pairs,1)}
    train = [('G0',k,p,200 if p in (('a','b'),('c','e')) else 30) for p in pairs]
    keys,f,_ = objective(train,pool,True)
    x = np.linspace(-.2,.2,len(keys))
    _,grad = f(x)
    for j in range(len(x)):
        e = np.zeros(len(x))
        e[j] = 1e-5
        assert abs((f(x+e)[0]-f(x-e)[0])/2e-5-grad[j])<1e-7
    fitted_models = [fitted(train,pool,m,True) for m in (False,True)]
    other = (('r',0),(3,1,'zz'))
    test = [('G1',other,p,n) for _,_,p,n in train]
    a = compare(test,{other:pool[k]},fitted_models,False)['G1']
    assert a['score'][2]>a['score'][1]+a['n']*.1
    graph = {('aa','ab'),('aa','ac'),('ab','ac'),('aa','a')}
    edges = signatures(graph)
    assert len(edges)==3 and edges['aa','ab']==((2,1,'a'),('a','b'))
    law = {'Z':{('r',0):dict(aa=2,ab=3,ac=5)},'I':{('r',0):dict(aa=1,ab=7)}}
    assert alternative_pools(law,edges)=={'Z':{},'I':{}}
    law['I'][('r',0)]['ac'] = 3
    q = alternative_pools(law,edges)
    assert q['Z'][('r',0),(2,1,'a')]['a','b']==6 and q['I'][('r',0),(2,1,'a')]['a','b']==7


def mobile_fixture():
    templates = {0:[],1:[]}
    for a,b in product('adolnr',repeat=2):
        t = (5,2,'d'+a+b+'l')
        templates[partition(t)].append(t)
    assert min(map(len,templates.values()))>=12
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        group = row['folio_group']
        seed = int.from_bytes(sha256(group.encode()).digest()[:2])
        words = [row['tokens'][0]]
        for half in templates.values():
            for j in range(6):
                _,i,t = half[(seed+j)%len(half)]
                words.extend(t[:i]+x+t[i:] for x in 'ado')
        words.extend(row['tokens'][1:])
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(z)] for z in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        for r,split,folds in mobile_fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fits'])==5 and len(r['views'])==2
    assert all(v['support'] for v in r['views'].values())
    assert all(fit['qualified'] for r in r['fits'].values() for v in r['fits'].values() for fit in v.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['known interaction transfers to a different template','finite difference and independent gradient',
                         'sparse common alternatives and conditional normalization','full invented fold audit']))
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

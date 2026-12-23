"""Verify coherent recorded tail witnesses and a lower bound on their scores."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1813 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,learned,model,tails = prior.matched,prior.learned,prior.model,prior.tails
SOURCE = prior.SOURCE
RUNTIME = 'data/metadata/E1798_runtime.json'
OUT = 'results/E1814'
REG = 'data/metadata/E1814_registration.json'
PROTOCOL = 'experiments/E1814_COHERENT_UNCERTAIN_TAIL_PROTOCOL.md'
CODE = 'tools/E1814.py'
SCALE = 10**9
MARGIN = F(1,200)
PATHS = ('MIN_ZL','MIN_IT','MIN_AVERAGE')


def pack(rows,arity,laws):
    nodes = sorted({x for _,a,b,_,_ in rows for x in (a,b)})
    index = {l:i for i,l in enumerate(nodes)}
    counts = [arity[l] for l in nodes]
    scale = lcm(*(q.denominator for alpha in laws for q in alpha.values() if q is not None))
    edges = []
    for _,a,b,choices,_ in rows:
        assert len(choices)==arity[a]*arity[b]
        states = []
        for cell in choices:
            terms = [tails.contribution(cell,alpha) for alpha in laws]
            if any(t is None for t in terms):
                return None
            n = terms[0][0]
            assert all(k==n for k,_ in terms)
            states.append((n,*[int(q*scale) for _,q in terms]))
        edges.append((index[a],index[b],states))
    return nodes,counts,scale,edges


def incidence(counts,edges,n_min):
    npos,epos,ppos = [],[],[]
    width = 1
    for count in counts:
        npos.append(width)
        width += count
    for _,_,states in edges:
        epos.append(width)
        width += len(states)
    ri,ci,va,rhs = [],[],[],[]

    def add(ids,weights,value=0):
        row = len(rhs)
        ri.extend([row]*len(ids))
        ci.extend(ids)
        va.extend(weights)
        rhs.append(value)

    for k,p in zip(counts,npos,strict=True):
        add([0,*range(p,p+k)],[-1,*([1]*k)])
    n_cols,n_vals = [],[]
    for p,(u,v,states) in zip(epos,edges,strict=True):
        a,b = counts[u],counts[v]
        ppos.append(len(rhs))
        for i in range(a):
            add([npos[u]+i,*range(p+i*b,p+(i+1)*b)],[-1,*([1]*b)])
        for j in range(b):
            add([npos[v]+j,*range(p+j,p+a*b,b)],[-1,*([1]*a)])
        n_cols.extend(range(p,p+len(states)))
        n_vals.extend(n for n,*_ in states)
    add(n_cols,n_vals,n_min)
    matrix = coo_matrix((va,(ri,ci)),shape=(len(rhs),width)).tocsc()
    return matrix,np.asarray(rhs),npos,epos,ppos


def exact_lower(counts,edges,scale,law,rate,potentials,n_min,n_max,audit):
    denom = lcm(scale,SCALE)
    scale_score,scale_price = denom//scale,denom//SCALE
    vertices = [[0]*n for n in counts]
    total = 0
    for (u,v,z),prices in zip(edges,potentials,strict=True):
        a,b = counts[u],counts[v]
        p,q = prices[:a],prices[a:]
        assert len(q)==b
        if audit:
            subtotal = min(z[i*b+j][law+1]*scale_score-
                           (z[i*b+j][0]*rate+p[i]+q[j])*scale_price
                           for i,j in product(range(a),range(b)))
        else:
            terms = [x[law+1]*scale_score-(x[0]*rate+y+w)*scale_price
                     for x,(y,w) in zip(z,product(p,q),strict=True)]
            subtotal = min(terms)
        total += subtotal
        for k,x in enumerate(p):
            vertices[u][k] += x
        for k,x in enumerate(q):
            vertices[v][k] += x
    total += sum(min(z) for z in vertices)*scale_price
    correction = F(total,denom*(n_max if total>=0 else n_min))
    return F(rate,SCALE)+correction,F(total,denom)


def lower(counts,edges,scale,layout,n_min,n_max,law,audit):
    floor = tails.ratio([[(x[0],F(x[law+1],scale)) for x in z] for _,_,z in edges],False,audit)[0]
    matrix,rhs,npos,epos,ppos = layout
    obj = np.zeros(matrix.shape[1])
    for p,(_,_,z) in zip(epos,edges,strict=True):
        obj[p:p+len(z)] = [x[law+1]/scale for x in z]
    fit = linprog(obj,A_eq=matrix,b_eq=rhs,bounds=(0,None),method='highs-ds',
                  options={'time_limit':1.5,'maxiter':3000})
    if not fit.success:
        return floor,None,dict(solver=int(fit.status),independent=str(floor))
    assert np.max(np.abs(matrix@fit.x-rhs))<1e-4
    dual = fit.eqlin.marginals
    rate = round(float(dual[-1])*SCALE)
    prices = [[round(float(x)*SCALE) for x in dual[p:p+counts[u]+counts[v]]]
              for p,(u,v,_) in zip(ppos,edges,strict=True)]
    exact,residual = exact_lower(counts,edges,scale,law,rate,prices,n_min,n_max,audit)
    choice = tuple(max(range(k),key=lambda i:(fit.x[p+i],-i)) for k,p in zip(counts,npos,strict=True))
    return max(floor,exact),choice,dict(solver=0,independent=str(floor),rate=rate,prices=prices,
                                        residual=str(residual),certified=str(exact))


def replay(assignment,counts,edges):
    totals = [0,0,0]
    for u,v,z in edges:
        x = z[assignment[u]*counts[v]+assignment[v]]
        for i,y in enumerate(x):
            totals[i] += y
    return totals


def score_objective(state,law):
    return state[law+1] if law<2 else state[1]+state[2]


def improve(seed,counts,edges,adjacency,law):
    assignment = list(seed)
    total = replay(assignment,counts,edges)
    for _ in range(6):
        changed = False
        for u,count in enumerate(counts):
            best = assignment[u]
            current = total
            for i in range(count):
                if i==assignment[u]:
                    continue
                trial = total.copy()
                for left,right,z in adjacency[u]:
                    a,b = assignment[left],assignment[right]
                    previous = z[a*counts[right]+b]
                    following = z[i*counts[right]+b] if left==u else z[a*counts[right]+i]
                    for k,(x,y) in enumerate(zip(following,previous,strict=True)):
                        trial[k] += x-y
                if score_objective(trial,law)*current[0]<score_objective(current,law)*trial[0]:
                    best,current = i,trial
            if best!=assignment[u]:
                assignment[u] = best
                total = current
                changed = True
        if not changed:
            break
    assert total==replay(assignment,counts,edges) and total[0]>0
    return tuple(assignment),total


def group_solution(rows,arity,laws,audit):
    packed = pack(rows,arity,laws)
    if packed is None:
        return dict(undefined=True,guaranteed=0)
    nodes,counts,scale,edges = packed
    n_min = sum(min(x[0] for x in z) for _,_,z in edges)
    n_max = sum(max(x[0] for x in z) for _,_,z in edges)
    out = dict(undefined=False,guaranteed=n_min,maximum=n_max,line_pairs=len(edges))
    if not n_min:
        return out
    layout = incidence(counts,edges,n_min)
    lower_bounds,seeds,proofs = [],set(),[]
    for j in range(2):
        bound,seed,proof = lower(counts,edges,scale,layout,n_min,n_max,j,audit)
        lower_bounds.append(bound)
        proofs.append(proof)
        if seed is not None:
            seeds.add(seed)
    seeds.update((tuple(0 for _ in counts),tuple(k-1 for k in counts),tuple(int(k==3) for k in counts)))
    adjacency = defaultdict(list)
    for row in edges:
        u,v,_ = row
        adjacency[u].append(row)
        adjacency[v].append(row)
    witnesses = {}
    for law,name in enumerate(PATHS):
        solutions = [improve(s,counts,edges,adjacency,law) for s in sorted(seeds)]
        assignment,total = min(solutions,key=lambda x:(F(score_objective(x[1],law),x[1][0]),x[0]))
        rates = [F(x,scale*total[0]) for x in total[1:]]
        assert all(a<=b for a,b in zip(lower_bounds,rates,strict=True))
        witnesses[name] = dict(choices=list(assignment),opportunities=total[0],rates=list(map(str,rates)))
    return out|dict(nodes=nodes,arity=counts,bounds=list(map(str,lower_bounds)),proofs=proofs,
                    witnesses=witnesses,table_sha=sha256(encode(edges)).hexdigest())


def rates(values,seed,audit):
    ng = len(values)
    total = sum(values.values())
    full = total/ng
    deleted = [(total-x)/(ng-1) for x in values.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    rng = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],seed)['summary']
    return dict(mean=float(full),deletion=[float(min(deleted)),float(max(deleted))],range=[rng['low'],rng['high']],
                positive=min(full,*deleted)>MARGIN and rng['low']>0,
                within=max(map(abs,[full,*deleted]))<=MARGIN,below=max(full,*deleted)<=MARGIN)


def summarize(groups,scope,audit):
    kept = {g:z for g,z in sorted(groups.items()) if z['guaranteed'] and not z['undefined']}
    n = sum(z['guaranteed'] for z in kept.values())
    support = scope.get('new_uncertain_tail',0)>=100 and len(kept)>=20 and n>=10000 and not any(
        z['undefined'] for z in groups.values())
    summary = dict(support=support,groups=len(kept),guaranteed=n,removed=sorted(groups.keys()-kept.keys()),
                   ledger=groups)
    if not support:
        return summary
    views = {}
    for j,name in enumerate(edits.VIEWS):
        view = {}
        view['independent'] = rates({g:F(z['proofs'][j]['independent']) for g,z in kept.items()},1814000+j,audit)
        view['lower'] = rates({g:F(z['bounds'][j]) for g,z in kept.items()},1814000+j,audit)
        for path in PATHS:
            view[path] = rates({g:F(z['witnesses'][path]['rates'][j]) for g,z in kept.items()},1814000+j,audit)
        views[name] = view
    return summary|dict(views=views)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (joined,separated),other = prior.gaps.parse(raw,split,folds,budget,owned)
    assert other==policy
    verified,_ = prior.gaps.project(joined,separated,audit,budget)
    pages,alternatives,scope = prior.frame(entries,joined,separated,verified)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    extra = {v:matched.whole.project(r,audit,budget) for v,r in alternatives.items()}
    groups,receipts = {},{}
    for held,p in sorted(pages.items()):
        budget()
        fits,test = {},{}
        for v,z in rows.items():
            build = [r for r in z if r['fold']!=held]
            test[v] = [r for r in z if r['fold']==held]
            assert not ({r['group'] for r in build}&{r['group'] for r in test[v]})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        test.update({v:[r for r in z if r['fold']==held] for v,z in extra.items()})
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        forms = {w:prior.prior.spelling(w,audit) for w in sorted(stock)}
        stage = {w:x for w,(x,_) in forms.items()}
        mapping = {w:u for w,(_,u) in forms.items()}
        graph = edits.model.edges({w:w for w in set(mapping.values())},audit,budget)
        neighbors = model.neighbors(graph)
        arity = {l:len(options) for z in p.values() for l,_,options in z}
        inv = {v:prior.prior.inventory(z,stock,mapping,stage,arity.keys())[0] for v,z in test.items()}
        cases = prior.observations(p,inv,neighbors,audit,budget)
        laws = []
        for f in fits.values():
            alpha = {}
            for c,q in learned.marginal(f,stock,audit).items():
                s,r = model.moments(prior.prior.normalized.pushforward(q,mapping,audit),graph,neighbors,audit)
                alpha[c] = r/(1-s) if s<1 else None
            laws.append(alpha)
        assert not (groups.keys()&cases.keys())
        for g,z in sorted(cases.items()):
            budget()
            groups[g] = group_solution(z,arity,laws,audit)
        receipt = dict(fold=held,stock=len(stock),groups=len(cases))
        receipts[str(held)] = receipt
        checkpoint(receipt)
    summary = summarize(groups,scope,audit)
    out = 'UNASSESSABLE_COHERENT_UNCERTAIN_TAILS'
    if summary['support']:
        out = 'COHERENT_TAIL_CONSTRAINT_OPEN'
        views = list(summary['views'].values())
        if all(z['lower']['positive'] for z in views):
            out = 'ROBUST_COHERENT_TAIL_EDIT_EXCESS'
        elif any(all(z[p]['within'] for z in views) for p in PATHS):
            out = 'COHERENT_JOINT_SCORE_WITNESS'
        elif any(z[p]['below'] for z in views for p in PATHS):
            out = 'COHERENT_ONE_LAW_SCORE_WITNESS'
    views = summary.pop('views',{})
    return dict(outcome=out,decision=dict(status=out),views=views,coherence=summary,scope=scope,
                folds=receipts,source_policy_counts=policy)


def qualify():
    k = [2,2,2]
    tree = [(0,1,[(2,0,0),(2,0,0),(2,2,2),(2,2,2)]),
            (0,2,[(2,3,3),(2,3,3),(2,0,0),(2,0,0)])]
    circle = [(a,b,[(1,1,1),(1,0,0),(1,0,0),(1,1,1)]) for a,b in ((0,1),(1,2),(0,2))]
    for edges,tight in ((tree,True),(circle,False)):
        n = sum(min(x[0] for x in z) for _,_,z in edges)
        values = [replay(s,k,edges) for s in product((0,1),repeat=3)]
        actual = min(F(a,m) for m,a,_ in values)
        for audit in (False,True):
            b,seed,proof = lower(k,edges,1,incidence(k,edges,n),n,n,0,audit)
            assert proof['solver']==0 and b<=actual
            if tight:
                assert b==actual>F(proof['independent'])
            else:
                assert b<actual
            adjacency = {i:[z for z in edges if i in z[:2]] for i in range(3)}
            _,r = improve(seed,k,edges,adjacency,0)
            assert F(r[1],r[0])>=actual


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in prior.fixture():
        n = int(row['locus_id'].rsplit('.',1)[1])
        if row['view']!='ZL|strict-v1' or n%4:
            yield row,split,folds
            continue
        words = row['tokens']
        joined = [words[0],words[1]+words[2],*words[3:]]
        for policy,form in zip(prior.gaps.POLICIES,(joined,words),strict=True):
            units = [['A'+codes[alphabet.index(c)] for c in w] for w in form]
            spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
            yield row|dict(view=policy,tokens=form,units=units,spans=spans),split,folds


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
        for r,split,folds in fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and r['coherence']['support']
    assert any(p['solver']==0 for z in r['coherence']['ledger'].values() for p in z.get('proofs',[]))
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['tight tree and fractional triangle known answers',
                         'exact rounded reparameterization certificate','coordinate witness replay',
                         'full invented cohort and solver audit']))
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

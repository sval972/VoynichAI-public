"""Test the nonnegative signed-product implication of one static page law."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1793 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound = prior.matched,prior.aligned_scope,prior.bound
SOURCE = prior.SOURCE
OUT = 'results/E1796'
REG = 'data/metadata/E1796_registration.json'
PROTOCOL = 'experiments/E1796_SIGNED_PRODUCT_PROTOCOL.md'
CODE = 'tools/E1796.py'
FEATURES = ('initial_q','terminal_y','literal_width','literal_i_count','literal_e_count','initial_ch_or_sh')
DIM = len(FEATURES)
RIDGE = .02
MARGIN = .01
MIN_GAP = 1e-5


def feature(w):
    return np.array([w.startswith('q'),w.endswith('y'),min(len(w),12)/12,
                     min(w.count('i'),4)/4,min(w.count('e'),4)/4,w.startswith(('ch','sh'))],dtype=float)


def role_class(r):
    return r['role'],int(bool(r['kind']))


def center_and_covariance(rows,stock,x,audit):
    cells = defaultdict(list)
    for r in rows:
        if r['word'] in stock:
            cells[role_class(r)].append(x[r['word']])
    centers = {}
    centered = []
    for k,rows in sorted(cells.items()):
        a = np.array(rows)
        centers[k] = (np.array([fsum(a[:,j])/len(a) for j in range(DIM)]) if audit else a.mean(axis=0))
        centered.append(a-centers[k])
    a = np.concatenate(centered)
    v = a.T@a/len(a)
    return centers,v


def crossline(line_sizes,line_vectors,audit):
    if audit:
        all_words = sum(line_sizes)
        n = (all_words**2-sum(v*v for v in line_sizes))//2
        s = np.sum(line_vectors,axis=0)
        result = (np.outer(s,s)-sum(np.outer(v,v) for v in line_vectors))/2
    else:
        n = sum(x*y for x,y in combinations(line_sizes,2))
        result = np.zeros((DIM,DIM))
        for a,b in combinations(line_vectors,2):
            c = np.outer(a,b)
            result += (c+c.T)/2
    assert n>=0 and np.max(np.abs(result-result.T))<1e-10
    return n,result


def cross_moments(rows,sites,stock,x,centers,audit,budget):
    pages,identity = prior.projection(rows,sites,stock)
    groups = {}
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            rs = [z[c] for z in lines.values() if c in z]
            if len(rs)<2:
                continue
            sizes = [r.total() for r in rs]
            vectors = [sum(n*(x[w]-centers[c]) for w,n in sorted(r.items())) for r in rs]
            n,m = crossline(sizes,vectors,audit)
            if n:
                g = identity[p]
                old_count,old_matrix = groups.get(g,(0,np.zeros((DIM,DIM))))
                groups[g] = old_count+n,old_matrix+m
    return dict(sorted(groups.items()))


def fit_contrast(moment,variance,audit):
    V = variance+RIDGE*np.eye(DIM)
    L = np.linalg.cholesky(V)
    first = np.linalg.solve(L,moment)
    whitened = np.linalg.solve(L,first.T).T
    whitened = (whitened+whitened.T)/2
    if audit:
        shift = 1+np.linalg.norm(whitened,ord=np.inf)
        _,sigma,rv = np.linalg.svd(whitened+shift*np.eye(DIM))
        value,gap,vector = sigma[-1]-shift,sigma[-2]-sigma[-1],rv[-1]
    else:
        values,columns = np.linalg.eigh(whitened)
        value,gap,vector = values[0],values[1]-values[0],columns[:,0]
    beta = np.linalg.solve(L.T,vector)
    if beta[np.argmax(np.abs(beta))]<0:
        beta = -beta
    assert abs(beta@V@beta-1)<1e-10
    assert np.max(np.abs(moment@beta-value*(V@beta)))<1e-10
    return beta,float(value),float(gap)


def fit_fold(rows,sites,k,audit,budget):
    fit = {v:[r for r in z if r['fold']!=k] for v,z in rows.items()}
    held = {v:[r for r in z if r['fold']==k] for v,z in rows.items()}
    assert all(not ({r['group'] for r in fit[v]}&{r['group'] for r in held[v]}) for v in rows)
    stock = set.intersection(*({r['word'] for r in rs} for rs in fit.values()))
    x = {w:feature(w) for w in stock}
    means,variances,training = {},{},{}
    for v,rs in fit.items():
        means[v],variances[v] = center_and_covariance(rs,stock,x,audit)
        training[v] = cross_moments(rs,sites[v],stock,x,means[v],audit,budget)
    counts = {v:[len(z),sum(n for n,_ in z.values())] for v,z in training.items()}
    if not all(g>=20 and n>=10000 for g,n in counts.values()):
        return None,dict(qualified=False,training=counts)
    M = sum(sum(m/n for n,m in z.values())/len(z) for z in training.values())/len(training)
    V = sum(variances.values())/len(variances)
    beta,value,gap = fit_contrast(M,V,audit)
    receipt = dict(qualified=gap>MIN_GAP,training=counts,known=len(stock),eigenvalue=value,eigengap=gap)
    if not receipt['qualified']:
        return None,receipt
    receipt.update(coefficient=beta.tolist(),normalizer=V.tolist(),
                   centers={v:[[list(k),x.tolist()] for k,x in z.items()] for v,z in means.items()})
    result = {}
    for v,rs in held.items():
        result[v] = {g:(n,float(beta@(m/n)@beta)) for g,(n,m) in
                     cross_moments(rs,sites[v],stock,x,means[v],audit,budget).items()}
    return result,receipt


def summarize(groups,seed,audit):
    n = sum(count for count,_ in groups.values())
    support = len(groups)>=20 and n>=10000
    out = dict(support=support,groups=len(groups),pairs=n,
               ledger={g:[count,y] for g,(count,y) in sorted(groups.items())})
    if not support:
        return out
    scores = [r[1] for r in groups.values()]
    total = fsum(scores)
    mean = total/len(scores)
    omit = [(total-y)/(len(scores)-1) for y in scores]
    boot = base.reference_bootstrap if audit else base.bootstrap
    interval = boot([dict(group=g,glyphs=1,gain_bits=y) for g,(_,y) in sorted(groups.items())],seed)['summary']
    return out|dict(mean=mean,interval=[interval['low'],interval['high']],deletion=[min(omit),max(omit)],
                    negative=mean<-MARGIN and interval['high']<-1e-10 and max(omit)<-1e-10)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},source_policy_counts=policy,alignment=lineage)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    parameters,groups = {},{v:{} for v in rows}
    for k in sorted({r['fold'] for rs in rows.values() for r in rs}):
        z,receipt = fit_fold(rows,sites,k,audit,budget)
        parameters[str(k)] = receipt
        if z is not None:
            for v,q in z.items():
                assert not groups[v].keys()&q.keys()
                groups[v].update(q)
        checkpoint(dict(fold=k,qualified=receipt['qualified']))
    qualified = all(r['qualified'] for r in parameters.values())
    left,right = groups.values()
    assert {g:n for g,(n,_) in left.items()}=={g:n for g,(n,_) in right.items()}
    views = {v:summarize(g,1796000+i,audit) for i,(v,g) in enumerate(groups.items())}
    outcome = 'UNASSESSABLE_SIGNED_PRODUCT'
    if qualified and all(z['support'] for z in views.values()):
        outcome = ('ROBUST_NEGATIVE_SIGNED_PRODUCT' if all(z['negative'] for z in views.values())
                   else 'NO_ROBUST_NEGATIVE_SIGNED_PRODUCT')
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,
                parameters=parameters,features=list(FEATURES),source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    assert feature('qeeiiiy').tolist()==[1.,1.,7/12,.75,.5,0.]
    e = np.eye(DIM)
    ns = (3,2,4,2)
    examples = ([3*e[0],-2*e[0],4*e[0],-2*e[0]],
                [3*e[0],2*e[0],4*e[0],2*e[0]])
    for vectors,opposite in zip(examples,(True,False),strict=True):
        (n,a),(m,b) = [crossline(ns,vectors,k) for k in (False,True)]
        assert n==m and np.array_equal(a,b)
        M = a/n
        beta,val,gap = fit_contrast(M,np.eye(DIM),False)
        other,reference,_ = fit_contrast(M,np.eye(DIM),True)
        assert abs(val-reference)<1e-12
        if opposite:
            assert gap>MIN_GAP and np.max(np.abs(beta-other))<1e-12
            scores = {f'G{i}':(12*n,float(beta@M@beta)) for i in range(25)}
            assert all(summarize(scores,1796000,k)['negative'] for k in (False,True))
        else:
            assert val>=-1e-12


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
    assert len(z['parameters'])==5 and len(z['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['literal features','independent line-moment identity','independent eigensolver',
                         'static and anti-dependent controls','group decision and full invented audit']))
    print(out+'/qualification.json')


def main():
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

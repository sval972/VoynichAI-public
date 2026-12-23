"""Test the frozen mixed neighbor law on complete words and generated lines."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from math import fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1751 as learned

centered,bound,matched = learned.centered,learned.bound,learned.matched
earlier = bound.earlier
base,page,edits,aligned,encode = learned.base,learned.page,learned.edits,learned.aligned,learned.encode
PARAMS = 'data/metadata/E1751_closure.json'
SOURCE = learned.SOURCE | {PARAMS:'c856dd1231b18eb246c9f6c71ffa9c0d0dd07e72afa4fc4ca22cf52f53aee783'}
OUT = 'results/E1752'
REG = 'data/metadata/E1752_registration.json'
PROTOCOL = 'experiments/E1752_FROZEN_NEIGHBOR_GENERATION_PROTOCOL.md'
CODE = 'tools/E1752.py'
REPLICATES = 19
METRICS = earlier.METRICS | {'CROSS_LINE':.001}
MODES = ('FRESH','LOCAL')


def categorical(dist):
    return tuple(dist),tuple(accumulate(dist.values()))


def sample(stock,rng):
    words,cdf = stock
    return words[matched.whole.choose(cdf,rng)]


def decompose(table,x,lam):
    row,col,means,scales,_ = table
    k = [v/s if s else 0. for v,s in zip(lam,scales,strict=True)]
    rates = [m.get(x,0.) for m in row]
    sparse = [v*r for v,r in zip(k,rates,strict=True)]
    roof = 1+fsum(v*(mu-r) for v,mu,r in zip(k,means,rates,strict=True))
    assert sum(sparse)<=.95+1e-12 and .05-1e-12<=roof<=1.95+1e-12
    return sparse,roof,k,col


class LocalLaw:
    def __init__(self,fit,lam,audit,budget):
        self.fit = fit
        self.lam = lam
        self.audit = audit
        self.data = bound.prepare(fit,audit,budget)
        self.tables = {}
        self.stocks = {k:categorical(p) for k,p in self.data[0].items()}
        self.edits = {}

    def table(self,left,right):
        key = left,right
        if key not in self.tables:
            self.tables[key] = centered.pair_table(left,right,self.data,self.audit,False)
        return self.tables[key]

    def log_gain(self,left,right,x,y):
        row,col,mu,scale,_ = self.table(left,right)
        event = [x!=y and edits.model.adjacent(x,y),x==y]
        r = [centered.centered(flag,row[i].get(x,0.),col[i].get(y,0.),mu[i],scale[i])
             for i,flag in enumerate(event)]
        return log2(1+fsum(w*d for w,d in zip(self.lam,r,strict=True)))

    def linked(self,left,right,x,rng):
        sparse,roof,k,col = decompose(self.table(left,right),x,self.lam)
        u = rng.random()
        if u<sparse[0]:
            key = right,x
            if key not in self.edits:
                q = self.data[0][right]
                links = {v:q[v] for v in self.data[3][x] if v in q}
                self.edits[key] = categorical(links)
            return sample(self.edits[key],rng),'EDIT',0
        if u<sum(sparse):
            assert x in self.data[0][right]
            return x,'EXACT',0
        for j in range(1,10001):
            y = sample(self.stocks[right],rng)
            factor = roof-fsum(w*c.get(y,0.) for w,c in zip(k,col,strict=True))
            assert .05-1e-12<=factor<=roof+1e-12
            if rng.random()*roof<factor:
                return y,'DENSE',j
        raise ValueError('LINKED_DENSE_REJECTION_CAP')


def parameters(path,digest,owned):
    blob = (ROOT/path).read_bytes()
    assert len(blob)<2*1024**2 and sha256(blob).hexdigest()==digest
    r = json.loads(blob)
    assert r['outcome']==('OWNED' if owned else 'MIX_FORECAST_ADVANTAGE')
    assert r['audit']=='PASS' and r['protected_passes']==0
    assert all(x['qualified'] for x in r['parameters'].values())
    v = {int(k):p['models']['MIX'] for k,p in r['parameters'].items()}
    assert set(v)==set(range(5)) and all(len(x)==2 and min(x)>=0 and sum(x)<=.95+1e-12 for x in v.values())
    return v


def score(rows,laws,seed,audit,budget):
    panels = {k:defaultdict(list) for k in ('FULL','LINKED','NOVEL')}
    ledger,prev = [],None
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        law = laws[r['fold']]
        p,n = matched.familiar.probabilities(law.fit,r,audit)
        right = r['role'],int(bool(r['kind']))
        link = bool(prev and prev[0]==r['locus'] and not prev[3] and not n)
        gain = law.log_gain(prev[1],right,prev[2],r['word']) if link else 0.
        bits = log2(p[3])
        for k,take in zip(panels,(True,link,n),strict=True):
            if take:
                panels[k][r['group']].append(gain)
        ledger.append(dict(group=r['group'],locus=r['locus'],index=r['i'],linked=link,novel=n,
                           fresh_bits=bits,local_bits=bits+gain))
        prev = r['locus'],right,r['word'],n
    results = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,(k,z) in enumerate(panels.items()):
        q = [dict(group=g,glyphs=len(rs),gain_bits=fsum(rs)) for g,rs in sorted(z.items())]
        results[k] = dict(words=sum(map(len,z.values())),groups=len(z),
                          gain=boot(q,seed+i)['summary'] if q else None)
    return results,ledger


def simulate(geo,laws,use_local,seed,audit,budget):
    partition,rng = Random(seed),Random(seed+1)
    prev = None
    words,branches = [],Counter()
    peak = 0
    for i,r in enumerate(geo):
        if i%100==0:
            budget()
        law = laws[r['fold']]
        f,role = law.fit,r['role']
        c = int(partition.random()<f['base'][role]['class_mass'])
        n = partition.random()<f['calibration'][role][c]['unseen']
        k = role,c
        if n:
            w,j = matched.familiar.draw_unseen(f,role,c,1,rng)
            name = 'NOVEL'
        elif use_local and prev and prev[0]==r['locus'] and not prev[3]:
            w,name,j = law.linked(prev[1],k,prev[2],rng)
        else:
            w,j,name = sample(law.stocks[k],rng),0,'FRESH'
        assert bool(matched.whole.typed(w,audit))==bool(c) and (w not in f['stock'])==n
        words.append(w)
        branches[name] += 1
        peak = max(peak,j)
        prev = r['locus'],k,w,n
    return words,dict(branches=dict(branches),max_attempts=peak,sha=sha256(encode(words)).hexdigest())


def measures(geo,words,laws):
    q = earlier.measures(geo,words,{k:m.fit for k,m in laws.items()})
    pages = defaultdict(Counter)
    grouped = defaultdict(lambda:[0,0])
    start = 0
    while start<len(geo):
        r = geo[start]
        stop = start+1
        while stop<len(geo) and geo[stop]['locus']==r['locus']:
            stop += 1
        previous = pages[r['page']]
        g = grouped[r['group']]
        g[0] += (stop-start)*previous.total()
        g[1] += sum(previous[w] for w in words[start:stop])
        previous.update(words[start:stop])
        start = stop
    z = [a/b for b,a in grouped.values() if b]
    q['CROSS_LINE'] = fsum(z)/len(z)
    return q


def generate(rows,laws,seed,audit,budget,checkpoint):
    keys = ('locus','i','group','page','fold','role')
    geo = [{k:r[k] for k in keys} for r in rows]
    assert all('word' not in r and 'kind' not in r for r in geo)
    real = measures(geo,[r['word'] for r in rows],laws)
    output = {k:[] for k in MODES}
    for i in range(REPLICATES):
        for k in MODES:
            w,r = simulate(geo,laws,k=='LOCAL',seed+100*i,audit,budget)
            output[k].append(dict(metrics=measures(geo,w,laws),receipt=r))
        if (i+1)%5==0 or i==REPLICATES-1:
            checkpoint(dict(cohorts=i+1,seed=seed))
    summary = {}
    for k,cohorts in output.items():
        summary[k] = {}
        for name,tol in METRICS.items():
            v = [r['metrics'][name] for r in cohorts]
            a,b,c = min(v),median(v),max(v)
            summary[k][name] = dict(low=a,median=b,high=c,passes=a<=real[name]<=c and abs(real[name]-b)<=tol)
    return dict(observed=real,summary=summary,simulations=output)


def evaluate(raw,lam,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        laws,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            f,t = matched.prior.fit(train,audit,budget)
            laws[k] = LocalLaw(f,lam[k],audit,budget)
            training[str(k)] = dict(fit=t,graph=laws[k].data[-1],weights=lam[k])
        z,ledger = score(rows,laws,1752000+100*i,audit,budget)
        support = z['FULL']['words']>=1000 and z['FULL']['groups']>=20 and z['LINKED']['words']>=500 and z['LINKED']['groups']>=20
        checkpoint(dict(view=v,support=support,words=len(ledger)))
        g = generate(rows,laws,1752100+10000*i,audit,budget,checkpoint)
        views[v] = dict(support=support,forecast=z,ledger=ledger,training=training,generation=g)
    status = 'UNASSESSABLE'
    if all(r['support'] for r in views.values()):
        status = 'COMPLETE_WORD_ADVANTAGE' if all(
            r['forecast']['FULL']['gain']['mean']>.02 and r['forecast']['FULL']['gain']['low']>1e-10
            for r in views.values()) else 'UNRESOLVED'
    joint = [k for k in MODES if all(m['passes'] for r in views.values() for m in r['generation']['summary'][k].values())]
    return dict(outcome=status,decision=dict(complete_forecast=status,joint_generation=joint),views=views,source_policy_counts=policy)


def qualify():
    centered.qualify()
    p,q = {'ab':.1,'ac':.3,'ad':.6},{'ab':.5,'ac':.2,'ad':.3}
    neighbors = {w:[v for v in q if v!=w] for w in p}
    data = ({'L':p,'R':q},{'L':bound.neighbor_sum(p,neighbors),'R':bound.neighbor_sum(q,neighbors)},
            {('L','R'):(1-bound.inner(p,q),bound.inner(p,q))},neighbors,{})
    tab = centered.pair_table('L','R',data,False,False)
    for a in p:
        s,roof,k,col = decompose(tab,a,[.3,.2])
        dense = fsum(v*(roof-fsum(w*c[b] for w,c in zip(k,col,strict=True))) for b,v in q.items())
        assert abs(sum(s)+dense-1)<1e-14
        for b in q:
            d = roof-fsum(w*c[b] for w,c in zip(k,col,strict=True))+k[int(a==b)]
            r,c,m,u,_ = tab
            v = 1+fsum(w*centered.centered((a!=b)==(i==0),r[i][a],c[i][b],m[i],u[i])
                       for i,w in enumerate((.3,.2)))
            assert abs(d-v)<1e-14


def run_once(path,digest,param,param_digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(paths={param:param_digest,path:digest}))
            consumed.append(param)
            lam = parameters(param,param_digest,owned)
            checkpoint(dict(stage='FROZEN_PARAMETERS_READ',count=len(lam)))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),lam,split,folds,audit,budget,checkpoint,owned)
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
    param = out+'/invented_parameters.json'
    base.write(param,dict(outcome='OWNED',audit='PASS',protected_passes=0,
        parameters={str(k):dict(qualified=True,models={'MIX':[.3,.2]}) for k in range(5)}))
    for audit in (False,True):
        receipt = run_once(path,digest,param,base.sha(param),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] and z['generation']['simulations']['LOCAL'][0]['receipt']['branches']['EDIT']>0
        for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact sparse/dense sampler decomposition','untouched frozen fold weights','geometry-only generation','full invented complete word forecast and replay']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),PARAMS,SOURCE[PARAMS],split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

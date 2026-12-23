"""Compare allocation of latent binary width states at fixed site marginals."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import exp, fsum, log, log1p, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1727 as donors, E1732 as probes

whole,base,page,edits,aligned,encode = donors.whole,donors.base,donors.page,donors.edits,donors.aligned,donors.encode
SOURCE = donors.SOURCE
OUT = 'results/E1735'
REG = 'data/metadata/E1735_registration.json'
PROTOCOL = 'experiments/E1735_WIDTH_STATE_PLACEMENT_PROTOCOL.md'
CODE = 'tools/E1735.py'
MODES = ('BASE','LINE','PAGE','SCAFFOLD')
GRID = (0.,.25,.5,.75,.9)
METRICS = ('prevalence','probe_rate','same_residual','cross_residual')


def project(records,audit,budget):
    rows = []
    for r in whole.project(records,audit,budget):
        if r['kind'] and r['kind'][1] in (1,2):
            shape,k = r['kind']
            rows.append(r | dict(shape=shape,double=int(k==2),cell=(r['page'],shape,r['role']=='LAST')))
    return rows


def key(row,mode):
    return row[{'LINE':'locus','PAGE':'page','SCAFFOLD':'cell'}[mode]]


def state_prob(p,a):
    delta = a*min(p,1-p)
    return p-delta,p+delta


def log_mix(a,b):
    hi,lo = max(a,b),min(a,b)
    return hi+log1p(exp(lo-hi))-log(2.)


def block_log(items,amplitude,audit):
    if audit:
        low,high,total = 0.,0.,0.
        for y,p in items:
            a,b = state_prob(p,amplitude)
            if not y:
                a,b = 1-a,1-b
            before = log_mix(low,high)
            low += log(a)
            high += log(b)
            total += log_mix(low,high)-before
        return total/log(2.)
    laws = [state_prob(p,amplitude) if y else tuple(1-q for q in state_prob(p,amplitude)) for y,p in items]
    a,b = (fsum(log(p) for p in l) for l in zip(*laws,strict=True))
    return log_mix(a,b)/log(2.)


def group_scores(rows,probs,mode,amplitude,audit):
    block = defaultdict(list)
    n = Counter()
    for r,p in zip(rows,probs,strict=True):
        g = r['group']
        n[g] += 1
        block[g,key(r,mode) if mode!='BASE' else 0].append((r['double'],p))
    values = defaultdict(list)
    for (g,_),rs in block.items():
        if mode=='BASE' or amplitude==0:
            score = fsum(log2(p if y else 1-p) for y,p in rs)
        else:
            score = block_log(rs,amplitude,audit)
        values[g].append(score)
    return {g:(n[g],fsum(v)) for g,v in sorted(values.items())}


def train_amplitudes(rows,audit,budget):
    objective = {m:{a:[] for a in GRID} for m in MODES[1:]}
    folds = sorted({r['fold'] for r in rows})
    for j in folds:
        budget()
        build = [r for r in rows if r['fold']!=j]
        targets = [r for r in rows if r['fold']==j]
        assert not ({r['group'] for r in build}&{r['group'] for r in targets})
        f = donors.fit(build)
        p = [donors.baseline(f,r) for r in targets]
        for m,v in objective.items():
            for a in GRID:
                u = group_scores(targets,p,m,a,audit)
                v[a].extend(s/n for n,s in u.values())
    means = {m:{a:fsum(x)/len(x) for a,x in q.items()} for m,q in objective.items()}
    best = {m:max(q,key=lambda a:(round(q[a],12),-a)) for m,q in means.items()}
    return best,{m:{str(a):x for a,x in q.items()} for m,q in means.items()}


def fit(rows,audit,budget):
    amplitudes,objective = train_amplitudes(rows,audit,budget)
    return dict(base=donors.fit(rows),amplitudes=amplitudes | {'BASE':0.}),dict(amplitudes=amplitudes,objective=objective)


def score(rows,p,amp,seed,audit):
    results = {m:{} for m in MODES}
    for f in sorted({r['fold'] for r in rows}):
        pairs = [(r,x) for r,x in zip(rows,p,strict=True) if r['fold']==f]
        r,q = zip(*pairs,strict=True)
        for m in MODES:
            z = group_scores(r,q,m,amp[f][m],audit)
            assert not (set(z)&set(results[m]))
            results[m].update(z)
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a in MODES[1:]:
        for b in MODES:
            if a==b:
                continue
            rows_ab = [dict(group=g,glyphs=n,gain_bits=v-results[b][g][1]) for g,(n,v) in sorted(results[a].items())]
            contrasts[a+'-'+b] = boot(rows_ab,seed)['summary']
    return dict(contrasts=contrasts,group_scores=results)


def design(rows,records,budget):
    pages = defaultdict(list)
    for i,r in enumerate(rows):
        pages[r['page']].append(i)
    pairs = {'same':[],'cross':[]}
    for indices in pages.values():
        budget()
        for i,j in combinations(indices,2):
            a,b = rows[i],rows[j]
            if a['locus']==b['locus']:
                continue
            if a['cell']==b['cell']:
                pairs['same'].append((i,j))
            elif a['shape']!=b['shape']:
                pairs['cross'].append((i,j))
    _,early = probes.partition(records,set(records))
    by_cell = {}
    query = []
    for i,r in enumerate(rows):
        if r['locus'] in early:
            by_cell.setdefault(r['cell'],i)
        elif r['cell'] in by_cell:
            query.append((by_cell[r['cell']],i))
    return pairs,query


def absolute(rows,probabilities,amp,pairs,queries,seed,budget):
    groups = sorted({r['group'] for r in rows})
    gi = np.array([groups.index(r['group']) for r in rows])
    n = len(groups)
    targets = np.array(probabilities)
    vectors = {k:np.array(rs,dtype=int).reshape((-1,2)) for k,rs in pairs.items()}
    probe = np.array(queries,dtype=int).reshape((-1,2))
    def avg(xs,index):
        count = np.bincount(index,minlength=n)
        group = count>0
        total = np.bincount(index,weights=xs,minlength=n)
        return float(np.mean(total[group]/count[group])) if np.any(group) else None
    def measure(values):
        delta = values-targets
        selected = probe[values[probe[:,0]]==0,1]
        residual = [avg(delta[v[:,0]]*delta[v[:,1]],gi[v[:,0]]) for v in vectors.values()]
        return dict(metrics=dict(zip(METRICS,(avg(values,gi),avg(values[selected],gi[selected]),*residual),strict=True)),
                    probe_units=len(selected),probe_groups=len(set(gi[selected])))
    observed = measure(np.array([r['double'] for r in rows]))
    sims,hashes = {m:[] for m in MODES},{m:[] for m in MODES}
    for j in range(39):
        budget()
        uniform = Random(seed+100*j)
        u = [uniform.random() for _ in rows]
        for k,m in enumerate(MODES):
            rng = Random(seed+100*j+k+1)
            latent = {}
            realized = []
            for i,r in enumerate(rows):
                p = probabilities[i]
                if m!='BASE':
                    slot = key(r,m)
                    if slot not in latent:
                        latent[slot] = rng.randrange(2)
                    p = state_prob(p,amp[r['fold']][m])[latent[slot]]
                realized.append(int(u[i]<p))
            sims[m].append(measure(np.array(realized)))
            hashes[m].append(sha256(bytes(realized)).hexdigest())
    out = {}
    for m,ds in sims.items():
        support = all(d['probe_units']>=25 and d['probe_groups']>=8 for d in [observed,*ds])
        summary = {}
        for k,tol in zip(METRICS,(.05,.10,.03,.03),strict=True):
            x = observed['metrics'][k]
            vals = [q['metrics'][k] for q in ds]
            if x is None or any(v is None for v in vals):
                summary[k] = dict(passes=False)
            else:
                lo,mid,hi = min(vals),median(vals),max(vals)
                summary[k] = dict(minimum=lo,median=mid,maximum=hi,passes=lo<=x<=hi and abs(x-mid)<=tol)
        out[m] = dict(probe_support=support,metrics=summary,joint=support and all(q['passes'] for q in summary.values()))
    return dict(native=observed,summary=out,draws=sims,hashes=hashes)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = project(recs,audit,budget)
        pairs,queries = design(rows,recs,budget)
        groups = len({r['group'] for r in rows})
        ng = len({rows[a]['group'] for a,_ in pairs['same']})
        support = dict(targets=len(rows),groups=groups,same_pairs=len(pairs['same']),same_groups=ng,cross_pairs=len(pairs['cross']),
                       passes=len(rows)>=500 and groups>=20 and len(pairs['same'])>=100 and ng>=12)
        out = dict(support=support)
        if support['passes']:
            fits,training = {},{}
            for f in sorted({r['fold'] for r in rows}):
                budget()
                build = [r for r in rows if r['fold']!=f]
                assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==f})
                fits[f],training[str(f)] = fit(build,audit,budget)
            p = [donors.baseline(fits[r['fold']]['base'],r) for r in rows]
            amp = {f:r['amplitudes'] for f,r in fits.items()}
            forecasts = score(rows,p,amp,1735000+100*i,audit)
            generation = absolute(rows,p,amp,pairs,queries,1735100+10000*i,budget)
            identity = [[r['locus'],r['i'],r['group'],r['cell'],r['double'],x] for r,x in zip(rows,p,strict=True)]
            out.update(forecasts=forecasts,generation=generation,training=training,identity_sha=sha256(encode(identity)).hexdigest())
        views[v] = out
        checkpoint(dict(view=v,support=support))
    supported = all(z['support']['passes'] for z in views.values())
    winners = [m for m in MODES[1:] if supported and all(t['mean']>.01 and t['low']>1e-10 for z in views.values()
               for t in (z['forecasts']['contrasts'][m+'-'+b] for b in MODES if b!=m))]
    joint = [m for m in MODES if supported and all(z['generation']['summary'][m]['joint'] for z in views.values())]
    status = winners[0]+'_ADVANTAGE' if winners else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    return dict(outcome=status,decision=dict(score=status,joint_generation=joint),views=views,source_policy_counts=policy)


def qualify():
    p = (.2,.5,.8)
    for a in GRID:
        assert all(abs(sum(state_prob(x,a))/2-x)<1e-14 for x in p)
        probabilities = []
        for bits in product((0,1),repeat=len(p)):
            data = list(zip(bits,p,strict=True))
            x,y = (block_log(data,a,t) for t in (False,True))
            assert abs(x-y)<1e-13
            probabilities.append(2**x)
        assert abs(fsum(probabilities)-1)<1e-13
    shared = block_log([(1,.5),(1,.5)],.9,False)
    mixed = block_log([(1,.5),(0,.5)],.9,False)
    assert shared>-2>mixed


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for r,split,folds in whole.fixture():
        words = list(r['tokens'])
        p = r['locus_id'].rsplit('.',1)[0]
        y = bool(int(sha256(p.encode()).hexdigest()[:4],16)%2)
        words[2:4] = ['daiin','toir'] if y else ['dain','toiir']
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield r | dict(tokens=words,units=units,spans=spans),split,folds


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
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='SCAFFOLD_ADVANTAGE'
    assert all(len(z['generation']['hashes']['BASE'])==39 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact marginal and finite normalization','batch and sequential integration',
                'planted scaffold sharing','full nested fits, probe simulation and audit']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

"""Match the full marginal state distribution while changing shared scope."""
from collections import defaultdict
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import product
from math import fsum, log, log2, sqrt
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
from tools import E1735 as prior

whole,base,page,edits,aligned,encode = prior.whole,prior.base,prior.page,prior.edits,prior.aligned,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1736'
REG = 'data/metadata/E1736_registration.json'
PROTOCOL = 'experiments/E1736_LAYERED_WIDTH_STATE_PROTOCOL.md'
CODE = 'tools/E1736.py'
MODES = ('BASE','PAGE','SCAFFOLD','LAYERED')
STRENGTH = .60/sqrt(2.)
SIGNS = (-1,1)


def term(p,y,a,b):
    q = p+STRENGTH*min(p,1-p)*(a+b)
    return q if y else 1-q


def page_log(cells,audit):
    if audit:
        with localcontext() as context:
            context.prec = 45
            one,two = Decimal(1),Decimal(2)
            strength = Decimal('.60')/two.sqrt()
            values = [[(Decimal(str(p)),y) for p,y in rs] for rs in cells]
            def density(rs,a,b):
                out = one
                for p,y in rs:
                    q = p+strength*min(p,one-p)*(a+b)
                    out *= q if y else one-q
                return out
            def mixture(rs):
                return sum(density(rs,a,b) for a,b in product(SIGNS,repeat=2))/4
            all_rows = [r for rs in values for r in rs]
            base_law = density(all_rows,-1,1)
            page_law = mixture(all_rows)
            cell_law = one
            layer_law = Decimal(0)
            for rs in values:
                cell_law *= mixture(rs)
            for a in SIGNS:
                conditional = one
                for rs in values:
                    conditional *= sum(density(rs,a,b) for b in SIGNS)/two
                layer_law += conditional/two
            return tuple(float(x.ln()/two.ln()) for x in (base_law,page_law,cell_law,layer_law))
    def density(rs,a,b):
        return fsum(log(term(p,y,a,b)) for p,y in rs)
    def mixture(rs):
        lower = prior.log_mix(*(density(rs,-1,b) for b in SIGNS))
        upper = prior.log_mix(*(density(rs,1,b) for b in SIGNS))
        return prior.log_mix(lower,upper)
    rows = [r for rs in cells for r in rs]
    base_law = density(rows,-1,1)
    page_law = mixture(rows)
    cell_law = fsum(mixture(rs) for rs in cells)
    layer_law = prior.log_mix(*(fsum(prior.log_mix(*(density(rs,a,b) for b in SIGNS)) for rs in cells) for a in SIGNS))
    return tuple(x/log(2.) for x in (base_law,page_law,cell_law,layer_law))


def forecast(rows,p,seed,audit,budget):
    by_page = defaultdict(lambda:defaultdict(list))
    for r,x in zip(rows,p,strict=True):
        by_page[r['group'],r['page']][r['cell']].append((x,r['double']))
    contributions = defaultdict(list)
    for (g,_),cells in sorted(by_page.items()):
        budget()
        contributions[g].append((sum(map(len,cells.values())),page_log(list(cells.values()),audit)))
    groups = {g:(sum(x[0] for x in rs),[fsum(x[1][j] for x in rs) for j in range(4)]) for g,rs in contributions.items()}
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a in range(1,4):
        for b in range(4):
            if a==b:
                continue
            values = [dict(group=g,glyphs=n,gain_bits=x[a]-x[b]) for g,(n,x) in groups.items()]
            contrasts[MODES[a]+'-'+MODES[b]] = boot(values,seed)['summary']
    return dict(contrasts=contrasts,group_scores=groups)


def generation(rows,p,pairs,queries,seed,budget):
    labels = sorted({r['group'] for r in rows})
    gi = np.array([labels.index(r['group']) for r in rows])
    n = len(labels)
    p = np.array(p)
    scale = STRENGTH*np.minimum(p,1-p)
    pairs = [np.array(x,dtype=int).reshape((-1,2)) for x in pairs.values()]
    q = np.array(queries,dtype=int).reshape((-1,2))
    pages = sorted({r['page'] for r in rows})
    cells = sorted({r['cell'] for r in rows})
    pi = np.array([pages.index(r['page']) for r in rows])
    ci = np.array([cells.index(r['cell']) for r in rows])
    def avg(x,index):
        n_g = np.bincount(index,minlength=n)
        s_g = np.bincount(index,weights=x,minlength=n)
        active = n_g>0
        return float(np.mean(s_g[active]/n_g[active])) if np.any(active) else None
    def measured(values):
        d = values-p
        t = q[values[q[:,0]]==0,1]
        residual = [avg(d[x[:,0]]*d[x[:,1]],gi[x[:,0]]) for x in pairs]
        return dict(metrics=dict(zip(prior.METRICS,(avg(values,gi),avg(values[t],gi[t]),*residual),strict=True)),
                    probe_units=len(t),probe_groups=len(set(gi[t])))
    actual = measured(np.array([r['double'] for r in rows]))
    results,hashes = {m:[] for m in MODES},{m:[] for m in MODES}
    for i in range(39):
        budget()
        rng = Random(seed+i)
        u = np.array([rng.random() for _ in rows])
        pa,pb = (np.array([rng.choice(SIGNS) for _ in pages])[pi] for _ in SIGNS)
        ca,cb = (np.array([rng.choice(SIGNS) for _ in cells])[ci] for _ in SIGNS)
        forecasts = (p,p+scale*(pa+pb),p+scale*(ca+cb),p+scale*(pa+cb))
        for m,x in zip(MODES,forecasts,strict=True):
            y = (u<x).astype(np.uint8)
            hashes[m].append(sha256(y.tobytes()).hexdigest())
            results[m].append(measured(y))
    summary = {}
    for m,ds in results.items():
        support = all(z['probe_units']>=25 and z['probe_groups']>=8 for z in [actual,*ds])
        out = {}
        for k,tol in zip(prior.METRICS,(.05,.10,.03,.03),strict=True):
            t = actual['metrics'][k]
            vals = [z['metrics'][k] for z in ds]
            if t is None or any(v is None for v in vals):
                out[k] = dict(passes=False)
            else:
                lo,mid,hi = min(vals),median(vals),max(vals)
                out[k] = dict(minimum=lo,median=mid,maximum=hi,passes=lo<=t<=hi and abs(t-mid)<=tol)
        summary[m] = dict(probe_support=support,metrics=out,joint=support and all(x['passes'] for x in out.values()))
    return dict(native=actual,summary=summary,draws=results,hashes=hashes)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = prior.project(recs,audit,budget)
        pairs,query = prior.design(rows,recs,budget)
        gs = {r['group'] for r in rows}
        same = {rows[a]['group'] for a,_ in pairs['same']}
        supported = len(rows)>=500 and len(gs)>=20 and len(pairs['same'])>=100 and len(same)>=12
        support = dict(targets=len(rows),groups=len(gs),same_pairs=len(pairs['same']),same_groups=len(same),passes=supported)
        out = dict(support=support)
        if supported:
            fits = {}
            for f in sorted({r['fold'] for r in rows}):
                build = [r for r in rows if r['fold']!=f]
                assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==f})
                fits[f] = prior.donors.fit(build)
            p = [prior.donors.baseline(fits[r['fold']],r) for r in rows]
            scores = forecast(rows,p,1736000+100*i,audit,budget)
            gen = generation(rows,p,pairs,query,1736100+10000*i,budget)
            out.update(forecasts=scores,generation=gen,site_sha=sha256(encode(p)).hexdigest())
        views[v] = out
        checkpoint(dict(view=v,support=support))
    supported = all(z['support']['passes'] for z in views.values())
    winner = [m for m in MODES[1:] if supported and all(t['mean']>.01 and t['low']>1e-10 for z in views.values()
              for t in (z['forecasts']['contrasts'][m+'-'+b] for b in MODES if b!=m))]
    joint = [m for m in MODES if supported and all(z['generation']['summary'][m]['joint'] for z in views.values())]
    status = winner[0]+'_ADVANTAGE' if winner else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    return dict(outcome=status,decision=dict(score=status,joint_generation=joint),views=views,source_policy_counts=policy)


def qualify():
    for y in product((0,1),repeat=3):
        rows = list(zip((.2,.4,.8),y,strict=True))
        a,b = (page_log([rows],flag) for flag in (False,True))
        assert max(a[1:])-min(a[1:])<1e-13
        assert max(abs(x-z) for x,z in zip(a,b,strict=True))<1e-13
    total = [0.]*4
    for a,b,c in product((0,1),repeat=3):
        p = page_log([[(.4,a),(.6,b)],[(.7,c)]],False)
        for j,x in enumerate(p):
            total[j] += 2**x
    assert max(abs(x-1) for x in total)<1e-13
    base_,p,s,l = page_log([[(.5,1)],[(.5,1)]],True)
    assert abs(base_-s)<1e-13 and p>l>s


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
        for r,split,folds in prior.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support']['passes'] and len(z['generation']['hashes']['LAYERED'])==39 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['matched complete within-cell probabilities','different cross-cell association',
                'exhaustive joint normalization','independent decimal arithmetic and full replay']))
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

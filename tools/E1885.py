"""Measure joint line adequacy under independent mixed spelling."""
from collections import Counter, defaultdict
from hashlib import sha256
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
from tools import E1870 as roles

base,page,edits,aligned,encode = roles.base,roles.page,roles.edits,roles.aligned,roles.encode
fused,spelling,effects = roles.fused,roles.spelling,roles.effects
mix = roles.mix
SOURCE = mix.SOURCE
OUT = 'results/E1885'
REG = 'data/metadata/E1885_registration.json'
PROTOCOL = 'experiments/E1885_MIXED_SPELLING_LINE_ADEQUACY_PROTOCOL.md'
CODE = 'tools/E1885.py'
LAWS = mix.LAWS
PANELS = ('ALL','BODY','FINAL','NOVEL_BODY','NOVEL_FINAL')
CONTRASTS = ((3,0),(3,1),(3,2),(1,0),(2,0))
LIMITS = spelling.LIMITS|dict(novel_body=.05,whole_cut_among_novel=.05)
fixture = roles.fixture


def score(groups,seed,audit):
    out = {}
    for j,panel in enumerate(PANELS):
        means,count = {},0
        for g,rr in groups.items():
            rows = [z for final,novel,z in rr if panel=='ALL' or (
                final==panel.endswith('FINAL') and (novel or not panel.startswith('NOVEL')))]
            if rows:
                means[g] = [fsum(z)/len(z) for z in zip(*rows,strict=True)]
                count += len(rows)
        comparisons = {}
        if len(means)>=2:
            for i,(a,b) in enumerate(CONTRASTS):
                z,_ = effects.effect({g:r[a]-r[b] for g,r in means.items()},seed+len(CONTRASTS)*j+i,audit)
                comparisons[LAWS[a]+'_'+LAWS[b]] = z|dict(passes=min(z['mean'],*z['deletion'])>.025 and z['range'][0]>0)
        out[panel] = dict(groups=len(means),words=count,contrasts=comparisons)
    return out


def metrics(geo,order,words,stocks,laws,audit):
    z = spelling.metrics(geo,order,words,stocks,audit)
    body,final = defaultdict(Counter),defaultdict(Counter)
    for r,w in zip(geo,words,strict=True):
        g,f = r['group'],r['fold']
        novel = w not in stocks[f]
        if r['role']==2:
            if novel:
                final[g]['novel'] += 1
                final[g]['cut'] += laws[f].decompose(w)
        else:
            body[g]['all'] += 1
            body[g]['novel'] += novel
    x = [c['novel']/c['all'] for c in body.values() if c['all']]
    y = [c['cut']/c['novel'] for c in final.values() if c['novel']]
    return z|dict(novel_body=fsum(x)/len(x) if x else None,
                  whole_cut_among_novel=fsum(y)/len(y) if y else None)


def generate(geo,words,laws,weights,stocks,audit,budget,checkpoint,seed,view):
    order = spelling.blocks(geo)
    observed = metrics(geo,order,words,stocks,laws,audit)
    simulations = {m:[] for m in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            sampled = []
            for i,r in enumerate(geo):
                if i%1000==0:
                    budget()
                f = r['fold']
                w = laws[f].draw(r['width'],m,weights[f][m-1] if m else 0,rng)
                assert len(w)==r['width']
                sampled.append(w)
            simulations[name].append(dict(metrics=metrics(geo,order,sampled,stocks,laws,audit),
                                          sha=sha256(encode(sampled)).hexdigest()))
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,rows in simulations.items():
        summary[name] = {}
        for k,tol in LIMITS.items():
            values = [r['metrics'][k] for r in rows]
            if observed[k] is None or any(x is None for x in values):
                summary[name][k] = dict(passes=False)
                continue
            lo,mid,hi = min(values),median(values),max(values)
            summary[name][k] = dict(low=lo,median=mid,high=hi,passes=lo<=observed[k]<=hi and abs(mid-observed[k])<=tol)
    return dict(observed=observed,simulations=simulations,summary=summary)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        groups = defaultdict(list)
        words = [None]*len(rows)
        laws,weights,stocks,training = {},{},{},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            query = [j for j,r in enumerate(rows) if r['fold']==held]
            assert not ({r['group'] for r in train}&{rows[j]['group'] for j in query})
            tuning = roles.tune(train,audit,budget)
            weights[held] = [t['weight'] for t in tuning]
            law = laws[held] = mix.MixtureLaw(train,audit)
            sh = law.shared
            vocab = {w for z in lines.values() if z['fold']!=held for w in z['tokens']}
            stocks[held] = {sh.convert(w) for w in vocab if all(s in sh.alphabet for s in w)}
            for j in query:
                r = rows[j]
                w = r['word']
                b,*parts = law.probabilities(w)
                scores = [log2(b),*(log2(fused.mix(b,p,t)) for p,t in zip(parts,weights[held],strict=True))]
                groups[r['group']].append((r['role']==2,r['novel'],scores))
                words[j] = sh.convert(w)
            training[str(held)] = dict(fit=len(train),query=len(query),tuning=tuning)
            checkpoint(dict(view=v,fold=held,query=len(query),weights=weights[held]))
        seed = 1885000+100*i
        scores = score(groups,seed,audit)
        generation = generate(geo,words,laws,weights,stocks,audit,budget,checkpoint,seed+40,v)
        panels = [scores['NOVEL_'+k] for k in ('FINAL','BODY')]
        support = all(z['groups']>=25 and z['words']>=n for z,n in zip(panels,(200,400),strict=True))
        forecast_pass = support and all(z['contrasts']['MIX_'+n]['passes'] for z in panels for n in ('BASE','WHOLE','EDGE'))
        joint = all(x['passes'] for x in generation['summary']['MIX'].values())
        views[v] = dict(forecast=scores,generation=generation,training=training,support=support,
                       forecast_pass=forecast_pass,joint_generation=joint,
                       geometry_sha=sha256(encode(geo)).hexdigest())
    state = 'UNASSESSABLE'
    if all(v['support'] for v in views.values()):
        forecast = all(v['forecast_pass'] for v in views.values())
        generation = all(v['joint_generation'] for v in views.values())
        state = 'JOINT' if forecast and generation else 'FORECAST_ONLY' if forecast else 'OPEN'
    return dict(outcome='MIXED_LINE_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    geo = [dict(page='p',group='g',locus=l,index=i,fold=0,role=2 if i==2 else 0,width=1)
           for l in ('a','b') for i in (1,2)]
    words = [(0,),(1,),(1,),(0,)]
    order = spelling.blocks(geo)
    class Toy:
        def decompose(self,w):
            return False
    for audit in (False,True):
        z = metrics(geo,order,words,{0:{(0,)}},{0:Toy()},audit)
        assert z==dict(novel_final=.5,novel_body=.5,whole_cut_among_novel=0.,
                       adjacent_edit=1.,cross_role_exact=1.)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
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
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['forecast']['ALL']['words']>=(5000 if name.startswith('ZL') else 12676)
            assert len(p['generation']['simulations']['BASE'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact full-line recurrence metrics','paired geometry and independent mixture sampling','nested equal-role folds and source isolation','both full-size invented phases']))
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
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

"""Test a fixed mixture of whole words and proper word edges."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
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
from tools import E1868 as edge

fused = edge.fused

base,page,edits,aligned,encode = fused.base,fused.page,fused.edits,fused.aligned,fused.encode
spelling,effects = fused.spelling,fused.effects
SOURCE = fused.SOURCE
OUT = 'results/E1869'
REG = 'data/metadata/E1869_registration.json'
PROTOCOL = 'experiments/E1869_MIXED_WHOLE_AND_EDGE_PROTOCOL.md'
CODE = 'tools/E1869.py'
LAWS = ('BASE','WHOLE','EDGE','MIX')
CONTRASTS = ((1,0),(2,0),(1,2),(2,1),(3,0),(3,1),(3,2))
PANELS = ('NOVEL_FINAL','FINAL','NOVEL_WITH_WHOLE_CUT','NOVEL_WITHOUT_WHOLE_CUT')
LIMITS = dict(novel_final=.05,whole_cut_among_novel=.05)
fixture = fused.fixture


class MixtureLaw(edge.EdgeLaw):
    def probabilities(self,word):
        b,whole,fragment = super().probabilities(word)
        return b,whole,fragment,(whole+fragment)/2 if whole is not None else None

    def draw(self,n,m,weight,rng):
        return super().draw(n,1+rng.randrange(2) if m==3 else m,weight,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(list) for _ in range(3)]
    for fold in sorted({r['fold'] for r in rows}):
        budget()
        fit = [r for r in rows if r['fold']!=fold]
        test = [r for r in rows if r['fold']==fold and r['role']==2]
        assert not ({r['group'] for r in fit}&{r['group'] for r in test})
        law = MixtureLaw(fit,audit)
        for i,r in enumerate(test):
            if i%100==0:
                budget()
            b,*parts = law.probabilities(r['word'])
            for t,p in zip(collected,parts,strict=True):
                t[r['group']].append([log2(fused.mix(b,p,w)) for w in fused.GRID])
    out = []
    for t in collected:
        scores = [fsum(fsum(a[j] for a in z)/len(z) for z in t.values())/len(t) for j in range(len(fused.GRID))]
        w = next(w for w,s in zip(fused.GRID,scores,strict=True) if s>=max(scores)-1e-12)
        out.append(dict(weight=w,scores=scores,groups=len(t),finals=sum(map(len,t.values()))))
    return out


def score(groups,seed,audit):
    tests = {
        'NOVEL_FINAL':lambda n,w:n,
        'FINAL':lambda n,w:True,
        'NOVEL_WITH_WHOLE_CUT':lambda n,w:n and w,
        'NOVEL_WITHOUT_WHOLE_CUT':lambda n,w:n and not w,
    }
    out = {}
    for j,k in enumerate(PANELS):
        values,n = {},0
        for g,rows in groups.items():
            z = [x for novel,whole,x in rows if tests[k](novel,whole)]
            if z:
                values[g] = [fsum(a)/len(a) for a in zip(*z,strict=True)]
                n += len(z)
        contrasts = {}
        if len(values)>=2:
            for i,(a,b) in enumerate(CONTRASTS):
                s,_ = effects.effect({g:x[a]-x[b] for g,x in values.items()},seed+len(CONTRASTS)*j+i,audit)
                contrasts[LAWS[a]+'_'+LAWS[b]] = s|dict(passes=min(s['mean'],*s['deletion'])>.025 and s['range'][0]>0)
        out[k] = dict(groups=len(values),words=n,contrasts=contrasts)
    return out


def generate(query,laws,weights,stocks,budget,checkpoint,seed,view):
    def metrics(words):
        counts = defaultdict(Counter)
        for (g,f,_),w in zip(query,words,strict=True):
            c = counts[g]
            c['all'] += 1
            if w not in stocks[f]:
                c['novel'] += 1
                c['whole'] += laws[f].decompose(w)
        novelty = [c['novel']/c['all'] for c in counts.values()]
        cuts = [c['whole']/c['novel'] for c in counts.values() if c['novel']]
        return dict(novel_final=fsum(novelty)/len(novelty),whole_cut_among_novel=fsum(cuts)/len(cuts) if cuts else None)

    observed = metrics([w for _,_,w in query])
    cohorts = {m:[] for m in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            words = [laws[f].draw(len(w),m,weights[f][m-1] if m else 0,rng) for _,f,w in query]
            cohorts[name].append(dict(metrics=metrics(words),sha=sha256(encode(words)).hexdigest()))
            budget()
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,z in cohorts.items():
        summary[name] = {}
        for k,tol in LIMITS.items():
            values = [v['metrics'][k] for v in z]
            if observed[k] is None or any(v is None for v in values):
                summary[name][k] = dict(passes=False)
                continue
            a,b,c = min(values),median(values),max(values)
            summary[name][k] = dict(low=a,median=b,high=c,passes=a<=observed[k]<=c and abs(b-observed[k])<=tol)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        laws,weights,stocks,training = {},{},{},{}
        groups,query,eligibility = defaultdict(list),[],Counter()
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held and r['role']==2]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            tuned = tune(train,audit,budget)
            weights[held] = [z['weight'] for z in tuned]
            law = laws[held] = MixtureLaw(train,audit)
            sh = law.shared
            stocks[held] = {sh.convert(w) for z in lines.values() if z['fold']!=held for w in z['tokens']
                            if all(s in sh.alphabet for s in w)}
            for r in test:
                w = sh.convert(r['word'])
                b,*parts = law.probabilities(r['word'])
                p = [b,*(fused.mix(b,x,t) for x,t in zip(parts,weights[held],strict=True))]
                groups[r['group']].append((r['novel'],law.decompose(w),[log2(x) for x in p]))
                query.append((r['group'],held,w))
                if r['novel']:
                    eligibility['novel_edge_supported'] += law.edge_supported(len(w))
                    eligibility['novel_cut_supported'] += bool(law.cuts(len(w))[0])
            training[str(held)] = dict(fit=len(train),query=len(test),tuning=tuned)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held]))
        seed = 1869000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        q = forecast['NOVEL_FINAL']
        support = q['groups']>=25 and q['words']>=200 and eligibility['novel_edge_supported']>=100
        score_pass = support and all(q['contrasts']['MIX_'+k]['passes'] for k in ('BASE','WHOLE','EDGE'))
        score_pass = score_pass and all(forecast['FINAL']['contrasts']['MIX_'+k]['mean']>=-.025 for k in ('WHOLE','EDGE'))
        generation_pass = all(a['passes'] for a in generation['summary']['MIX'].values())
        views[v] = dict(forecast=forecast,generation=generation,training=training,support=support,
                        decisions=dict(score=score_pass,generation=generation_pass),eligibility=dict(eligibility))
    state = 'UNASSESSABLE'
    if all(x['support'] for x in views.values()):
        score_pass = all(x['decisions']['score'] for x in views.values())
        generation_pass = all(x['decisions']['generation'] for x in views.values())
        state = 'JOINT' if score_pass and generation_pass else 'FORECAST_ONLY' if score_pass else 'OPEN'
    return dict(outcome='MIXED_EDGE_FUSION_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    edge.qualify()
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate([('a','b','ab'),('b','b','aa')]) for i,w in enumerate(z)]
    for audit in (False,True):
        model = MixtureLaw(rows,audit)
        a,b = (model.shared.convert(w)[0] for w in ('a','b'))
        for n in range(1,6):
            if not model.cuts(n)[0]:
                assert model.probabilities('a'*n)[1:]==(None,None,None)
                continue
            masses = {w:(sum(model.branch(w))/2) for w in product((a,b),repeat=n)}
            assert abs(fsum(masses.values())-1)<1e-12
            for w,expect in masses.items():
                word = ''.join('a' if c==a else 'b' for c in w)
                assert model.probabilities(word)[3]==expect
            rng = Random(1869)
            draws = Counter(model.draw(n,3,1,rng) for _ in range(7000))
            assert all(abs(draws[w]/7000-p)<.025 for w,p in masses.items())
        _,whole,part,mix = model.probabilities('ba')
        assert whole>mix>part==0
        _,whole,part,mix = model.probabilities('ab')
        assert part>mix>whole>0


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
            assert p['forecast']['FINAL']['words']>=(682 if name.startswith('ZL') else 1575)
            assert len(p['generation']['simulations']['MIX'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact normalized component mixture','separate support and width fallback','nested folds and mixture sampling','both full-size invented phases']))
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

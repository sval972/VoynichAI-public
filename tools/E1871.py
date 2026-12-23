"""Compare central omission with independent edges at matched marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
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
from tools import E1868 as edge, E1870 as roles

fused = edge.fused

base,page,edits,aligned,encode = fused.base,fused.page,fused.edits,fused.aligned,fused.encode
spelling,effects = fused.spelling,fused.effects
SOURCE = fused.SOURCE
OUT = 'results/E1871'
REG = 'data/metadata/E1871_registration.json'
PROTOCOL = 'experiments/E1871_SAME_PARENT_MIDDLE_OMISSION_PROTOCOL.md'
CODE = 'tools/E1871.py'
LAWS = ('BASE','EDGE','SAME','INDEPENDENT')
CONTRASTS = ((1,0),(2,0),(3,0),(2,3),(3,2),(2,1),(3,1))
PANELS = ('NOVEL_FINAL','FINAL','NOVEL_BODY','BODY')
LIMITS = dict(novel_final=.05,same_parent_among_novel=.05)
fixture = fused.fixture


class ParentLaw(edge.EdgeLaw):
    def __init__(self,rows,audit):
        super().__init__(rows,audit)
        self.parent_stock = {}
        self.fragments = {}
        self.cache = {}

    def parents(self,n):
        if n not in self.parent_stock:
            counts = Counter({w:c for w,c in self.parts.words.items() if len(w)>n})
            self.parent_stock[n] = counts,counts.total(),fused.table(counts)
        return self.parent_stock[n]

    def tables(self,n,j):
        key = n,j
        if key not in self.fragments:
            p,s,same = Counter(),Counter(),Counter()
            k = n-j
            for w,c in self.parents(n)[0].items():
                a,b = w[:j],w[-k:]
                p[a] += c
                s[b] += c
                same[(a,b) if self.audit else a+b] += c
            self.fragments[key] = p,s,same
        return self.fragments[key]

    def can_omit(self,w):
        n = len(w)
        if not self.parents(n)[1]:
            return False
        return any(self.tables(n,j)[2][(w[:j],w[j:]) if self.audit else w] for j in self.cuts(n)[0])

    def probabilities(self,word):
        w = self.shared.convert(word)
        b = self.law.probs(word)[0]
        if w not in self.cache:
            n = len(w)
            cuts,_ = self.cuts(n)
            _,original = self.branch(w)
            if original is None or not self.parents(n)[1]:
                self.cache[w] = original,original,original
            else:
                den = self.parents(n)[1]
                total = self.parts.convolution[2][n]
                both = [[],[]]
                for j,c in cuts.items():
                    p,s,same = self.tables(n,j)
                    a,z = w[:j],w[j:]
                    joint = same[(a,z) if self.audit else w]
                    left,right = p[a],s[z]
                    if self.audit:
                        both[0].append(F(c,total)*F(joint,den))
                        both[1].append(F(c,total)*F(left,den)*F(right,den))
                    else:
                        both[0].append(c*joint/(total*den))
                        both[1].append(c*left*right/(total*den**2))
                self.cache[w] = original,*(float(sum(a)) if self.audit else fsum(a) for a in both)
        return b,*self.cache[w]

    def draw(self,n,m,weight,rng):
        if m<2 or not self.parents(n)[1]:
            return super().draw(n,min(2,2*m),weight,rng)
        cuts,table = self.cuts(n)
        if cuts and rng.random()<weight:
            j = fused.draw(table,rng)
            stock = self.parents(n)[2]
            a = fused.draw(stock,rng)
            b = a if m==2 else fused.draw(stock,rng)
            return a[:j]+b[-(n-j):]
        return self.shared.sample(n,2,0,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(lambda:[[],[]]) for _ in range(3)]
    for f in sorted({r['fold'] for r in rows}):
        budget()
        fit = [r for r in rows if r['fold']!=f]
        test = [r for r in rows if r['fold']==f]
        assert not ({r['group'] for r in fit}&{r['group'] for r in test})
        model = ParentLaw(fit,audit)
        for i,r in enumerate(test):
            if i%100==0:
                budget()
            b,*parts = model.probabilities(r['word'])
            for z,p in zip(collected,parts,strict=True):
                z[r['group']][int(r['role']==2)].append([log2(fused.mix(b,p,w)) for w in fused.GRID])
    out = []
    for z in collected:
        means = [roles.role_balance(z,i,audit) for i in range(len(fused.GRID))]
        scores = [v for v,_ in means]
        weight = next(w for w,v in zip(fused.GRID,scores,strict=True) if v>=max(scores)-1e-12)
        out.append(dict(weight=weight,scores=scores,groups=means[0][1]))
    return out


def score(groups,seed,audit):
    out = {}
    for j,panel in enumerate(PANELS):
        final = 'FINAL' in panel
        novel = panel.startswith('NOVEL')
        means,counts = {},{}
        for g,rows in groups.items():
            z = [(q,s) for r,n,q,s in rows if r==final and (n or not novel)]
            if z:
                means[g] = [fsum(x)/len(x) for x in zip(*(a for _,a in z),strict=True)]
                counts[g] = len(z),sum(q for q,_ in z)
        contrasts,capacity = {},None
        n = sum(t for t,_ in counts.values())
        if len(means)>=2:
            for i,(a,b) in enumerate(CONTRASTS):
                stats,_ = effects.effect({g:v[a]-v[b] for g,v in means.items()},seed+8*j+i,audit)
                contrasts[LAWS[a]+'_'+LAWS[b]] = stats|dict(passes=min(stats['mean'],*stats['deletion'])>.025 and stats['range'][0]>0)
            bounds,_ = effects.effect({g:b/a for g,(a,b) in counts.items()},seed+8*j+7,audit)
            count = sum(b for _,b in counts.values())
            pooled = count/n
            excluded = len(means)>=25 and n>=200 and max(pooled,bounds['mean'],*bounds['deletion'],bounds['range'][1])<.5
            capacity = bounds|dict(count=count,pooled=pooled,majority_excluded=excluded)
        out[panel] = dict(groups=len(means),words=n,contrasts=contrasts,capacity=capacity)
    return out


def generate(query,laws,weights,stocks,budget,checkpoint,seed,view):
    def metrics(words):
        counts = defaultdict(Counter)
        for (g,f,_),w in zip(query,words,strict=True):
            c = counts[g]
            c['all'] += 1
            if w not in stocks[f]:
                c['novel'] += 1
                c['whole'] += laws[f].can_omit(w)
        novelty = [c['novel']/c['all'] for c in counts.values()]
        cuts = [c['whole']/c['novel'] for c in counts.values() if c['novel']]
        return dict(novel_final=fsum(novelty)/len(novelty),same_parent_among_novel=fsum(cuts)/len(cuts) if cuts else None)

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
        groups,query = defaultdict(list),[]
        supported = 0
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            tuned = tune(train,audit,budget)
            weights[held] = [z['weight'] for z in tuned]
            law = laws[held] = ParentLaw(train,audit)
            sh = law.shared
            stocks[held] = {sh.convert(w) for z in lines.values() if z['fold']!=held for w in z['tokens']
                            if all(s in sh.alphabet for s in w)}
            for i,r in enumerate(test):
                if i%250==0:
                    budget()
                w = sh.convert(r['word'])
                b,*parts = law.probabilities(r['word'])
                p = [b,*(fused.mix(b,x,t) for x,t in zip(parts,weights[held],strict=True))]
                final = r['role']==2
                groups[r['group']].append((final,r['novel'],law.can_omit(w),[log2(x) for x in p]))
                if final:
                    query.append((r['group'],held,w))
                    supported += r['novel'] and bool(law.cuts(len(w))[0] and law.parents(len(w))[1])
            training[str(held)] = dict(fit=len(train),query=len(test),tuning=tuned)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held]))
        seed = 1871000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        q = forecast['NOVEL_FINAL']
        support = q['groups']>=25 and q['words']>=200 and supported>=100
        decisions = {}
        for own,rival in (('SAME','INDEPENDENT'),('INDEPENDENT','SAME')):
            def beats(other):
                name = own+'_'+other
                return q['contrasts'][name]['passes'] and forecast['FINAL']['contrasts'][name]['mean']>=-.025
            decisions[own] = dict(score=support and beats(rival) and q['contrasts'][own+'_BASE']['passes'],
                                  over_edge=support and beats('EDGE'),
                                  generation=all(x['passes'] for x in generation['summary'][own].values()))
        views[v] = dict(forecast=forecast,generation=generation,training=training,support=support,
                        decisions=decisions,novel_supported=supported)
    state = 'OPEN' if all(v['support'] for v in views.values()) else 'UNASSESSABLE'
    if state=='OPEN':
        for law in ('SAME','INDEPENDENT'):
            if all(v['decisions'][law]['score'] for v in views.values()):
                state = law
    caps = [k for k in ('NOVEL_FINAL','NOVEL_BODY') if all(
        v['forecast'][k]['capacity'] and v['forecast'][k]['capacity']['majority_excluded'] for v in views.values())]
    return dict(outcome='MATCHED_PARENT_'+state,decision=dict(status=state,excluded_majority=caps),
                views=views,source_policy_counts=policy)


def qualify():
    lines = [('a','b','axb'),('b','c','byc')]
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate(lines) for i,w in enumerate(z)]
    for audit in (False,True):
        model = ParentLaw(rows,audit)
        a,b,c = (model.shared.convert(w)[0] for w in ('a','b','c'))
        assert model.parents(2)[1]==2 and model.cuts(2)[0]=={1:16}
        p,s,joint = model.tables(2,1)
        assert p=={(a,):1,(b,):1} and s=={(b,):1,(c,):1} and joint.total()==2
        expected = {'ab':(.5,.25),'ac':(0,.25),'bb':(0,.25),'bc':(.5,.25)}
        for w,values in expected.items():
            assert model.probabilities(w)[-2:]==values
            assert model.can_omit(model.shared.convert(w))==bool(values[0])
        for m in (2,3):
            rng = Random(1871)
            count = Counter(model.draw(2,m,1,rng) for _ in range(10000))
            for w,pair in expected.items():
                assert abs(count[model.shared.convert(w)]/10000-pair[m-2])<.025
            assert sum(count.values())==10000
        b,e,s,i = model.probabilities('axbb')
        assert b>0 and e==s==i and e is not None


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
            assert len(p['generation']['simulations']['SAME'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['equal marginals and exact parent provenance','independent arithmetic and missing-parent fallback','nested fold and conditional sampling','both full-size invented phases']))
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

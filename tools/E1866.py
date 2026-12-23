"""Test joint short-piece selection at identical single-piece marginals."""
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
from tools import E1863 as prior

fused,spelling,effects = prior.fused,prior.spelling,prior.effects
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1866'
REG = 'data/metadata/E1866_registration.json'
PROTOCOL = 'experiments/E1866_MATCHED_SHORT_FUSION_PROTOCOL.md'
CODE = 'tools/E1866.py'
LAWS = ('BASE','FREE','ONE','IID','COND')
PANELS = ('NOVEL_FINAL','FINAL','FINAL_WIDTH','FINAL_SPELLING')
CONTRASTS = ((2,3),(3,2),(2,1),(3,1),(2,0),(3,0),(2,4),(3,4),(4,0),(1,0))
LIMITS = dict(mean_width=.25,short_final=.03,long_final=.03,novel_final=.05)
fixture = fused.fixture


class ShortLaw(prior.WidthLaw):
    def __init__(self,rows,audit):
        super().__init__(rows,audit)
        self.p = self.parts.words
        self.q = Counter({w:c for w,c in self.p.items() if len(w)<=2})
        self.support = bool(self.q)
        self.ns = self.p.total(),self.q.total()
        self.qw = Counter()
        for w,c in self.q.items():
            self.qw[len(w)] += c
        self.tables = self.piece_table,fused.table(self.q) if self.q else None
        self.short_width_choices = {}
        self.width_parts = {}
        self.word_parts = {}

    def masses(self,w,left,right):
        if self.audit:
            return sum(F(left[w[:i]],left.total())*F(right[w[i:]],right.total())
                       for i in range(1,len(w)))
        return sum(left[w[:i]]*right[w[i:]] for i in range(1,len(w)))/(self.ns[left is self.q]*self.ns[right is self.q])

    def normalized_parts(self,w):
        if w not in self.word_parts:
            pp = self.masses(w,self.p,self.p)
            one = (self.masses(w,self.p,self.q)+self.masses(w,self.q,self.p))/2
            qq = self.masses(w,self.q,self.q)
            self.word_parts[w] = pp,one,(pp+2*one+qq)/4
        return self.word_parts[w]

    def convolution(self,n):
        if n not in self.width_parts:
            p,q = self.parts.lengths,self.qw
            pp = self.parts.convolution[2][n]/self.ns[0]**2
            one = sum(c*p[n-j] for j,c in q.items())/(self.ns[0]*self.ns[1])
            qq = sum(c*q[n-j] for j,c in q.items())/self.ns[1]**2
            self.width_parts[n] = pp,one,(pp+2*one+qq)/4
        return self.width_parts[n]

    def probability(self,word):
        n = len(word)
        token = self.law.shared.convert(word)
        b = self.law.probs(word)[0]
        width = self.baseline_width(n,2)
        joint = width*b
        if not self.support:
            return joint,width,(joint,)*4,(width,)*4
        widths = self.convolution(n)
        masses = tuple(map(float,self.normalized_parts(token)))
        cond = width*masses[1]/widths[1] if widths[1] else joint
        return joint,width,(*masses,cond),(*widths,width)

    def draw(self,m,weight,rng):
        branch = self.support and m and rng.random()<weight
        if branch and m<=3:
            if m==1:
                types = 0,0
            elif m==2:
                k = rng.randrange(2)
                types = k,1-k
            else:
                types = rng.randrange(2),rng.randrange(2)
            return fused.draw(self.tables[types[0]],rng)+fused.draw(self.tables[types[1]],rng)
        n = self.baseline_draw_width(2,rng)
        if branch and self.convolution(n)[1]:
            if n not in self.short_width_choices:
                self.short_width_choices[n] = fused.table({j:c*self.parts.lengths[n-j] for j,c in self.qw.items()
                                                            if self.parts.lengths[n-j]})
            j = fused.draw(self.short_width_choices[n],rng)
            short = fused.draw(self.parts.word_tables[j],rng)
            other = fused.draw(self.parts.word_tables[n-j],rng)
            return short+other if rng.randrange(2)==0 else other+short
        return self.law.shared.sample(n,2,0,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(list) for _ in range(4)]
    support = True
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=held]
        query = [r for r in rows if r['fold']==held and r['role']==2]
        assert not ({r['group'] for r in train}&{r['group'] for r in query})
        model = ShortLaw(train,audit)
        support &= model.support
        for i,r in enumerate(query):
            if i%100==0:
                budget()
            b,_,parts,_ = model.probability(r['word'])
            for tab,x in zip(collected,parts,strict=True):
                tab[r['group']].append([log2(fused.mix(b,x,t)) for t in fused.GRID])
    scores = [[fsum(fsum(r[k] for r in v)/len(v) for v in tab.values())/len(tab) for k in range(len(fused.GRID))]
              for tab in collected]
    shared = [(a+b)/2 for a,b in zip(scores[1],scores[2],strict=True)]
    objectives = [scores[0],shared,shared,scores[3]]
    def best(values):
        return next(t for t,z in zip(fused.GRID,values,strict=True) if z>=max(values)-1e-12)
    return [best(z) for z in objectives],dict(own_scores=scores,shared_scores=shared,support=support)


def score(groups,seed,audit):
    out = {}
    for j,panel in enumerate(PANELS):
        values,count = {},0
        for g,rows in groups.items():
            selected = []
            for novelty,joint,width in rows:
                if panel=='NOVEL_FINAL' and not novelty:
                    continue
                if panel=='FINAL_WIDTH':
                    selected.append(width)
                elif panel=='FINAL_SPELLING':
                    selected.append([a-b for a,b in zip(joint,width,strict=True)])
                else:
                    selected.append(joint)
            if selected:
                values[g] = [fsum(c)/len(c) for c in zip(*selected,strict=True)]
                count += len(selected)
        results = {}
        for i,(a,b) in enumerate(CONTRASTS):
            z,_ = effects.effect({g:x[a]-x[b] for g,x in values.items()},seed+len(CONTRASTS)*j+i,audit)
            results[LAWS[a]+'_'+LAWS[b]] = z|dict(wins=min(z['mean'],*z['deletion'])>.025 and z['range'][0]>0,
                noninferior=min(z['mean'],*z['deletion'],z['range'][0])>-.05)
        out[panel] = dict(groups=len(values),words=count,contrasts=results)
    for k in out['FINAL']['contrasts']:
        a,b,c = (out[p]['contrasts'][k]['mean'] for p in ('FINAL','FINAL_WIDTH','FINAL_SPELLING'))
        assert abs(a-b-c)<1e-12
    return out


def generate(query,laws,weights,stocks,budget,checkpoint,seed,view):
    def metrics(words):
        groups = defaultdict(list)
        for (g,f,_),w in zip(query,words,strict=True):
            n = len(w)
            groups[g].append((n,n<=3,n>=8,w not in stocks[f]))
        group_means = [[fsum(z)/len(z) for z in zip(*rr,strict=True)] for rr in groups.values()]
        return {k:fsum(z)/len(z) for k,z in zip(LIMITS,zip(*group_means,strict=True),strict=True)}

    observed = metrics([w for _,_,w in query])
    cohorts = {m:[] for m in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            words = [laws[f].draw(m,weights[f][m-1] if m else 0,rng) for _,f,_ in query]
            cohorts[name].append(dict(metrics=metrics(words),sha=sha256(encode(words)).hexdigest()))
            budget()
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,z in cohorts.items():
        summary[name] = {}
        for k,tol in LIMITS.items():
            values = [v['metrics'][k] for v in z]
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
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held and r['role']==2]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            weights[held],receipt = tune(train,audit,budget)
            model = laws[held] = ShortLaw(train,audit)
            sh = model.law.shared
            stocks[held] = {sh.convert(w) for z in lines.values() if z['fold']!=held for w in z['tokens']
                            if all(s in sh.alphabet for s in w)}
            for r in test:
                joint,width,parts,widths = model.probability(r['word'])
                def scores(b,z):
                    return [log2(b),*(log2(fused.mix(b,p,t)) for p,t in zip(z,weights[held],strict=True))]
                groups[r['group']].append((r['novel'],scores(joint,parts),scores(width,widths)))
                query.append((r['group'],held,sh.convert(r['word'])))
            training[str(held)] = receipt|dict(weights=weights[held],query=len(test),
                                               short_observations=model.ns[1],support=receipt['support'] and model.support)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held],short_observations=model.ns[1]))
        seed = 1866000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        main = forecast['NOVEL_FINAL']
        support = main['groups']>=25 and main['words']>=200 and all(t['support'] for t in training.values())
        decisions = {}
        for own,rival in (('ONE','IID'),('IID','ONE')):
            q = main['contrasts']
            c = own+'_COND'
            decisions[own] = dict(score=all(q[own+'_'+alt]['wins'] for alt in (rival,'BASE','FREE')),
                versus_cond=q[c]['noninferior'] and forecast['FINAL_WIDTH']['contrasts'][c]['noninferior'],
                generation=all(a['passes'] for a in generation['summary'][own].values()))
        views[v] = dict(forecast=forecast,generation=generation,training=training,support=support,decisions=decisions)
    state = 'OPEN' if all(x['support'] for x in views.values()) else 'UNASSESSABLE'
    if state=='OPEN':
        for model in ('ONE','IID'):
            if all(all(z['decisions'][model].values()) for z in views.values()):
                state = model
    return dict(outcome='SHORT_FUSION_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    lines = [('a','b','aaa'),('aaa','b','ab')]
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate(lines) for i,w in enumerate(z)]
    for audit in (False,True):
        m = ShortLaw(rows,audit)
        wm = [[],[],[]]
        for n in range(1,7):
            exact = [fsum(m.normalized_parts(w)[i] for w in product(range(2),repeat=n)) for i in range(3)]
            target = m.convolution(n)
            assert all(abs(a-b)<1e-12 for a,b in zip(exact,target,strict=True))
            for z,x in zip(wm,target,strict=True):
                z.append(x)
        assert all(abs(fsum(x)-1)<1e-12 for x in wm)
        assert wm[1]!=wm[2]
        assert abs(fsum((i+1)*(a-b) for i,(a,b) in enumerate(zip(wm[1],wm[2],strict=True))))<1e-12
        pairs = [defaultdict(F),defaultdict(F)]
        for a,b in product(m.p,repeat=2):
            p,x = F(m.p[a],m.ns[0]),F(m.q[a],m.ns[1])
            q,y = F(m.p[b],m.ns[0]),F(m.q[b],m.ns[1])
            pairs[0][a,b] = (p*y+x*q)/2
            pairs[1][a,b] = (p+x)*(q+y)/4
        for axis in (0,1):
            marginals = [Counter() for _ in pairs]
            for i,tab in enumerate(pairs):
                for pair,c in tab.items():
                    marginals[i][pair[axis]] += c
            assert marginals[0]==marginals[1]
        for model in (1,2,3):
            rng = Random(1866)
            count = Counter(len(m.draw(model,1,rng)) for _ in range(10000))
            assert all(abs(count[n]/10000-z)<.025 for n,z in enumerate(wm[model-1],1))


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
            assert len(p['generation']['simulations']['BASE'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact equal component marginals and width means','exhaustive normalized component laws and width sampler','nested fold and score decomposition','both full-size invented phases']))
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

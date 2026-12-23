"""Forecast final words from independent or line-anchored fusion."""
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
from tools import E1859 as fused

base,page,edits,aligned,encode = fused.base,fused.page,fused.edits,fused.aligned,fused.encode
spelling,effects = fused.spelling,fused.effects
SOURCE = fused.SOURCE
OUT = 'results/E1864'
REG = 'data/metadata/E1864_registration.json'
PROTOCOL = 'experiments/E1864_LOCAL_FUSION_DONORS_PROTOCOL.md'
CODE = 'tools/E1864.py'
LAWS = ('BASE','IID_FUSE','LAST_FUSE','BAG_FUSE')
CONTRASTS = ((1,0),(2,0),(3,0),(2,1),(3,1),(2,3),(3,2))
LIMITS = dict(novel_final=.05,last_donor=.03,any_donor=.03)
fixture = fused.fixture


def outer(word,donor):
    width = len(donor)
    return 0<width<len(word) and (word[:width]==donor or word[-width:]==donor)


class AnchorLaw:
    def __init__(self,rows,audit):
        self.law = fused.Law(rows,audit)
        self.parts = self.law.fusion
        self.shared = self.law.shared
        self.audit = audit
        self.width_choices = {}

    def history(self,words):
        unknown = self.shared.size-1
        all_words = tuple(self.shared.convert(w) for w in words)
        last = all_words[-1:]
        return tuple(w for w in last if unknown not in w),tuple(w for w in all_words if unknown not in w)

    def weights(self,n,k,history):
        return {w:c*self.parts.convolution[k-1][n-len(w)] for w,c in Counter(history).items()
                if len(w)<n and self.parts.convolution[k-1][n-len(w)]}

    def eligible(self,n,history):
        return any(self.weights(n,k,history) for k in self.parts.counts(n))

    def anchored(self,w,counts,history):
        if not counts:
            return None
        n = len(w)
        masses = []
        for k in counts:
            choices = self.weights(n,k,history)
            if not choices:
                num = self.parts.numerator(w,k)
                den = self.parts.convolution[k][n]
            elif self.audit:
                hits = (self.parts.numerator(w[len(d):] if side==0 else w[:-len(d)],k-1)
                        for d in history if d in choices for side in (0,1)
                        if (w[:len(d)] if side==0 else w[-len(d):])==d)
                num,den = sum(hits),2*sum(choices.values())
            else:
                num = 0
                for d,c in Counter(history).items():
                    if d not in choices:
                        continue
                    j = len(d)
                    if w[:j]==d:
                        num += c*self.parts.numerator(w[j:],k-1)
                    if w[-j:]==d:
                        num += c*self.parts.numerator(w[:-j],k-1)
                den = 2*sum(choices.values())
            masses.append(F(num,den) if self.audit else num/den)
        return float(sum(masses)/len(masses) if self.audit else fsum(masses)/len(masses))

    def probabilities(self,word,history):
        b,iid,_ = self.law.probs(word)
        w = self.shared.convert(word)
        counts = self.parts.counts(len(w))
        return b,iid,*(self.anchored(w,counts,z) for z in history)

    def independent(self,n,k,rng):
        token = ()
        while k>1:
            key = k,n
            if key not in self.width_choices:
                choices = {i:f*self.parts.convolution[k-1][n-i] for i,f in sorted(self.parts.lengths.items())
                           if self.parts.convolution[k-1][n-i]}
                self.width_choices[key] = fused.table(choices)
            j = fused.draw(self.width_choices[key],rng)
            token += fused.draw(self.parts.word_tables[j],rng)
            k,n = k-1,n-j
        return token+fused.draw(self.parts.word_tables[n],rng)

    def draw(self,n,m,weight,history,rng):
        if m and rng.random()<weight:
            counts = self.parts.counts(n)
            if counts:
                k = counts[rng.randrange(len(counts))]
                choices = self.weights(n,k,history[m-2]) if m>=2 else {}
                if choices:
                    donor = fused.draw(fused.table(choices),rng)
                    rest = self.independent(n-len(donor),k-1,rng)
                    return donor+rest if rng.randrange(2)==0 else rest+donor
                return self.independent(n,k,rng)
        return self.shared.sample(n,2,0,rng)


def tune(rows,contexts,audit,budget):
    collected = [defaultdict(list) for _ in range(3)]
    for inner in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=inner]
        test = [r for r in rows if r['fold']==inner and r['role']==2]
        assert not ({r['group'] for r in test}&{r['group'] for r in train})
        law = AnchorLaw(train,audit)
        for i,r in enumerate(test):
            if i%100==0:
                budget()
            b,*parts = law.probabilities(r['word'],law.history(contexts[r['locus']]))
            for tab,p in zip(collected,parts,strict=True):
                tab[r['group']].append([log2(fused.mix(b,p,z)) for z in fused.GRID])
    out = []
    for tab in collected:
        means = [fsum(fsum(row[k] for row in z)/len(z) for z in tab.values())/len(tab) for k in range(len(fused.GRID))]
        i = next(i for i,v in enumerate(means) if v>=max(means)-1e-12)
        out.append(dict(weight=fused.GRID[i],means=means,finals=sum(map(len,tab.values())),groups=len(tab)))
    return out


def score(groups,seed,audit):
    out = {}
    for j,panel in enumerate(('FINAL','NOVEL_FINAL')):
        values,count = {},0
        for g,items in groups.items():
            rows = [x for novel,x in items if panel=='FINAL' or novel]
            if rows:
                values[g] = [fsum(y)/len(y) for y in zip(*rows,strict=True)]
                count += len(rows)
        tests = {}
        for i,(a,b) in enumerate(CONTRASTS):
            r,_ = effects.effect({g:x[a]-x[b] for g,x in values.items()},seed+len(CONTRASTS)*j+i,audit)
            tests[LAWS[a]+'_'+LAWS[b]] = r|dict(passes=min(r['mean'],*r['deletion'])>.025 and r['range'][0]>0)
        out[panel] = dict(groups=len(values),words=count,contrasts=tests)
    return out


def generate(queries,laws,weights,stock,budget,checkpoint,seed,view):
    def metrics(words):
        groups = defaultdict(list)
        for (r,history,_),word in zip(queries,words,strict=True):
            last,bag = history
            groups[r['group']].append((word not in stock[r['fold']],any(outer(word,d) for d in last),
                                       any(outer(word,d) for d in bag)))
        means = [[fsum(c)/len(c) for c in zip(*v,strict=True)] for v in groups.values()]
        return {k:fsum(c)/len(c) for k,c in zip(LIMITS,zip(*means,strict=True),strict=True)}

    observed = metrics([w for _,_,w in queries])
    cohorts = {m:[] for m in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            sampled = []
            for i,(r,h,w) in enumerate(queries):
                if i%1000==0:
                    budget()
                f = r['fold']
                sampled.append(laws[f].draw(len(w),m,weights[f][m-1] if m else 0,h,rng))
            cohorts[name].append(dict(metrics=metrics(sampled),sha=sha256(encode(sampled)).hexdigest()))
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,z in cohorts.items():
        summary[name] = {}
        for k,tol in LIMITS.items():
            values = [r['metrics'][k] for r in z]
            a,b,c = min(values),median(values),max(values)
            summary[name][k] = dict(low=a,median=b,high=c,passes=a<=observed[k]<=c and abs(b-observed[k])<=tol)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        context = {l:z['tokens'][1:-1] for l,z in lines.items()}
        laws,weights,stock,training = {},{},{},{}
        groups = defaultdict(list)
        queries = []
        eligible = Counter()
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held and r['role']==2]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            trained = tune(train,context,audit,budget)
            weights[held] = [r['weight'] for r in trained]
            model = laws[held] = AnchorLaw(train,audit)
            vocab = {w for z in lines.values() if z['fold']!=held for w in z['tokens']}
            stock[held] = {model.shared.convert(w) for w in vocab if all(c in model.shared.alphabet for c in w)}
            for r in test:
                h = model.history(context[r['locus']])
                w = model.shared.convert(r['word'])
                b,*parts = model.probabilities(r['word'],h)
                values = [b,*(fused.mix(b,p,t) for p,t in zip(parts,weights[held],strict=True))]
                groups[r['group']].append((r['novel'],[log2(p) for p in values]))
                queries.append((r,h,w))
                for name,zz in zip(('last','bag'),h,strict=True):
                    if model.eligible(len(w),zz):
                        eligible[name+'_all'] += 1
                        eligible[name+'_novel'] += int(r['novel'])
            training[str(held)] = dict(train=len(train),query=len(test),weights=trained)
            checkpoint(dict(view=v,fold=held,train=len(train),query=len(test),weights=weights[held]))
        seed = 1864000+100*vi
        forecast = score(groups,seed,audit)
        z = forecast['NOVEL_FINAL']
        generation = generate(queries,laws,weights,stock,budget,checkpoint,seed+40,v)
        decisions = {}
        for own,other in (('LAST_FUSE','BAG_FUSE'),('BAG_FUSE','LAST_FUSE')):
            contrasts = z['contrasts']
            vs_iid = own+'_IID_FUSE'
            decisions[own] = dict(score=contrasts[vs_iid]['passes'] and contrasts[own+'_'+other]['passes'] and
                                 forecast['FINAL']['contrasts'][vs_iid]['mean']>=-.025,
                                 generation=all(r['passes'] for r in generation['summary'][own].values()))
        views[v] = dict(forecast=forecast,training=training,generation=generation,eligibility=dict(eligible),
                        support=z['groups']>=25 and z['words']>=200 and eligible['last_novel']>=100,
                        decisions=decisions)
    state = 'UNASSESSABLE' if not all(z['support'] for z in views.values()) else 'OPEN'
    if state=='OPEN':
        for model in ('LAST_FUSE','BAG_FUSE'):
            if all(all(z['decisions'][model].values()) for z in views.values()):
                state = model
    return dict(outcome='LOCAL_FUSION_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    lines = [('a','b','a'),('b','b','ab')]
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate(lines) for i,w in enumerate(z)]
    for audit in (False,True):
        model = AnchorLaw(rows,audit)
        a,b = (model.shared.convert(w)[0] for w in ('a','b'))
        hist = [(a,),(a,),(b,)]
        expanded = list(model.parts.words.elements())
        for n in range(2,7):
            ks = model.parts.counts(n)
            if not ks:
                continue
            exact = Counter()
            for k in ks:
                candidates = []
                for d in hist:
                    for p in product(expanded,repeat=k-1):
                        rest = sum(p,())
                        if len(rest)+len(d)==n:
                            candidates.extend((d+rest,rest+d))
                if not candidates:
                    candidates = [sum(p,()) for p in product(expanded,repeat=k) if sum(map(len,p))==n]
                for w,c in Counter(candidates).items():
                    exact[w] += F(c,len(candidates)*len(ks))
            assert exact.total()==1
            for w in product((a,b),repeat=n):
                assert abs(model.anchored(w,ks,hist)-float(exact[w]))<1e-12
            rng = Random(1864)
            trials = 6000
            draws = Counter(model.draw(n,3,1,(hist[-1:],hist),rng) for _ in range(trials))
            assert draws.keys()<=exact.keys()
            assert all(abs(draws[w]/trials-float(p))<.03 for w,p in exact.items())
        x,y = model.history(['a','b']),model.history(['b','a'])
        q = model.parts.counts(2)
        assert model.anchored((a,a),q,x[0])<model.anchored((a,a),q,y[0])
        assert model.anchored((a,a),q,x[1])==model.anchored((a,a),q,y[1])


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
        checks=['exhaustive anchored component normalization','independent explicit latent enumeration','ordering and donor sampling controls','both full-size invented phases']))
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

"""Compare normalized independent and contiguous complete-word fusion."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import fsum, log2, prod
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
from tools import E1842 as spelling, E1847 as effects

base,page,edits,aligned,encode = spelling.base,spelling.page,spelling.edits,spelling.aligned,spelling.encode
SOURCE = spelling.SOURCE
OUT = 'results/E1859'
REG = 'data/metadata/E1859_registration.json'
PROTOCOL = 'experiments/E1859_COMPLETE_FUSION_FORECAST_PROTOCOL.md'
CODE = 'tools/E1859.py'
LAWS = ('BASE','FUSE','SEQUENCE')
GRID = (0,1/16,1/8,1/4,1/2,3/4,15/16)
CONTRASTS = ((1,0),(1,2),(2,0),(2,1))
PANELS = ('ALL','FINAL','NOVEL_FINAL')


def table(counter):
    return tuple(counter),tuple(accumulate(counter.values()))


def draw(cdf,rng):
    values,counts = cdf
    return values[bisect_right(counts,rng.randrange(counts[-1]))]


class Fusion:
    def __init__(self,lines,audit):
        self.audit = audit
        self.words = Counter(w for z in lines for w in z)
        self.lengths = Counter()
        self.stock = defaultdict(Counter)
        self.observed = defaultdict(Counter)
        for w,n in self.words.items():
            self.lengths[len(w)] += n
            self.stock[len(w)][w] += n
        for z in lines:
            for k in (2,3):
                for i in range(len(z)-k+1):
                    w = sum(z[i:i+k],())
                    self.observed[k,len(w)][w] += 1
        self.sequence_total = {k:c.total() for k,c in self.observed.items()}
        self.word_tables = {k:table(c) for k,c in self.stock.items()}
        self.seq_tables = {k:table(c) for k,c in self.observed.items()}
        self.convolution = {1:self.lengths}
        for k in (2,3):
            sizes = Counter()
            if audit:
                for indices in product(self.lengths,repeat=k):
                    sizes[sum(indices)] += prod(self.lengths[i] for i in indices)
            else:
                for i,a in self.lengths.items():
                    for j,b in self.convolution[k-1].items():
                        sizes[i+j] += a*b
            self.convolution[k] = sizes
        self.width_sampler = {}
        self.cache = {}

    def counts(self,n):
        return [k for k in (2,3) if (k,n) in self.sequence_total and self.convolution[k][n]>0]

    def numerator(self,w,k):
        if self.audit:
            states = [Counter() for _ in range(len(w)+1)]
            states[0][0] = 1
            for j in range(1,len(w)+1):
                for i in range(j):
                    f = self.words[w[i:j]]
                    if f:
                        for p,n in states[i].items():
                            if p<k:
                                states[j][p+1] += f*n
            return states[-1][k]
        return sum(prod(self.words[w[a:b]] for a,b in zip((0,*s),(*s,len(w)),strict=True))
                   for s in combinations(range(1,len(w)),k-1))

    def probabilities(self,w):
        if w not in self.cache:
            length = len(w)
            counts = self.counts(length)
            p = [None,None]
            if counts:
                p = [float(sum(F(self.numerator(w,k),self.convolution[k][length]) for k in counts)/len(counts)),
                     float(sum(F(self.observed[k,length][w],self.sequence_total[k,length]) for k in counts)/len(counts))]
            self.cache[w] = p
        return self.cache[w]

    def sample(self,width,model,rng):
        counts = self.counts(width)
        if not counts:
            return None
        k = counts[rng.randrange(len(counts))]
        if model==2:
            return draw(self.seq_tables[k,width],rng)
        word = ()
        while k>1:
            key = k,width
            if key not in self.width_sampler:
                counts = {j:n*self.convolution[k-1][width-j] for j,n in sorted(self.lengths.items())
                          if self.convolution[k-1][width-j]>0}
                assert sum(counts.values())==self.convolution[k][width]
                self.width_sampler[key] = table(counts)
            j = draw(self.width_sampler[key],rng)
            word += draw(self.word_tables[j],rng)
            width -= j
            k -= 1
        return word+draw(self.word_tables[width],rng)


class Law:
    def __init__(self,rows,audit):
        self.audit = audit
        self.shared = spelling.Spelling([(r['word'],r['role']) for r in rows],audit)
        lines = defaultdict(list)
        for r in rows:
            lines[r['locus']].append((r['i'],self.shared.convert(r['word'])))
        self.fusion = Fusion([tuple(w for _,w in sorted(z)) for z in lines.values()],audit)
        self.cache = {}

    def probs(self,word):
        w = self.shared.convert(word)
        if w not in self.cache:
            if self.audit:
                values = (self.shared.rational(len(w),j,w[max(0,j-2):j],spelling.UNKNOWN,s) for j,s in enumerate(w))
                b = float(prod(values))
            else:
                values = (self.shared.distribution(len(w),j,w[max(0,j-2):j],spelling.UNKNOWN)[0][s]
                          for j,s in enumerate(w))
                b = prod(values)
            self.cache[w] = b,*self.fusion.probabilities(w)
        return self.cache[w]


def mix(b,component,weight):
    return b if component is None else (1-weight)*b+weight*component


def tune(rows,audit,budget):
    collected = [defaultdict(list),defaultdict(list)]
    for inner in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=inner]
        test = [r for r in rows if r['fold']==inner and r['role']==2]
        assert not ({r['group'] for r in test}&{r['group'] for r in train})
        law = Law(train,audit)
        for i,r in enumerate(test):
            if i%100==0:
                budget()
            b,*parts = law.probs(r['word'])
            for model,p in enumerate(parts):
                collected[model][r['group']].append([log2(mix(b,p,w)) for w in GRID])
    choices,receipts = [],[]
    for z in collected:
        values = [fsum(fsum(row[k] for row in data)/len(data) for data in z.values())/len(z)
                  for k in range(len(GRID))]
        selected = next(i for i,v in enumerate(values) if v>=max(values)-1e-12)
        choices.append(GRID[selected])
        receipts.append(dict(weight=GRID[selected],mean_scores=values,groups=len(z),finals=sum(map(len,z.values()))))
    return choices,receipts


def scoring(groups,seed,audit):
    out = {}
    for j,p in enumerate(PANELS):
        means = {}
        n = 0
        for g,z in groups.items():
            rows = [x for role,novel,x in z if p=='ALL' or (role==2 and (p=='FINAL' or novel))]
            if rows:
                means[g] = [fsum(v)/len(v) for v in zip(*rows,strict=True)]
                n += len(rows)
        contrasts = {}
        for i,(a,b) in enumerate(CONTRASTS):
            q,_ = effects.effect({g:x[a]-x[b] for g,x in means.items()},seed+4*j+i,audit)
            q['passes'] = min(q['mean'],*q['deletion'])>.025 and q['range'][0]>0
            contrasts[LAWS[a]+'_'+LAWS[b]] = q
        out[p] = dict(groups=len(means),words=n,contrasts=contrasts)
    return out


def generate(geo,words,laws,weights,stock,audit,budget,checkpoint,seed,view):
    order = spelling.blocks(geo)
    observed = spelling.metrics(geo,order,words,stock,audit)
    cohorts = {k:[] for k in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            sampled = []
            for i,r in enumerate(geo):
                if i%1000==0:
                    budget()
                f,w,role = r['fold'],r['width'],r['role']
                law = laws[f]
                token = None
                if m and role==2 and rng.random()<weights[f][m-1]:
                    token = law.fusion.sample(w,m,rng)
                if token is None:
                    token = law.shared.sample(w,role,0,rng)
                assert len(token)==w
                sampled.append(token)
            cohorts[name].append(dict(metrics=spelling.metrics(geo,order,sampled,stock,audit),
                                     sha=sha256(encode(sampled)).hexdigest()))
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,z in cohorts.items():
        summary[name] = {}
        for metric,delta in spelling.LIMITS.items():
            values = [r['metrics'][metric] for r in z]
            if observed[metric] is None:
                summary[name][metric] = dict(passes=False)
                continue
            a,b,c = min(values),median(values),max(values)
            summary[name][metric] = dict(low=a,median=b,high=c,
                passes=a<=observed[metric]<=c and abs(b-observed[metric])<=delta)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def decision(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE'
    for own,rival in (('FUSE','SEQUENCE'),('SEQUENCE','FUSE')):
        keys = (own+'_BASE',own+'_'+rival)
        if all(all(z['forecast']['NOVEL_FINAL']['contrasts'][k]['passes'] and
                   z['forecast']['FINAL']['contrasts'][k]['mean']>=-.025 for k in keys) for z in views.values()):
            return own
    return 'OPEN'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        laws,weights,stocks,training = {},{},{},{}
        groups = defaultdict(list)
        words = [None]*len(rows)
        unknown = 0
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            query = [i for i,r in enumerate(rows) if r['fold']==held]
            assert not ({r['group'] for r in train}&{rows[i]['group'] for i in query})
            weights[held],receipt = tune(train,audit,budget)
            law = laws[held] = Law(train,audit)
            stock = {w for r in lines.values() if r['fold']!=held for w in r['tokens']}
            stocks[held] = {law.shared.convert(w) for w in stock if all(c in law.shared.alphabet for c in w)}
            for i in query:
                r = rows[i]
                w = words[i] = law.shared.convert(r['word'])
                unknown += w.count(law.shared.size-1)
                b,*parts = law.probs(r['word'])
                q = [b,*[mix(b,p,z) if r['role']==2 else b for p,z in zip(parts,weights[held],strict=True)]]
                groups[r['group']].append((r['role'],r['novel'],[log2(p) for p in q]))
            training[str(held)] = dict(train=len(train),query=len(query),weights=receipt,alphabet=law.shared.size)
            checkpoint(dict(view=v,fold=held,train=len(train),query=len(query),weights=weights[held]))
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                     width=len(r['word']),index=r['i']) for r in rows]
        seed = 1859000+100*vi
        forecast = scoring(groups,seed,audit)
        z = forecast['NOVEL_FINAL']
        generation = generate(geo,words,laws,weights,stocks,audit,budget,checkpoint,seed+40,v)
        views[v] = dict(forecast=forecast,training=training,generation=generation,unknown_signs=unknown,
                        support=z['groups']>=25 and z['words']>=200)
    state = decision(views)
    adequate = [m for m in LAWS if all(a['passes'] for z in views.values() for a in z['generation']['summary'][m].values())]
    outcome = 'COMPLETE_FUSION_'+state
    return dict(outcome=outcome,decision=dict(status=state,joint_generation=adequate),
                views=views,source_policy_counts=policy)


def qualify():
    source = [((0,),(1,),(0,)),((1,),(1,),(0,0))]
    for audit in (False,True):
        model = Fusion(source,audit)
        for width in range(1,7):
            values = [model.probabilities(w) for w in product(range(2),repeat=width)]
            if model.counts(width):
                assert all(abs(fsum(x)-1)<1e-12 for x in zip(*values))
                rng = Random(1859)
                for k in (1,2):
                    assert all(len(model.sample(width,k,rng))==width for _ in range(50))
            else:
                assert all(x==[None,None] for x in values)
        q,p = model.probabilities((0,1))
        assert 0<q<p and mix(.1,p,.5)>mix(.1,q,.5)>mix(.1,None,.5)
        assert model.probabilities((0,0))[0]>0 and model.probabilities((0,0))[1]==0


fixture = spelling.fixture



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
        checks=['exhaustive normalized component laws','observed and arbitrary support distinction','nested fold and score controls','both full-size invented phases']))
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

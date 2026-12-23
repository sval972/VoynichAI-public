"""Combine normalized fusion marginals with disjoint adjacent edit coupling."""
from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
from itertools import accumulate, product
from math import exp2, fsum, log2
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
from src.statistics import edit_seed_components as graph

base,page,edits,aligned,encode = fused.base,fused.page,fused.edits,fused.aligned,fused.encode
SOURCE = fused.SOURCE
OUT = 'results/E1862'
REG = 'data/metadata/E1862_registration.json'
PROTOCOL = 'experiments/E1862_FUSION_WITH_LOCAL_EDIT_PAIRS_PROTOCOL.md'
CODE = 'tools/E1862.py'
NAMES = ('IID_FUSE','PAIRED_FUSE','PAIRED_BASE')
GRID = (0.,.125,.25,.5,.75,.95)


def neighbor_graph(words,audit,budget):
    out = {w:set() for w in words}
    if audit:
        wild = defaultdict(list)
        for w in sorted(words):
            budget()
            for i in range(len(w)):
                deleted = w[:i]+w[i+1:]
                if deleted in words:
                    out[w].add(deleted)
                    out[deleted].add(w)
                signature = i,deleted
                for other in wild[signature]:
                    out[w].add(other)
                    out[other].add(w)
                wild[signature].append(w)
    else:
        for a,b in graph.edges({w:w for w in sorted(words)},False,budget):
            out[a].add(b)
            out[b].add(a)
    return {k:tuple(sorted(v)) for k,v in out.items()}


def distribution(values):
    assert values and all(w>0 for w in values.values())
    total = fsum(values.values())
    probabilities = {k:v/total for k,v in values.items()}
    cdf = tuple(accumulate(probabilities.values()))
    return probabilities,(tuple(probabilities),(*cdf[:-1],1.))


def draw(cdf,rng):
    words,values = cdf
    return words[bisect_right(values,rng.random())]


class Pair:
    def __init__(self,p,q,q_table,neighbors):
        self.p,self.q,self.q_table,self.neighbors = p,q,q_table,neighbors
        self.row = {x:fsum(q.get(y,0.) for y in neighbors[x]) for x in p}
        self.col = {y:fsum(p.get(x,0.) for x in neighbors[y]) for y in q}
        self.mean = fsum(p[x]*self.row[x] for x in p)
        assert abs(self.mean-fsum(q[y]*self.col[y] for y in q))<1e-12
        self.scale = max(self.row.values())+max(self.col.values())-self.mean
        assert self.scale>=0
        self.near = {}

    def feature(self,x,y):
        if not self.scale:
            return 0.
        val = (int(y in self.neighbors[x])-self.row[x]-self.col[y]+self.mean)/self.scale
        assert val>=-1.-1e-12
        return val

    def right(self,x,strength,rng):
        if not self.scale or not strength:
            return draw(self.q_table,rng)
        slope = strength/self.scale
        sparse = slope*self.row[x]
        assert 0.<=sparse<=strength+1e-12
        if rng.random()<sparse:
            if x not in self.near:
                subset = {w:self.q[w] for w in self.neighbors[x] if w in self.q}
                self.near[x] = distribution(subset)[1]
            return draw(self.near[x],rng)
        roof = 1.+slope*(self.mean-self.row[x])
        for _ in range(10000):
            w = draw(self.q_table,rng)
            density = roof-slope*self.col[w]
            assert density>=.05-1e-12 and density<=roof+1e-12
            if rng.random()*roof<density:
                return w
        raise RuntimeError('DENSE_REJECTION_CAP')


class Coupled:
    def __init__(self,rows,word_law,weight,audit,budget):
        self.law = word_law
        self.weight = weight
        vocab = sorted({r['word'] for r in rows})
        self.converted = {w:word_law.shared.convert(w) for w in vocab}
        self.stock = set(self.converted.values())
        self.neighbors = neighbor_graph(self.stock,audit,budget)
        self.probabilities = {self.converted[w]:word_law.probs(w) for w in vocab}
        self.widths = defaultdict(list)
        for word in sorted(self.stock):
            self.widths[len(word)].append(word)
        self.contexts = {}
        self.pairs = {}

    def distribution(self,mode,width,final):
        key = mode,width,final
        if key not in self.contexts:
            weights = {}
            for word in self.widths[width]:
                b,f,_ = self.probabilities[word]
                weights[word] = fused.mix(b,f,self.weight) if mode==0 and final else b
            self.contexts[key] = distribution(weights)
        return self.contexts[key]

    def pair(self,mode,a,b):
        wa,fa = a
        wb,fb = b
        if abs(wa-wb)>1 or wa not in self.widths or wb not in self.widths:
            return None
        key = mode,a,b
        if key not in self.pairs:
            p,_ = self.distribution(mode,wa,fa)
            q,table = self.distribution(mode,wb,fb)
            self.pairs[key] = Pair(p,q,table,self.neighbors)
        return self.pairs[key]

    def word_scores(self,line):
        result = [0.,0.]
        for r in line:
            b,f,_ = self.law.probs(r['word'])
            p = fused.mix(b,f,self.weight) if r['role']==2 else b
            result[0] += log2(p)
            result[1] += log2(b)
        return result

    def features(self,line):
        sequence = [self.law.shared.convert(r['word']) for r in line]
        contexts = [(len(r['word']),r['role']==2) for r in line]
        result = [[[],[]] for _ in range(2)]
        known = 0
        for j,(x,y) in enumerate(zip(sequence,sequence[1:])):
            if x not in self.stock or y not in self.stock:
                continue
            known += 1
            for mode in (0,1):
                p = self.pair(mode,contexts[j],contexts[j+1])
                if p is not None:
                    result[mode][j%2].append(p.feature(x,y))
        return result,known

    def sample_line(self,slots,mode,strength,words_rng,pair_rng):
        result = []
        contexts = [(r['width'],r['role']==2) for r in slots]
        for width,final in contexts:
            word = None
            if mode!=2 and final and words_rng.random()<self.weight:
                word = self.law.fusion.sample(width,1,words_rng)
            if word is None:
                word = self.law.shared.sample(width,2 if final else 1,0,words_rng)
            result.append(word)
        if mode==0 or not strength:
            return result
        parity = pair_rng.randrange(2)
        for j in range(parity,len(slots)-1,2):
            x,y = result[j:j+2]
            if x in self.stock and y in self.stock:
                law = self.pair(mode-1,contexts[j],contexts[j+1])
                if law is not None:
                    result[j+1] = law.right(x,strength,pair_rng)
        return result


def line_gain(parity,strength):
    sums = [fsum(log2(1+strength*z) for z in terms) for terms in parity]
    a,b = sums
    roof = max(a,b)
    return roof+log2((exp2(a-roof)+exp2(b-roof))/2)


def lines_of(rows):
    lines = defaultdict(list)
    for r in rows:
        lines[r['locus']].append(r)
    return [sorted(z,key=lambda r:r['i']) for z in lines.values()]


def calibrate(model,lines,audit,budget):
    collected = [defaultdict(list),defaultdict(list)]
    for i,line in enumerate(lines):
        if i%100==0:
            budget()
        x,_ = model.features(line)
        g = line[0]['group']
        for k in (0,1):
            collected[k][g].append((len(line),[line_gain(x[k],t) for t in GRID]))
    weights,receipts = [],[]
    for z in collected:
        means = [fsum(fsum(row[1][i] for row in rows)/sum(row[0] for row in rows) for rows in z.values())/len(z)
                 for i in range(len(GRID))]
        pick = next(i for i,s in enumerate(means) if s>=max(means)-1e-12)
        weights.append(GRID[pick])
        receipts.append(dict(weight=GRID[pick],scores=means,groups=len(z)))
    return weights,receipts


def scoring(groups,seed,audit):
    result = {}
    for i,(name,k) in enumerate((('PAIRED_FUSE_IID_FUSE',0),('PAIRED_FUSE_PAIRED_BASE',1))):
        differences = {g:fsum(r[k+1] for r in z)/sum(r[0] for r in z) for g,z in groups.items()}
        q,_ = fused.effects.effect(differences,seed+i,audit)
        result[name] = q|dict(passes=min(q['mean'],*q['deletion'])>.015 and q['range'][0]>0)
    return result


def generation(geo,words,models,weights,stock,seed,audit,budget,checkpoint,view):
    helper = fused.spelling
    ordered = helper.blocks(geo)
    observed = helper.metrics(geo,ordered,words,stock,audit)
    cohorts = {m:[] for m in NAMES}
    ids = [ix for _,ls in ordered for _,ix in ls]
    for j in range(helper.REPLICATES):
        for mode,name in enumerate(NAMES):
            words_rng,pair_rng = Random(seed+j),Random(seed+1000+j)
            output = [None]*len(geo)
            for i,indices in enumerate(ids):
                if i%100==0:
                    budget()
                slots = [geo[k] for k in indices]
                f = slots[0]['fold']
                strength = 0. if not mode else weights[f][mode-1]
                z = models[f].sample_line(slots,mode,strength,words_rng,pair_rng)
                for k,w in zip(indices,z,strict=True):
                    output[k] = w
            values = helper.metrics(geo,ordered,output,stock,audit)
            if mode==1:
                assert values['novel_final']==cohorts[NAMES[0]][j]['metrics']['novel_final']
            cohorts[name].append(dict(metrics=values,sha=sha256(encode(output)).hexdigest()))
        checkpoint(dict(view=view,cohort=j+1))
    summary = {}
    for name,z in cohorts.items():
        summary[name] = {}
        for k,tol in helper.LIMITS.items():
            values = [r['metrics'][k] for r in z]
            lo,mid,hi = min(values),median(values),max(values)
            summary[name][k] = dict(low=lo,median=mid,high=hi,
                                    passes=lo<=observed[k]<=hi and abs(mid-observed[k])<=tol)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,source) in enumerate(entries.items()):
        rows = fused.spelling.project(source,audit,budget)
        fold_ids = sorted({r['fold'] for r in rows})
        models,weights,stock,training = {},{},{},{}
        groups = defaultdict(list)
        known = 0
        for i,held in enumerate(fold_ids):
            budget()
            cal = fold_ids[(i+1)%len(fold_ids)]
            build = [r for r in rows if r['fold'] not in (held,cal)]
            develop = lines_of([r for r in rows if r['fold']==cal])
            fit_w,_ = fused.tune(build,audit,budget)
            provisional = Coupled(build,fused.Law(build,audit),fit_w[0],audit,budget)
            weights[held],receipts = calibrate(provisional,develop,audit,budget)
            del provisional
            train = [r for r in rows if r['fold']!=held]
            test = lines_of([r for r in rows if r['fold']==held])
            assert not ({r['group'] for r in train}&{z[0]['group'] for z in test})
            w,_ = fused.tune(train,audit,budget)
            model = models[held] = Coupled(train,fused.Law(train,audit),w[0],audit,budget)
            alphabet = model.law.shared.alphabet
            stock[held] = {model.law.shared.convert(x) for z in source.values() if z['fold']!=held
                           for x in z['tokens'] if all(c in alphabet for c in x)}
            for j,z in enumerate(test):
                if j%100==0:
                    budget()
                features,n = model.features(z)
                known += n
                values = [line_gain(x,t) for x,t in zip(features,weights[held],strict=True)]
                f,b = model.word_scores(z)
                groups[z[0]['group']].append((len(z),values[0],f-b+values[0]-values[1]))
            training[str(held)] = dict(fusion_weight=w[0],calibration_fusion_weight=fit_w[0],strengths=receipts)
            checkpoint(dict(view=v,fold=held,calibration_fold=cal,weights=weights[held],fusion_weight=w[0]))
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                     width=len(r['word']),index=r['i']) for r in rows]
        actual = [models[r['fold']].law.shared.convert(r['word']) for r in rows]
        seed = 1862000+10*vi
        views[v] = dict(words=len(rows),groups=len(groups),known_pairs=known,training=training,
                        support=len(rows)>=400 and len(groups)>=20 and known>=100,
                        contrasts=scoring(groups,seed,audit),
                        generation=generation(geo,actual,models,weights,stock,seed+100,audit,budget,checkpoint,v))
    support = all(z['support'] for z in views.values())
    score_win = support and all(x['passes'] for z in views.values() for x in z['contrasts'].values())
    local = all(z['generation']['summary']['PAIRED_FUSE'][k]['passes'] for z in views.values()
                for k in ('novel_final','adjacent_edit'))
    state = 'UNASSESSABLE' if not support else 'COMPLEMENT' if score_win and local else 'OPEN'
    outcome = 'FUSION_EDIT_PAIRS_'+state
    return dict(outcome=outcome,decision=dict(status=state,score_win=score_win,local_calibration=local),
                views=views,source_policy_counts=policy)


def qualify():
    words = {(0,0),(0,1),(1,0)}
    p = {(0,0):.2,(0,1):.3,(1,0):.5}
    q = {(0,0):.6,(0,1):.3,(1,0):.1}
    for audit in (False,True):
        n = neighbor_graph(words,audit,lambda:None)
        assert all(set(v)=={y for y in words if fused.spelling.one_edit(x,y,audit)} for x,v in n.items())
        pair = Pair(p,q,distribution(q)[1],n)
        for x in p:
            assert abs(fsum(q[y]*pair.feature(x,y) for y in q))<1e-14
        for y in q:
            assert abs(fsum(p[x]*pair.feature(x,y) for x in p))<1e-14
        mass = 0.
        for a,b,c in product(p,q,p):
            f = [[pair.feature(a,b)],[pair.feature(c,b)]]
            mass += p[a]*q[b]*p[c]*exp2(line_gain(f,.95))
        assert abs(mass-1.)<1e-14
        rng = Random(1862)
        x = (0,0)
        draws = defaultdict(int)
        for _ in range(4000):
            draws[pair.right(x,.75,rng)] += 1
        assert all(abs(draws[y]/4000-q[y]*(1+.75*pair.feature(x,y)))<.04 for y in q)


fixture = fused.fixture



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<768*1024**2 and time.monotonic()-start<480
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
        assert len(r['views'])==2 and all(z['known_pairs']>0 for z in r['views'].values())
        for name,z in r['views'].items():
            assert z['words']>=(5000 if name.startswith('ZL') else 12676)
            assert len(z['generation']['simulations']['PAIRED_FUSE'])==fused.spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact pair marginals and whole-line normalization','independent graph and conditional sampling','two parity paths and nested calibration','both full-size invented phases']))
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

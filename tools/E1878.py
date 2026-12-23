"""Compare a common join map with separate whole and edge maps."""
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
from tools import E1863 as prior, E1872 as forward, E1875 as joins

fused,spelling,effects = prior.fused,prior.spelling,prior.effects
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1878'
REG = 'data/metadata/E1878_registration.json'
PROTOCOL = 'experiments/E1878_SHARED_VS_SPLIT_FORWARD_JOIN_PROTOCOL.md'
CODE = 'tools/E1878.py'
LAWS = ('BASE','FLAT','SHARED','SPLIT')
PANELS = ('NOVEL_FINAL','FINAL','FINAL_WIDTH','FINAL_SPELLING')
CONTRASTS = ((1,0),(2,0),(3,0),(1,2),(1,3),(2,1),(2,3),(3,1),(3,2))
LIMITS = dict(mean_width=.25,short_final=.03,long_final=.03,novel_final=.05,whole_cut_among_novel=.05)
fixture = fused.fixture


class JoinForward(forward.ForwardLaw):
    def __init__(self,rows,audit):
        super().__init__(rows,audit)
        counts = joins.paired_counts(rows,self.shared.convert)
        self.map_count = counts[0].total()
        self.maps = tuple(joins.association(c,self.shared.size) for c in counts)
        self.map_support = self.map_count>=500 and self.maps[0]!=self.maps[1]
        self.ends = [self.edge_counts(self.parts.stock,-1),self.edge_counts(self.prefix,-1)]
        self.starts = [self.edge_counts(self.parts.stock,0),self.edge_counts(self.suffix,0)]
        self.join_factors = {}
        self.join_cache = {}

    @staticmethod
    def edge_counts(tables,side):
        out = defaultdict(Counter)
        for width,z in tables.items():
            for w,c in z.items():
                out[width][w[side]] += c
        return out

    def factors(self,j,k,edge):
        key = j,k,edge
        if key not in self.join_factors:
            a,b = self.ends[edge][j],self.starts[edge][k]
            self.join_factors[key] = tuple(joins.Centered(a,b,h,self.audit) for h in self.maps)
        return self.join_factors[key]

    def parts_with_joins(self,w):
        if w not in self.join_cache:
            n = len(w)
            width,_,_,flat = self.joint_components(w)
            cuts = self.splits(n)[0]
            shared,split = [],[]
            for j,c in cuts.items():
                k = n-j
                a,b = w[:j],w[j:]
                for use_edge in (False,True):
                    available = use_edge and j in self.p_tot and k in self.s_tot
                    if available:
                        num = self.prefix[j][a]*self.suffix[k][b]
                        den = self.p_tot[j]*self.s_tot[k]
                    else:
                        num = self.parts.words[a]*self.parts.words[b]
                        den = self.parts.lengths[j]*self.parts.lengths[k]
                    if not num:
                        continue
                    p = float(F(c,self.denominator)*F(num,2*den)) if self.audit else c*num/(self.denominator*2*den)
                    inside,across = self.factors(j,k,int(available))
                    shared.append(p*inside.factor(a[-1],b[0]))
                    split.append(p*(inside if available else across).factor(a[-1],b[0]))
            self.join_cache[w] = width,flat,fsum(shared),fsum(split)
        return self.join_cache[w]

    def probability(self,word):
        n = len(word)
        b = self.law.probs(word)[0]
        width = (self.final_widths[n]+8*prior.width_prior(n))/(self.final_n+8)
        joint = width*b
        if not self.support:
            return joint,width,(joint,)*3,(width,)*3
        p,*parts = self.parts_with_joins(self.shared.convert(word))
        return joint,width,parts,(p,)*3

    def draw(self,m,weight,rng):
        if self.support and m and rng.random()<weight:
            j,k = (fused.draw(self.component_table,rng) for _ in range(2))
            use_edge = rng.randrange(2)==1 and j in self.p_tot and k in self.s_tot
            if use_edge:
                left,right = self.p_tab[j],self.s_tab[k]
            else:
                left,right = self.parts.word_tables[j],self.parts.word_tables[k]
            factor = self.factors(j,k,int(use_edge))[int(m==3 and not use_edge)] if m>1 else None
            for _ in range(10000):
                a,b = fused.draw(left,rng),fused.draw(right,rng)
                if factor is None or rng.random()*factor.upper<=factor.factor(a[-1],b[0]):
                    return a+b
            raise RuntimeError('JOINT_JOIN_SAMPLER_CAP')
        return self.shared.sample(self.base_width(rng),2,0,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(list) for _ in range(3)]
    support = True
    maps = []
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=held]
        query = [r for r in rows if r['fold']==held and r['role']==2]
        assert not ({r['group'] for r in train}&{r['group'] for r in query})
        model = JoinForward(train,audit)
        support &= model.support and model.map_support
        maps.append(model.map_count)
        for i,r in enumerate(query):
            if i%100==0:
                budget()
            b,_,parts,_ = model.probability(r['word'])
            for tab,x in zip(collected,parts,strict=True):
                tab[r['group']].append([log2(fused.mix(b,x,t)) for t in fused.GRID])
    scores = [[fsum(fsum(r[k] for r in v)/len(v) for v in tab.values())/len(tab) for k in range(len(fused.GRID))]
              for tab in collected]
    shared = [fsum(z)/3 for z in zip(*scores,strict=True)]
    objectives = [shared]*3
    def best(values):
        return next(t for t,z in zip(fused.GRID,values,strict=True) if z>=max(values)-1e-12)
    return [best(z) for z in objectives],dict(own_scores=scores,shared_scores=shared,support=support,map_opportunities=maps)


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
            novel = w not in stocks[f]
            groups[g].append((n,n<=3,n>=8,novel,novel and laws[f].decompose(w)))
        levels = [[fsum(z)/len(z) for z in zip(*rr,strict=True)] for rr in groups.values()]
        result = {k:fsum(z)/len(z) for k,z in zip(tuple(LIMITS)[:4],zip(*[r[:4] for r in levels],strict=True),strict=True)}
        split_rates = [r[4]/r[3] for r in levels if r[3]]
        result['whole_cut_among_novel'] = fsum(split_rates)/len(split_rates) if split_rates else None
        return result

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
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held and r['role']==2]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            weights[held],receipt = tune(train,audit,budget)
            model = laws[held] = JoinForward(train,audit)
            sh = model.shared
            stocks[held] = {sh.convert(w) for z in lines.values() if z['fold']!=held for w in z['tokens']
                            if all(s in sh.alphabet for s in w)}
            for r in test:
                joint,width,parts,widths = model.probability(r['word'])
                def scores(b,z):
                    return [log2(b),*(log2(fused.mix(b,p,t)) for p,t in zip(z,weights[held],strict=True))]
                groups[r['group']].append((r['novel'],scores(joint,parts),scores(width,widths)))
                query.append((r['group'],held,sh.convert(r['word'])))
            training[str(held)] = receipt|dict(weights=weights[held],query=len(test),
                                               short_observations=model.short_count,outer_map_opportunities=model.map_count,
                                               support=receipt['support'] and model.support and model.map_support)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held],short_observations=model.short_count))
        seed = 1878000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        main = forecast['NOVEL_FINAL']
        support = main['groups']>=25 and main['words']>=200 and all(t['support'] for t in training.values())
        choices = {}
        for name in LAWS[1:]:
            rivals = [m for m in LAWS[1:] if m!=name]
            keys = [name+'_'+m for m in rivals]
            choices[name] = dict(score=all(main['contrasts'][k]['wins'] for k in [name+'_BASE',*keys]) and
                                      all(forecast['FINAL']['contrasts'][k]['mean']>=-.025 for k in keys),
                                 generation=all(z['passes'] for z in generation['summary'][name].values()))
        for n,a in forecast['FINAL_WIDTH']['contrasts'].items():
            if not n.endswith('_BASE'):
                assert a['mean']==0 and a['deletion']==a['range']==[0,0]
        views[v] = dict(forecast=forecast,generation=generation,training=training,support=support,decisions=choices)
    status = 'OPEN' if all(v['support'] for v in views.values()) else 'UNASSESSABLE'
    if status=='OPEN':
        for name in LAWS[1:]:
            if all(v['decisions'][name]['score'] for v in views.values()):
                status = name
    adequate = [m for m in LAWS if all(all(a['passes'] for a in v['generation']['summary'][m].values()) for v in views.values())]
    return dict(outcome='FORWARD_JOIN_'+status,decision=dict(status=status,joint_generation=adequate),
                views=views,source_policy_counts=policy)


def qualify():
    lines = [('aa','bb','a'),('bb','aa','b'),('a','bb','aaa'),('b','aa','bbb')]
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate(lines) for i,w in enumerate(z)]
    for audit in (False,True):
        model = JoinForward(rows,audit)
        assert model.maps[0]!=model.maps[1] and model.support
        exact = []
        different = False
        for n in range(1,7):
            z = [model.parts_with_joins(w) for w in product(range(2),repeat=n)]
            width = z[0][0]
            exact.append(width)
            assert all(abs(fsum(x[i] for x in z)-width)<1e-12 for i in (1,2,3))
            different |= any(abs(x[2]-x[3])>1e-9 for x in z)
        assert different and abs(fsum(exact)-1)<1e-12
        for i in (1,2,3):
            rng = Random(1878)
            counts = Counter(len(model.draw(i,1,rng)) for _ in range(8000))
            assert all(abs(counts[n]/8000-v)<.025 for n,v in enumerate(exact,1))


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
            assert len(p['generation']['simulations']['SPLIT'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact shared forward width and cut law','centered whole and edge joins and width fallback','nested folds and normalized sampling','both full-size invented phases']))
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

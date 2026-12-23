"""Compare whole and edge spelling at a shared forward width law."""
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
from tools import E1863 as prior, E1868 as edge

fused,spelling,effects = prior.fused,prior.spelling,prior.effects
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1872'
REG = 'data/metadata/E1872_registration.json'
PROTOCOL = 'experiments/E1872_FORWARD_MIXED_SPELLING_PROTOCOL.md'
CODE = 'tools/E1872.py'
LAWS = ('BASE','WHOLE','EDGE','MIX','COND')
PANELS = ('NOVEL_FINAL','FINAL','FINAL_WIDTH','FINAL_SPELLING')
CONTRASTS = ((1,0),(2,0),(3,0),(3,1),(3,2),(3,4),(4,0))
LIMITS = dict(mean_width=.25,short_final=.03,long_final=.03,novel_final=.05,whole_cut_among_novel=.05)
fixture = fused.fixture


class ForwardLaw(edge.EdgeLaw):
    def __init__(self,rows,audit):
        super().__init__(rows,audit)
        self.final_widths = Counter(len(r['word']) for r in rows if r['role']==2)
        self.final_table = fused.table(self.final_widths)
        self.final_n = self.final_widths.total()
        pool = self.parts.lengths
        short = {n:c for n,c in pool.items() if n<=2}
        n,qs = pool.total(),sum(short.values())
        self.short_count = qs
        self.support = bool(qs)
        self.component_widths = {w:c*qs+short.get(w,0)*n for w,c in sorted(pool.items())} if qs else {}
        self.component_table = fused.table(self.component_widths)
        self.denominator = (2*n*qs)**2
        self.forward_cuts = {}
        self.forward_cache = {}

    def splits(self,n):
        if n not in self.forward_cuts:
            widths = self.component_widths
            counts = {j:f*widths[n-j] for j,f in widths.items() if n-j in widths}
            self.forward_cuts[n] = counts,sum(counts.values()),fused.table(counts)
        return self.forward_cuts[n]

    def joint_components(self,w):
        if w not in self.forward_cache:
            n = len(w)
            cuts,count,_ = self.splits(n)
            masses = [[],[]]
            lengths = self.parts.lengths
            for j,c in cuts.items():
                k = n-j
                a,b = w[:j],w[j:]
                whole = self.parts.words[a]*self.parts.words[b]
                denominator = lengths[j]*lengths[k]
                use_edge = j in self.p_tot and k in self.s_tot
                edge_count = self.prefix[j][a]*self.suffix[k][b] if use_edge else whole
                edge_den = self.p_tot[j]*self.s_tot[k] if use_edge else denominator
                if self.audit:
                    probability = F(c,self.denominator)
                    masses[0].append(probability*F(whole,denominator))
                    masses[1].append(probability*F(edge_count,edge_den))
                else:
                    masses[0].append(c*whole/(self.denominator*denominator))
                    masses[1].append(c*edge_count/(self.denominator*edge_den))
            w_mass = count/self.denominator if self.support else 0
            a,b = (float(sum(z)) if self.audit else fsum(z) for z in masses)
            self.forward_cache[w] = w_mass,a,b,(a+b)/2
        return self.forward_cache[w]

    def probability(self,word):
        n = len(word)
        token = self.shared.convert(word)
        b = self.law.probs(word)[0]
        width = (self.final_widths[n]+8*prior.width_prior(n))/(self.final_n+8)
        joint = width*b
        if not self.support:
            return joint,width,(joint,)*4,(width,)*4
        width_mass,*parts = self.joint_components(token)
        cond = width*parts[-1]/width_mass if width_mass else joint
        return joint,width,(*parts,cond),(width_mass,width_mass,width_mass,width)

    def base_width(self,rng):
        if rng.randrange(self.final_n+8)<self.final_n:
            return fused.draw(self.final_table,rng)
        width = 1
        while not rng.getrandbits(1):
            width += 1
        return width

    def pieces(self,j,k,branch,rng):
        if branch==2 and j in self.p_tot and k in self.s_tot:
            return fused.draw(self.p_tab[j],rng)+fused.draw(self.s_tab[k],rng)
        return fused.draw(self.parts.word_tables[j],rng)+fused.draw(self.parts.word_tables[k],rng)

    def draw(self,m,weight,rng):
        active = m and self.support and rng.random()<weight
        if active and m<=3:
            j,k = (fused.draw(self.component_table,rng) for _ in range(2))
            return self.pieces(j,k,1+rng.randrange(2) if m==3 else m,rng)
        n = self.base_width(rng)
        if active:
            cuts,_,table = self.splits(n)
            if cuts:
                j = fused.draw(table,rng)
                return self.pieces(j,n-j,1+rng.randrange(2),rng)
        return self.shared.sample(n,2,0,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(list) for _ in range(4)]
    support = True
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=held]
        query = [r for r in rows if r['fold']==held and r['role']==2]
        assert not ({r['group'] for r in train}&{r['group'] for r in query})
        model = ForwardLaw(train,audit)
        support &= model.support
        for i,r in enumerate(query):
            if i%100==0:
                budget()
            b,_,parts,_ = model.probability(r['word'])
            for tab,x in zip(collected,parts,strict=True):
                tab[r['group']].append([log2(fused.mix(b,x,t)) for t in fused.GRID])
    scores = [[fsum(fsum(r[k] for r in v)/len(v) for v in tab.values())/len(tab) for k in range(len(fused.GRID))]
              for tab in collected]
    shared = [fsum(z)/3 for z in zip(*scores[:3],strict=True)]
    objectives = [shared,shared,shared,scores[3]]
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
            model = laws[held] = ForwardLaw(train,audit)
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
                                               short_observations=model.short_count,support=receipt['support'] and model.support)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held],short_observations=model.short_count))
        seed = 1872000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        main = forecast['NOVEL_FINAL']
        support = main['groups']>=25 and main['words']>=200 and all(t['support'] for t in training.values())
        q = main['contrasts']
        tests = dict(score=all(q['MIX_'+alt]['wins'] for alt in ('BASE','WHOLE','EDGE')),
                     versus_cond=q['MIX_COND']['noninferior'] and forecast['FINAL_WIDTH']['contrasts']['MIX_COND']['noninferior'],
                     generation=all(a['passes'] for a in generation['summary']['MIX'].values()))
        views[v] = dict(forecast=forecast,generation=generation,training=training,support=support,decisions=tests)
    status = 'UNASSESSABLE'
    if all(v['support'] for v in views.values()):
        checks = {k:all(v['decisions'][k] for v in views.values()) for k in ('score','versus_cond','generation')}
        status = 'JOINT' if all(checks.values()) else 'FORECAST_ONLY' if checks['score'] else 'OPEN'
    return dict(outcome='FORWARD_MIX_'+status,decision=dict(status=status),views=views,source_policy_counts=policy)


def qualify():
    lines = [('a','b','aaa'),('aaa','b','ab')]
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate(lines) for i,w in enumerate(z)]
    for audit in (False,True):
        m = ForwardLaw(rows,audit)
        pmf = []
        for n in range(1,7):
            z = [m.joint_components(w) for w in product(range(2),repeat=n)]
            pmf.append(z[0][0])
            assert all(abs(fsum(r[i] for r in z)-pmf[-1])<1e-12 for i in (1,2,3))
        assert abs(fsum(pmf)-1)<1e-12
        assert all(m.probability('a')[2][i]==0 for i in range(3))
        a,_,parts,_ = m.probability('a')
        assert parts[-1]==a
        for model in (1,2,3):
            rng = Random(1872)
            observed = Counter(len(m.draw(model,1,rng)) for _ in range(10000))
            assert all(abs(observed[n]/10000-p)<.025 for n,p in enumerate(pmf,1))
        assert any(abs(x-y)>1e-6 for n in range(2,7) for w in product(range(2),repeat=n)
                   for _,x,y,_ in [m.joint_components(w)])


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
        checks=['exact shared forward width law','exhaustive spelling normalization and width fallback','nested fold and complete score decomposition','both full-size invented phases']))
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

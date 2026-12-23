"""Compare native, swapped and pooled proper fragment orientations."""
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
OUT = 'results/E1874'
REG = 'data/metadata/E1874_registration.json'
PROTOCOL = 'experiments/E1874_EDGE_ORIENTATION_PROTOCOL.md'
CODE = 'tools/E1874.py'
LAWS = ('BASE','NORMAL','SWAP','POOL')
CONTRASTS = ((1,0),(2,0),(3,0),(1,2),(1,3),(2,1),(2,3),(3,1),(3,2))
PANELS = ('NOVEL_FINAL','FINAL','NOVEL_BODY','BODY')
LIMITS = dict(novel_final=.05,normal_only=.03,swap_only=.03)
fixture = fused.fixture


class OrientationLaw(edge.EdgeLaw):
    def __init__(self,rows,audit):
        super().__init__(rows,audit)
        assert self.p_tot==self.s_tot
        self.orientation_cache = {}

    def oriented(self,w):
        if w not in self.orientation_cache:
            n = len(w)
            cuts,_ = self.cuts(n)
            total = self.parts.convolution[2][n]
            values = [[],[],[]]
            normal = swapped = False
            for j,c in cuts.items():
                k = n-j
                a,b = w[:j],w[j:]
                if j not in self.p_tot or k not in self.s_tot:
                    p = self.parts.words[a]*self.parts.words[b]
                    x = F(p,total) if self.audit else p/total
                    for table in values:
                        table.append(x)
                    continue
                p1,s1,p2,s2 = self.prefix[j][a],self.suffix[j][a],self.prefix[k][b],self.suffix[k][b]
                normal |= bool(p1*s2)
                swapped |= bool(s1*p2)
                den = self.p_tot[j]*self.p_tot[k]
                nums = p1*s2,s1*p2,(p1+s1)*(p2+s2)
                dens = den,den,4*den
                for table,num,d in zip(values,nums,dens,strict=True):
                    table.append(F(c,total)*F(num,d) if self.audit else c*num/(total*d))
            masses = tuple((float(sum(z)) if self.audit else fsum(z)) if total else None for z in values)
            self.orientation_cache[w] = masses,(normal,swapped)
        return self.orientation_cache[w]

    def probabilities(self,word):
        return self.law.probs(word)[0],*self.oriented(self.shared.convert(word))[0]

    def draw(self,n,m,weight,rng):
        cuts,table = self.cuts(n)
        if m and cuts and rng.random()<weight:
            j = fused.draw(table,rng)
            k = n-j
            if j in self.p_tot and k in self.s_tot:
                if m==1:
                    left,right = self.p_tab[j],self.s_tab[k]
                elif m==2:
                    left,right = self.s_tab[j],self.p_tab[k]
                else:
                    left = (self.p_tab[j],self.s_tab[j])[rng.randrange(2)]
                    right = (self.p_tab[k],self.s_tab[k])[rng.randrange(2)]
                return fused.draw(left,rng)+fused.draw(right,rng)
            words = self.parts.word_tables
            return fused.draw(words[j],rng)+fused.draw(words[k],rng)
        return self.shared.sample(n,2,0,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(lambda:[[],[]]) for _ in range(3)]
    for f in sorted({r['fold'] for r in rows}):
        budget()
        fit = [r for r in rows if r['fold']!=f]
        test = [r for r in rows if r['fold']==f]
        assert not ({r['group'] for r in fit}&{r['group'] for r in test})
        model = OrientationLaw(fit,audit)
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
        means,n = {},0
        for g,rows in groups.items():
            z = [q for r,known,q in rows if r==final and (known or not novel)]
            if z:
                means[g] = [fsum(x)/len(x) for x in zip(*z,strict=True)]
                n += len(z)
        contrasts = {}
        if len(means)>=2:
            for i,(a,b) in enumerate(CONTRASTS):
                stats,_ = effects.effect({g:v[a]-v[b] for g,v in means.items()},seed+len(CONTRASTS)*j+i,audit)
                contrasts[LAWS[a]+'_'+LAWS[b]] = stats|dict(passes=min(stats['mean'],*stats['deletion'])>.025 and stats['range'][0]>0)
        out[panel] = dict(groups=len(means),words=n,contrasts=contrasts)
    return out


def generate(query,laws,weights,stocks,budget,checkpoint,seed,view):
    def metrics(words):
        counts = defaultdict(Counter)
        for (g,f,_),w in zip(query,words,strict=True):
            c = counts[g]
            c['all'] += 1
            if w not in stocks[f]:
                c['novel'] += 1
                normal,swapped = laws[f].oriented(w)[1]
                c['normal_only'] += normal and not swapped
                c['swap_only'] += swapped and not normal
        novelty = [c['novel']/c['all'] for c in counts.values()]
        result = dict(novel_final=fsum(novelty)/len(novelty))
        for k in ('normal_only','swap_only'):
            ratios = [c[k]/c['novel'] for c in counts.values() if c['novel']]
            result[k] = fsum(ratios)/len(ratios) if ratios else None
        return result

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
        supported = Counter()
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            tuned = tune(train,audit,budget)
            weights[held] = [z['weight'] for z in tuned]
            law = laws[held] = OrientationLaw(train,audit)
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
                groups[r['group']].append((final,r['novel'],[log2(x) for x in p]))
                supported['FINAL' if final else 'BODY'] += r['novel'] and law.edge_supported(len(w))
                if final:
                    query.append((r['group'],held,w))
            training[str(held)] = dict(fit=len(train),query=len(test),tuning=tuned)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held]))
        seed = 1874000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        per_role = {}
        for role in ('FINAL','BODY'):
            q,all_words = forecast['NOVEL_'+role],forecast[role]
            support = q['groups']>=25 and q['words']>=200 and supported[role]>=100
            winners = []
            if support:
                for name in LAWS[1:]:
                    others = [m for m in LAWS[1:] if m!=name]
                    keys = [name+'_'+m for m in others]
                    if all(q['contrasts'][k]['passes'] for k in [name+'_BASE',*keys]) and all(
                            all_words['contrasts'][k]['mean']>=-.025 for k in keys):
                        winners.append(name)
            per_role[role] = dict(support=support,winners=winners,novel_supported=supported[role])
        views[v] = dict(forecast=forecast,generation=generation,training=training,decisions=per_role)
    decisions = {}
    for role in ('FINAL','BODY'):
        states = [v['decisions'][role] for v in views.values()]
        joint = [m for m in LAWS[1:] if all(m in z['winners'] for z in states)]
        decisions[role] = 'UNASSESSABLE' if not all(z['support'] for z in states) else joint[0] if joint else 'OPEN'
    joint_gen = [m for m in LAWS if all(all(x['passes'] for x in v['generation']['summary'][m].values()) for v in views.values())]
    state = decisions['FINAL']+'_'+decisions['BODY']
    return dict(outcome='EDGE_ORIENTATION_'+state,decision=dict(roles=decisions,joint_generation=joint_gen),
                views=views,source_policy_counts=policy)


def qualify():
    lines = [('a','b','axb'),('a','b','axb')]
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate(lines) for i,w in enumerate(z)]
    for audit in (False,True):
        model = OrientationLaw(rows,audit)
        a,b = (model.shared.convert(w)[0] for w in ('a','b'))
        words = {'ab':(1,0,.25),'ba':(0,1,.25),'aa':(0,0,.25),'bb':(0,0,.25)}
        for w,expected in words.items():
            assert model.probabilities(w)[1:]==expected
        assert model.oriented((a,b))[1]==(True,False)
        assert model.oriented((b,a))[1]==(False,True)
        for n in range(1,7):
            if not model.cuts(n)[0]:
                assert model.oriented((a,)*n)==((None,None,None),(False,False))
                continue
            for col in range(3):
                vocabulary = tuple(range(model.shared.size-1))
                q = {w:model.oriented(w)[0][col] for w in product(vocabulary,repeat=n)}
                assert abs(fsum(q.values())-1)<1e-12
                rng = Random(1874)
                draws = Counter(model.draw(n,col+1,1,rng) for _ in range(6000))
                assert all(abs(draws[w]/6000-p)<.025 for w,p in q.items())
        assert model.oriented(model.shared.convert('axba'))[1]==(False,False)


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
            assert len(p['generation']['simulations']['NORMAL'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact orientation and pooled component laws','orientation-exclusive support and width fallback','nested folds and conditional sampling','both full-size invented phases']))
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

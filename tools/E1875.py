"""Compare within-word and across-word join association at matched edges."""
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
OUT = 'results/E1875'
REG = 'data/metadata/E1875_registration.json'
PROTOCOL = 'experiments/E1875_FRAGMENT_JOIN_ASSOCIATION_PROTOCOL.md'
CODE = 'tools/E1875.py'
LAWS = ('BASE','NORMAL','WITHIN','ACROSS')
CONTRASTS = ((1,0),(2,0),(3,0),(1,2),(1,3),(2,1),(2,3),(3,1),(3,2))
PANELS = ('NOVEL_FINAL','FINAL','NOVEL_BODY','BODY')
LIMITS = dict(novel_final=.05,whole_cut_among_novel=.05,association=.02)
fixture = fused.fixture


def paired_counts(rows,convert):
    lines = defaultdict(list)
    for r in rows:
        lines[r['locus']].append((r['i'],convert(r['word'])))
    inside,outside = Counter(),Counter()
    for l,z in lines.items():
        z.sort()
        for (i,a),(j,b) in zip(z,z[1:]):
            assert j==i+1
            if min(len(a),len(b))<2:
                continue
            offset = int.from_bytes(sha256(encode([l,i])).digest()[:8],'big')%(len(a)+len(b)-2)
            w,k = (a,offset) if offset<len(a)-1 else (b,offset-(len(a)-1))
            inside[w[k],w[k+1]] += 1
            outside[a[-1],b[0]] += 1
    assert inside.total()==outside.total()
    return inside,outside


def association(counts,n):
    left,right = Counter(),Counter()
    for (a,b),c in counts.items():
        left[a] += c
        right[b] += c
    total = counts.total()
    return {(a,b):(counts[a,b]+1)/(counts[a,b]+(left[a]*right[b]/total if total else 0)+2)
            for a in range(n) for b in range(n)}


class Centered:
    def __init__(self,left,right,h,audit):
        ln,rn = left.total(),right.total()
        self.h = h
        self.row = {a:fsum(n*h[a,b]/rn for b,n in right.items()) for a in left}
        self.col = {b:fsum(n*h[a,b]/ln for a,n in left.items()) for b in right}
        self.mean = (fsum(a*b*h[x,y]/(ln*rn) for x,a in left.items() for y,b in right.items()) if audit else
                     fsum(n*self.row[a]/ln for a,n in left.items()))
        self.scale = max(self.row.values())+max(self.col.values())-self.mean
        self.upper = 1+.75*(1+self.mean)/self.scale if self.scale>0 else 1.

    def factor(self,a,b):
        if self.scale<=0:
            return 1.
        d = 1+.75*(self.h[a,b]-self.row[a]-self.col[b]+self.mean)/self.scale
        assert .25-1e-12<=d<=self.upper+1e-12
        return d


class JoinLaw(edge.EdgeLaw):
    def __init__(self,rows,audit):
        super().__init__(rows,audit)
        counts = paired_counts(rows,self.shared.convert)
        self.map_size = counts[0].total()
        self.maps = tuple(association(c,self.shared.size) for c in counts)
        self.map_distinct = self.maps[0]!=self.maps[1]
        self.map_sha = [sha256(encode(sorted((a,b,h) for (a,b),h in z.items()))).hexdigest() for z in self.maps]
        self.end,self.start = defaultdict(Counter),defaultdict(Counter)
        for j,z in self.prefix.items():
            for w,n in z.items():
                self.end[j][w[-1]] += n
        for j,z in self.suffix.items():
            for w,n in z.items():
                self.start[j][w[0]] += n
        self.factors = {}
        self.join_cache = {}

    def at_cut(self,j,k):
        key = j,k
        if key not in self.factors:
            self.factors[key] = tuple(Centered(self.end[j],self.start[k],h,self.audit) for h in self.maps)
        return self.factors[key]

    def probabilities(self,word):
        b = self.law.probs(word)[0]
        w = self.shared.convert(word)
        if w not in self.join_cache:
            n = len(w)
            cuts,_ = self.cuts(n)
            total = self.parts.convolution[2][n]
            values = [[],[],[]]
            for j,c in cuts.items():
                k = n-j
                a,z = w[:j],w[j:]
                if j not in self.p_tot or k not in self.s_tot:
                    mass = self.parts.words[a]*self.parts.words[z]/total
                    for v in values:
                        v.append(mass)
                    continue
                numerator = self.prefix[j][a]*self.suffix[k][z]
                if not numerator:
                    continue
                den = self.p_tot[j]*self.s_tot[k]
                mass = float(F(c,total)*F(numerator,den)) if self.audit else c*numerator/(total*den)
                values[0].append(mass)
                for v,factor in zip(values[1:],self.at_cut(j,k),strict=True):
                    v.append(mass*factor.factor(a[-1],z[0]))
            self.join_cache[w] = tuple(fsum(v) if total else None for v in values)
        return b,*self.join_cache[w]

    def observed_association(self,w):
        if len(w)<2:
            return None
        a,b = self.maps
        return fsum(a[x,y]-b[x,y] for x,y in zip(w,w[1:]))/(len(w)-1)

    def draw(self,n,m,weight,rng):
        cuts,table = self.cuts(n)
        if m and cuts and rng.random()<weight:
            j = fused.draw(table,rng)
            k = n-j
            if j not in self.p_tot or k not in self.s_tot:
                words = self.parts.word_tables
                return fused.draw(words[j],rng)+fused.draw(words[k],rng)
            factor = self.at_cut(j,k)[m-2] if m>=2 else None
            for _ in range(10000):
                a,b = fused.draw(self.p_tab[j],rng),fused.draw(self.s_tab[k],rng)
                if factor is None or rng.random()*factor.upper<=factor.factor(a[-1],b[0]):
                    return a+b
            raise RuntimeError('JOIN_SAMPLER_CAP')
        return self.shared.sample(n,2,0,rng)


def tune(rows,audit,budget):
    collected = [defaultdict(lambda:[[],[]]) for _ in range(3)]
    supports = []
    for f in sorted({r['fold'] for r in rows}):
        budget()
        fit = [r for r in rows if r['fold']!=f]
        test = [r for r in rows if r['fold']==f]
        assert not ({r['group'] for r in fit}&{r['group'] for r in test})
        model = JoinLaw(fit,audit)
        supports.append(dict(opportunities=model.map_size,distinct=model.map_distinct,sha=model.map_sha))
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
    return out,supports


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
        assoc = defaultdict(list)
        for (g,f,_),w in zip(query,words,strict=True):
            c = counts[g]
            c['all'] += 1
            if w not in stocks[f]:
                c['novel'] += 1
                c['whole'] += laws[f].decompose(w)
            a = laws[f].observed_association(w)
            if a is not None:
                assoc[g].append(a)
        novelty = [c['novel']/c['all'] for c in counts.values()]
        splits = [c['whole']/c['novel'] for c in counts.values() if c['novel']]
        associations = [fsum(z)/len(z) for z in assoc.values()]
        return dict(novel_final=fsum(novelty)/len(novelty),
                    whole_cut_among_novel=fsum(splits)/len(splits) if splits else None,
                    association=fsum(associations)/len(associations) if associations else None)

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
        gates = []
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            tuned,inner = tune(train,audit,budget)
            weights[held] = [z['weight'] for z in tuned]
            law = laws[held] = JoinLaw(train,audit)
            sh = law.shared
            outer = dict(opportunities=law.map_size,distinct=law.map_distinct,sha=law.map_sha)
            gates.extend([outer,*inner])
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
            training[str(held)] = dict(fit=len(train),query=len(test),tuning=tuned,outer_map=outer,inner_maps=inner)
            checkpoint(dict(view=v,fold=held,query=len(test),weights=weights[held]))
        seed = 1875000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(query,laws,weights,stocks,budget,checkpoint,seed+40,v)
        per_role = {}
        for role in ('FINAL','BODY'):
            q,all_words = forecast['NOVEL_'+role],forecast[role]
            support = q['groups']>=25 and q['words']>=200 and supported[role]>=100 and all(t['opportunities']>=500 and t['distinct'] for t in gates)
            winners = []
            if support:
                for name in ('WITHIN','ACROSS'):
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
        joint = [m for m in ('WITHIN','ACROSS') if all(m in z['winners'] for z in states)]
        decisions[role] = 'UNASSESSABLE' if not all(z['support'] for z in states) else joint[0] if joint else 'OPEN'
    joint_gen = [m for m in LAWS if all(all(x['passes'] for x in v['generation']['summary'][m].values()) for v in views.values())]
    state = decisions['FINAL']+'_'+decisions['BODY']
    return dict(outcome='FRAGMENT_JOIN_'+state,decision=dict(roles=decisions,joint_generation=joint_gen),
                views=views,source_policy_counts=policy)


def qualify():
    left,right = Counter({0:1,1:2}),Counter({0:3,1:1})
    h = {(a,b):float(a==b) for a,b in product(range(2),repeat=2)}
    for audit in (False,True):
        factor = Centered(left,right,h,audit)
        assert factor.factor(0,0)>1>factor.factor(0,1)
        for a in left:
            assert abs(fsum(n*factor.factor(a,b)/right.total() for b,n in right.items())-1)<1e-12
        for b in right:
            assert abs(fsum(n*factor.factor(a,b)/left.total() for a,n in left.items())-1)<1e-12
        lines = [('aa','bb','aaa'),('bb','aa','bbb')]
        rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
                for j,z in enumerate(lines) for i,w in enumerate(z)]
        law = JoinLaw(rows,audit)
        assert law.map_size==4 and law.map_distinct
        for n in range(1,7):
            if not law.cuts(n)[0]:
                assert law.probabilities('a'*n)[1:]==(None,None,None)
                continue
            words = [''.join(x) for x in product('ab',repeat=n)]
            for m in (1,2,3):
                p = {law.shared.convert(w):law.probabilities(w)[m] for w in words}
                assert abs(fsum(p.values())-1)<1e-12
                rng = Random(1875)
                count = Counter(law.draw(n,m,1,rng) for _ in range(6000))
                assert all(abs(count[w]/6000-x)<.025 for w,x in p.items())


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
        checks=['exact centered fragment marginals','matched join-map opportunities and width fallback','nested folds and conditional rejection sampling','both full-size invented phases']))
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

"""Compare conditional spelling fusion with a forward complete-word law."""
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
spelling, effects = fused.spelling, fused.effects
SOURCE = fused.SOURCE
OUT = 'results/E1863'
REG = 'data/metadata/E1863_registration.json'
PROTOCOL = 'experiments/E1863_FUSION_PREDICTS_WIDTH_PROTOCOL.md'
CODE = 'tools/E1863.py'
LAWS = ('BASE','CONDITIONAL_FUSE','FORWARD_FUSE','FORWARD_SEQUENCE')
CONTRASTS = ((2,0),(2,3),(2,1),(1,0))
PANELS = ('NOVEL_FINAL','FINAL','FINAL_WIDTH','FINAL_SPELLING','ALL')
LIMITS = spelling.LIMITS | {'final_width':.25,'long_final':.03}
fixture = fused.fixture


def width_prior(width):
    return 2.0**-width


class WidthLaw:
    def __init__(self,rows,audit):
        self.audit = audit
        self.law = fused.Law(rows,audit)
        self.parts = self.law.fusion
        self.widths = defaultdict(Counter)
        for row in rows:
            self.widths[row['role']][len(row['word'])] += 1
        self.width_n = {role:c.total() for role,c in self.widths.items()}
        self.width_tables = {role:fused.table(c) for role,c in self.widths.items()}
        self.piece_table = fused.table(self.parts.words)
        seq = {2:Counter(),3:Counter()}
        for (k,_),c in self.parts.observed.items():
            seq[k].update(c)
        self.sequence_n = {k:c.total() for k,c in seq.items()}
        self.sequence_tables = {k:fused.table(c) for k,c in seq.items() if c}
        self.support = len(self.sequence_tables)==2
        self.cache = {}

    def baseline_width(self,n,role):
        return (self.widths[role][n]+8*width_prior(n))/(self.width_n[role]+8)

    def component_widths(self,n):
        p = self.parts
        return tuple(fsum((p.convolution[k][n]/self.piece_table[1][-1]**k if m==0 else
                          p.sequence_total.get((k,n),0)/self.sequence_n[k])/2 for k in (2,3))
                     for m in (0,1))

    def forward(self,w):
        if w not in self.cache:
            p,n = self.parts,len(w)
            if self.audit:
                masses = [F(),F()]
                for k in (2,3):
                    arbitrary = p.convolution[k][n]
                    if arbitrary:
                        masses[0] += F(p.numerator(w,k),arbitrary)*F(arbitrary,self.piece_table[1][-1]**k)/2
                    observed = p.sequence_total.get((k,n),0)
                    if observed:
                        masses[1] += F(p.observed[k,n][w],observed)*F(observed,self.sequence_n[k])/2
                values = tuple(map(float,masses))
            else:
                values = (fsum(p.numerator(w,k)/self.piece_table[1][-1]**k for k in (2,3))/2,
                          fsum(p.observed[k,n][w]/self.sequence_n[k] for k in (2,3))/2)
            self.cache[w] = values
        return self.cache[w]

    def probabilities(self,w,role):
        n = len(w)
        b,conditional,_ = self.law.probs(w)
        width = self.baseline_width(n,role)
        joint = width*b
        if role!=2 or not self.support:
            return joint,width,(joint,)*3,(width,)*3
        token = self.law.shared.convert(w)
        return (joint,width,(width*conditional if conditional is not None else joint,*self.forward(token)),
                (width,*self.component_widths(n)))

    def baseline_draw_width(self,role,rng):
        n = self.width_n[role]
        if rng.randrange(n+8)<n:
            return fused.draw(self.width_tables[role],rng)
        width = 1
        while not rng.getrandbits(1):
            width += 1
        return width

    def draw(self,role,model,weight,rng):
        branch = model and self.support and role==2 and rng.random()<weight
        if branch and model>=2:
            k = 2+rng.randrange(2)
            if model==3:
                return fused.draw(self.sequence_tables[k],rng)
            return sum((fused.draw(self.piece_table,rng) for _ in range(k)),())
        width = self.baseline_draw_width(role,rng)
        token = self.parts.sample(width,1,rng) if branch else None
        return self.law.shared.sample(width,role,0,rng) if token is None else token


def tune(train,audit,budget):
    collected = [defaultdict(list) for _ in range(3)]
    support = True
    for fold in sorted({r['fold'] for r in train}):
        budget()
        fit = [r for r in train if r['fold']!=fold]
        query = [r for r in train if r['fold']==fold and r['role']==2]
        assert not ({r['group'] for r in fit}&{r['group'] for r in query})
        model = WidthLaw(fit,audit)
        support &= model.support
        for i,r in enumerate(query):
            if i%100==0:
                budget()
            q,_,parts,_ = model.probabilities(r['word'],2)
            for p,tab in zip(parts,collected,strict=True):
                tab[r['group']].append([log2(fused.mix(q,p,z)) for z in fused.GRID])
    choices, summaries = [],[]
    for tab in collected:
        s = [fsum(fsum(row[k] for row in zz)/len(zz) for zz in tab.values())/len(tab) for k in range(len(fused.GRID))]
        i = next(i for i,v in enumerate(s) if v>=max(s)-1e-12)
        choices.append(fused.GRID[i])
        summaries.append(dict(weight=fused.GRID[i],scores=s,groups=len(tab),finals=sum(map(len,tab.values()))))
    return choices,summaries,support


def score(rows,seed,audit):
    out = {}
    for j,panel in enumerate(PANELS):
        means,count = {},0
        for group,rr in rows.items():
            values = []
            for r,joint,width in rr:
                if panel!='ALL' and r['role']!=2 or panel=='NOVEL_FINAL' and not r['novel']:
                    continue
                if panel=='FINAL_WIDTH':
                    values.append(width)
                elif panel=='FINAL_SPELLING':
                    values.append([a-b for a,b in zip(joint,width,strict=True)])
                else:
                    values.append(joint)
            if values:
                means[group] = [fsum(v)/len(v) for v in zip(*values,strict=True)]
                count += len(values)
        contrasts = {}
        for i,(a,b) in enumerate(CONTRASTS):
            stats,_ = effects.effect({g:r[a]-r[b] for g,r in means.items()},seed+4*j+i,audit)
            stats['wins'] = min(stats['mean'],*stats['deletion'])>.025 and stats['range'][0]>0
            stats['noninferior'] = min(stats['mean'],*stats['deletion'],stats['range'][0])>-.05
            contrasts[LAWS[a]+'_'+LAWS[b]] = stats
        out[panel] = dict(groups=len(means),words=count,contrasts=contrasts)
    for label in out['FINAL']['contrasts']:
        a,b,c = (out[p]['contrasts'][label]['mean'] for p in ('FINAL','FINAL_WIDTH','FINAL_SPELLING'))
        assert abs(a-b-c)<1e-12
    return out


def generate(geo,words,laws,weights,stock,audit,budget,checkpoint,seed,view):
    order = spelling.blocks(geo)
    finals = defaultdict(list)
    for i,r in enumerate(geo):
        if r['role']==2:
            finals[r['group']].append(i)

    def metrics(tokens):
        result = spelling.metrics(geo,order,tokens,stock,audit)
        for name,val in [('final_width',len),('long_final',lambda w:len(w)>=8)]:
            result[name] = fsum(fsum(val(tokens[i]) for i in ids)/len(ids) for ids in finals.values())/len(finals)
        return result

    observed = metrics(words)
    cohorts = {m:[] for m in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            sampled = []
            for i,r in enumerate(geo):
                if i%1000==0:
                    budget()
                fold = r['fold']
                sampled.append(laws[fold].draw(r['role'],m,weights[fold][m-1] if m else 0,rng))
            cohorts[name].append(dict(metrics=metrics(sampled),sha=sha256(encode(sampled)).hexdigest()))
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,rows in cohorts.items():
        summary[name] = {}
        for metric,tol in LIMITS.items():
            values = [r['metrics'][metric] for r in rows]
            a,b,c = min(values),median(values),max(values)
            summary[name][metric] = dict(low=a,median=b,high=c,passes=a<=observed[metric]<=c and abs(b-observed[metric])<=tol)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        laws,weights,stocks,training = {},{},{},{}
        groups = defaultdict(list)
        words = [None]*len(rows)
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            query = [i for i,r in enumerate(rows) if r['fold']==held]
            assert not ({r['group'] for r in train}&{rows[i]['group'] for i in query})
            weights[held],receipt,support = tune(train,audit,budget)
            model = laws[held] = WidthLaw(train,audit)
            stock = {w for r in lines.values() if r['fold']!=held for w in r['tokens']}
            shared = model.law.shared
            stocks[held] = {shared.convert(w) for w in stock if all(c in shared.alphabet for c in w)}
            for i in query:
                r = rows[i]
                words[i] = shared.convert(r['word'])
                joint,width,parts,part_widths = model.probabilities(r['word'],r['role'])
                def panel(value,alternatives):
                    return [log2(value),*(log2(fused.mix(value,p,z)) for p,z in zip(alternatives,weights[held],strict=True))]
                groups[r['group']].append((r,panel(joint,parts),panel(width,part_widths)))
            training[str(held)] = dict(train=len(train),query=len(query),weights=receipt,support=support and model.support)
            checkpoint(dict(view=v,fold=held,train=len(train),query=len(query),weights=weights[held],support=support and model.support))
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],index=r['i']) for r in rows]
        seed = 1863000+100*vi
        forecast = score(groups,seed,audit)
        generation = generate(geo,words,laws,weights,stocks,audit,budget,checkpoint,seed+40,v)
        z = forecast['NOVEL_FINAL']
        support = z['groups']>=25 and z['words']>=200 and all(t['support'] for t in training.values())
        primary = z['contrasts']
        width = forecast['FINAL_WIDTH']['contrasts']
        gen = generation['summary']['FORWARD_FUSE']
        views[v] = dict(forecast=forecast,training=training,generation=generation,support=support,
            decision=dict(conditional_wins=primary['CONDITIONAL_FUSE_BASE']['wins'],
                forward_wins=all(primary[k]['wins'] for k in ('FORWARD_FUSE_BASE','FORWARD_FUSE_FORWARD_SEQUENCE')),
                spelling_noninferior=primary['FORWARD_FUSE_CONDITIONAL_FUSE']['noninferior'],
                width_noninferior=width['FORWARD_FUSE_CONDITIONAL_FUSE']['noninferior'],
                generation=all(gen[k]['passes'] for k in ('novel_final','final_width','long_final'))))
    passed = all(all(val for k,val in p['decision'].items() if k!='conditional_wins') for p in views.values())
    state = 'UNASSESSABLE' if not all(p['support'] for p in views.values()) else 'FORWARD_FUSE' if passed else 'OPEN'
    return dict(outcome='FUSION_WIDTH_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        lines = [('a','b','a'),('b','b','ab')]
        rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
                for j,z in enumerate(lines) for i,w in enumerate(z)]
        m = WidthLaw(rows,audit)
        for role in (1,2):
            assert abs(fsum(m.baseline_width(n,role) for n in range(1,100))-1)<1e-12
        for col in (0,1):
            assert abs(fsum(m.component_widths(n)[col] for n in range(1,7))-1)<1e-12
            for n in range(1,7):
                q = fsum(m.forward(w)[col] for w in product(range(2),repeat=n))
                assert abs(q-m.component_widths(n)[col])<1e-12
        a,b = (m.law.shared.convert(w)[0] for w in ('a','b'))
        assert m.forward((a,b))[1]>m.forward((a,b))[0]>0
        assert m.forward((a,a))[0]>0 and m.forward((a,a))[1]==0
        rng = Random(1863)
        for model in (2,3):
            draws = [m.draw(2,model,1,rng) for _ in range(8000)]
            assert all(m.forward(w)[model-2]>0 for w in set(draws))
            for n in range(2,7):
                assert abs(sum(len(w)==n for w in draws)/len(draws)-m.component_widths(n)[model-2])<.025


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
        checks=['exhaustive width and forward component normalization','conditional and joint score decomposition','nested fold and sampler controls','both full-size invented phases']))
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

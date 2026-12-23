"""Test recurrence after supplying exact familiarity at every held slot."""
from collections import Counter, defaultdict
from hashlib import sha256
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
from tools import E1885 as line, E1862 as paired

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
fused,spelling,effects,roles,mix = line.fused,line.spelling,line.effects,line.roles,line.mix
SOURCE = line.SOURCE
OUT = 'results/E1886'
REG = 'data/metadata/E1886_registration.json'
PROTOCOL = 'experiments/E1886_FAMILIARITY_CONDITIONED_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1886.py'
LAWS = ('IID_MIX','LABEL_MIX','LABEL_BASE')
RECURRENCE = ('adjacent_edit','cross_role_exact')
PANELS = ('ALL','NOVEL_BODY','NOVEL_FINAL','FAMILIAR_BODY','FAMILIAR_FINAL')
fixture = line.fixture


class Conditioned:
    def __init__(self,model,weight,words):
        self.model,self.weight = model,weight
        self.stock = set()
        self.by_width = defaultdict(list)
        for w in sorted(words):
            if all(s in model.shared.alphabet for s in w):
                token = model.shared.convert(w)
                assert token not in self.stock
                self.stock.add(token)
                self.by_width[len(w)].append((w,token))
        self.contexts = {}

    def probabilities(self,w):
        b,_,_,part = self.model.probabilities(w)
        return fused.mix(b,part,self.weight),b

    def context(self,width,model):
        key = width,model
        if key not in self.contexts:
            values = {token:self.probabilities(w)[model] for w,token in self.by_width[width]}
            mass = fsum(values.values())
            assert 0<=mass<=1.+1e-12
            table = paired.distribution(values)[1] if values else None
            self.contexts[key] = mass,table
        return self.contexts[key]

    def event(self,width,novel,model):
        mass,_ = self.context(width,model)
        return 1-mass if novel else mass

    def sample(self,width,novel,model,rng):
        if not novel:
            _,table = self.context(width,model)
            assert table is not None
            return paired.draw(table,rng)
        for _ in range(10000):
            w = self.model.draw(width,3 if model==0 else 0,self.weight,rng)
            if w not in self.stock:
                return w
        raise RuntimeError('NOVEL_REJECTION_CAP')


def generate(geo,words,labels,states,audit,budget,checkpoint,seed,view):
    order = spelling.blocks(geo)
    stock = {f:s.stock for f,s in states.items()}
    laws = {f:s.model for f,s in states.items()}
    observed = line.metrics(geo,order,words,stock,laws,audit)
    cohorts = {k:[] for k in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            output = []
            for i,(r,n) in enumerate(zip(geo,labels,strict=True)):
                if i%1000==0:
                    budget()
                model = states[r['fold']]
                w = (model.sample(r['width'],n,m-1,rng) if m else
                     model.model.draw(r['width'],3,model.weight,rng))
                assert len(w)==r['width']
                if m:
                    assert (w not in model.stock)==n
                output.append(w)
            metrics = line.metrics(geo,order,output,stock,laws,audit)
            if m:
                assert all(metrics[k]==observed[k] for k in ('novel_body','novel_final'))
            cohorts[name].append(dict(metrics=metrics,sha=sha256(encode(output)).hexdigest()))
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,rows in cohorts.items():
        summary[name] = {}
        for k,tol in line.LIMITS.items():
            points = [r['metrics'][k] for r in rows]
            if observed[k] is None or any(x is None for x in points):
                summary[name][k] = dict(passes=False,deficit=False)
                continue
            lo,mid,hi = min(points),median(points),max(points)
            summary[name][k] = dict(low=lo,median=mid,high=hi,
                passes=lo<=observed[k]<=hi and abs(mid-observed[k])<=tol,
                deficit=observed[k]>hi and observed[k]-mid>tol)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def score(groups,seed,audit):
    out = {}
    for i,panel in enumerate(PANELS):
        per_group,count = {},0
        for g,rows in groups.items():
            z = [value for final,novel,value in rows if panel=='ALL' or
                 (final==panel.endswith('FINAL') and novel==panel.startswith('NOVEL'))]
            if z:
                per_group[g] = fsum(z)/len(z)
                count += len(z)
        out[panel] = dict(groups=len(per_group),words=count,effect=effects.effect(per_group,seed+i,audit)[0] if len(per_group)>=2 else None)
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        states,training,groups = {},{},defaultdict(list)
        words,labels = [None]*len(rows),[None]*len(rows)
        gate_failures = []
        mismatch = Counter()
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            query = [j for j,r in enumerate(rows) if r['fold']==held]
            assert not ({r['group'] for r in train}&{rows[j]['group'] for j in query})
            tuning = roles.tune(train,audit,budget)
            model = mix.MixtureLaw(train,audit)
            fit_vocab = {w for z in lines.values() if z['fold']!=held for w in z['tokens']}
            state = states[held] = Conditioned(model,tuning[2]['weight'],fit_vocab)
            context = {}
            for i in query:
                r = rows[i]
                w = r['word']
                token = words[i] = model.shared.convert(w)
                novel = labels[i] = token not in state.stock
                final = r['role']==2
                mismatch['final' if final else 'body'] += novel!=r['novel']
                key = len(w),novel
                if key not in context:
                    context[key] = [state.event(*key,k) for k in (0,1)]
                masses = context[key]
                if min(masses)<=0:
                    continue
                p,q = state.probabilities(w)
                a,b = [log2(x/m) for x,m in zip((p,q),masses,strict=True)]
                groups[r['group']].append((final,novel,a-b))
            for (width,novel),p in sorted(context.items()):
                if min(p)<.001 if novel else min(p)<=0:
                    gate_failures.append(dict(fold=held,width=width,novel=novel,mass=p))
            training[str(held)] = dict(fit=len(train),query=len(query),tuning=tuning,
                event_masses=[dict(width=w,novel=n,mass=p) for (w,n),p in sorted(context.items())])
            checkpoint(dict(view=v,fold=held,query=len(query),weight=tuning[2]['weight'],gates=len(gate_failures)))
        seed = 1886000+100*vi
        forecast = score(groups,seed,audit)
        ns = (forecast['NOVEL_BODY']['words'],forecast['NOVEL_FINAL']['words'])
        support = len(groups)>=25 and ns[0]>=400 and ns[1]>=200 and not gate_failures
        generation = generate(geo,words,labels,states,audit,budget,checkpoint,seed+40,v) if support else None
        views[v] = dict(forecast=forecast,generation=generation,training=training,support=support,
                        gate_failures=gate_failures,label_disagreement=dict(mismatch),geometry_sha=sha256(encode(geo)).hexdigest())
    supported = all(z['support'] for z in views.values())
    deficits,adequacy = [],[]
    if supported:
        for k in RECURRENCE:
            if all(z['generation']['summary'][m][k]['deficit'] for z in views.values() for m in LAWS[1:]):
                deficits.append(k)
            if all(z['generation']['summary']['LABEL_MIX'][k]['passes'] for z in views.values()):
                adequacy.append(k)
    status = 'UNASSESSABLE' if not supported else 'RESIDUAL_BOTH' if len(deficits)==2 else (
        'LABEL_MIX_ADEQUATE' if len(adequacy)==2 else 'OPEN')
    return dict(outcome='FAMILIARITY_RECURRENCE_'+status,decision=dict(status=status,
                deficits=deficits,adequacy=adequacy),views=views,source_policy_counts=policy)


def qualify():
    rows = [dict(word=w,role=2 if i==2 else 1,locus=j,i=i)
            for j,z in enumerate([('a','b','ab'),('b','a','ba')]) for i,w in enumerate(z)]
    for audit in (False,True):
        model = mix.MixtureLaw(rows,audit)
        state = Conditioned(model,.25,{'a','ab'})
        for width in (1,2):
            for k in (0,1):
                p = state.event(width,False,k)
                q = state.event(width,True,k)
                assert 0<p<1 and p+q==1
                rng = Random(1886)
                for n in (False,True):
                    for _ in range(100):
                        w = state.sample(width,n,k,rng)
                        assert len(w)==width and (w not in state.stock)==n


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
            assert p['support'] and len(p['generation']['simulations']['LABEL_MIX'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact familiar mass and novel complement','conditional label-preserving sampling','full-layout recurrence and held score checks','both full-size invented phases']))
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

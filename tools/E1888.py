# E1888: compare disjoint pairing with a chain at fixed mixed spelling marginals.
from collections import defaultdict
from hashlib import sha256
from math import fsum, log2
from random import Random
from statistics import median
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1886 as previous, E1862 as pair, E1885 as line, E1887 as paired

base, page, aligned, edits = previous.base, previous.page, previous.aligned, previous.edits
spelling, mix, roles, encode = previous.spelling, previous.mix, previous.roles, previous.encode
SOURCE = previous.SOURCE
OUT = 'results/E1888'
REG = 'data/metadata/E1888_registration.json'
PROTOCOL = 'experiments/E1888_ADJACENT_CHAIN_AT_MIXED_MARGINALS_PROTOCOL.md'
CODE = 'tools/E1888.py'
NAMES = ('IID_MIX','PAIRED_MIX','CHAIN_MIX')
COMPARISONS = ('CHAIN_MIX_IID_MIX','CHAIN_MIX_PAIRED_MIX')
INVARIANTS = ('novel_body','novel_final','whole_cut_among_novel')


class Chain(paired.Coupled):
    def sample_line(self,slots,mode,strength,words_rng,pair_rng):
        words = super().sample_line(slots,0,0.,words_rng,pair_rng)
        if mode and strength:
            contexts = [(r['width'],r['role']==2) for r in slots]
            edges = range(pair_rng.randrange(2),len(words)-1,2) if mode==1 else range(len(words)-1)
            for j in edges:
                x,y = words[j:j+2]
                if x in self.stock and y in self.stock:
                    law = self.pair(0,contexts[j],contexts[j+1])
                    if law is not None:
                        words[j+1] = law.right(x,strength,pair_rng)
        assert all(len(w)==r['width'] for w,r in zip(words,slots,strict=True))
        return words


def chain_gain(parities,strength):
    return fsum(log2(1+strength*z) for terms in parities for z in terms)


def fit(rows,audit,budget):
    weight = roles.tune(rows,audit,budget)[2]['weight']
    return Chain(rows,paired.Spelling(rows,audit),weight,audit,budget)


def calibrate(model,lines,budget):
    groups = defaultdict(list)
    for i,z in enumerate(lines):
        if i%100==0:
            budget()
        (parities,_),_ = model.features(z)
        scores = [[law(parities,t) for t in pair.GRID] for law in (pair.line_gain,chain_gain)]
        groups[z[0]['group']].append((len(z),scores))
    receipts = []
    for mode in (0,1):
        means = [fsum(fsum(scores[mode][i] for _,scores in z)/sum(n for n,_ in z)
                      for z in groups.values())/len(groups) for i in range(len(pair.GRID))]
        best = next(i for i,m in enumerate(means) if m>=max(means)-1e-12)
        receipts.append(dict(weight=pair.GRID[best],scores=means,groups=len(groups)))
    return [r['weight'] for r in receipts],receipts


def score(groups,seed,audit):
    scores = {}
    for i,name in enumerate(COMPARISONS):
        values = {g:fsum(r[i+1] for r in z)/sum(r[0] for r in z) for g,z in groups.items()}
        q,_ = pair.fused.effects.effect(values,seed+i,audit)
        scores[name] = q|dict(passes=min(q['mean'],*q['deletion'])>.015 and q['range'][0]>0)
    return scores


def generate(geo,actual,models,weights,stock,seed,audit,budget,checkpoint,view):
    order = spelling.blocks(geo)
    ids = [ix for _,ls in order for _,ix in ls]
    laws = {f:m.law for f,m in models.items()}
    observed = line.metrics(geo,order,actual,stock,laws,audit)
    cohorts = {name:[] for name in NAMES}
    for j in range(spelling.REPLICATES):
        for mode,name in enumerate(NAMES):
            word_rng,pair_rng = Random(seed+j),Random(seed+1000+j)
            output = [None]*len(geo)
            for i,indices in enumerate(ids):
                if i%100==0:
                    budget()
                slots = [geo[k] for k in indices]
                f = slots[0]['fold']
                strength = weights[f][mode-1] if mode else 0.
                words = models[f].sample_line(slots,mode,strength,word_rng,pair_rng)
                for k,w in zip(indices,words,strict=True):
                    output[k] = w
            z = line.metrics(geo,order,output,stock,laws,audit)
            if mode:
                assert all(z[k]==cohorts['IID_MIX'][j]['metrics'][k] for k in INVARIANTS)
            cohorts[name].append(dict(metrics=z,sha=sha256(encode(output)).hexdigest()))
        checkpoint(dict(view=view,replicate=j+1))
    summary = {}
    for name,z in cohorts.items():
        summary[name] = {}
        for k,tol in line.LIMITS.items():
            values = [r['metrics'][k] for r in z]
            if observed[k] is None or any(x is None for x in values):
                summary[name][k] = dict(passes=False)
                continue
            lo,mid,hi = min(values),median(values),max(values)
            summary[name][k] = dict(low=lo,median=mid,high=hi,
                passes=lo<=observed[k]<=hi and abs(mid-observed[k])<=tol)
    return dict(observed=observed,summary=summary,simulations=cohorts)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,source) in enumerate(entries.items()):
        rows = spelling.project(source,audit,budget)
        ids = sorted({r['fold'] for r in rows})
        models,weights,stock,training = {},{},{},{}
        groups = defaultdict(list)
        known = 0
        for i,held in enumerate(ids):
            budget()
            cal = ids[(i+1)%len(ids)]
            build = [r for r in rows if r['fold'] not in (held,cal)]
            develop = pair.lines_of([r for r in rows if r['fold']==cal])
            provisional = fit(build,audit,budget)
            weights[held],receipts = calibrate(provisional,develop,budget)
            train = [r for r in rows if r['fold']!=held]
            query = pair.lines_of([r for r in rows if r['fold']==held])
            assert not ({r['group'] for r in train}&{z[0]['group'] for z in query})
            model = models[held] = fit(train,audit,budget)
            alphabet = model.law.shared.alphabet
            stock[held] = {model.law.shared.convert(w) for z in source.values() if z['fold']!=held
                           for w in z['tokens'] if all(c in alphabet for c in w)}
            assert model.stock<=stock[held]
            for j,z in enumerate(query):
                if j%100==0:
                    budget()
                (parities,_),n = model.features(z)
                known += n
                p,c = weights[held]
                paired_gain = pair.line_gain(parities,p)
                gain = chain_gain(parities,c)
                groups[z[0]['group']].append((len(z),gain,gain-paired_gain))
            training[str(held)] = dict(mix_weight=model.weight,
                calibration_mix_weight=provisional.weight,strengths=receipts)
            checkpoint(dict(view=v,fold=held,calibration_fold=cal,weights=weights[held],mix_weight=model.weight))
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        actual = [models[r['fold']].law.shared.convert(r['word']) for r in rows]
        seed = 1888000+100*vi
        support = len(rows)>=400 and len(groups)>=20 and known>=100
        views[v] = dict(words=len(rows),groups=len(groups),known_pairs=known,training=training,
            support=support,contrasts=score(groups,seed,audit),
            generation=generate(geo,actual,models,weights,stock,seed+40,audit,budget,checkpoint,v) if support else None)
    support = all(z['support'] for z in views.values())
    score_win = support and all(x['passes'] for z in views.values() for x in z['contrasts'].values())
    local = support and all(z['generation']['summary']['CHAIN_MIX']['adjacent_edit']['passes'] for z in views.values())
    status = 'UNASSESSABLE' if not support else 'COMPLEMENT' if score_win and local else 'OPEN'
    return dict(outcome='MIXED_MARGINAL_ADJACENT_CHAIN_'+status,decision=dict(status=status,
        score_win=score_win,local_calibration=local),views=views,source_policy_counts=policy)


def qualify():
    paired.qualify()
    rows = [dict(word=w,role=1+(i%2),locus='owned',i=i)
            for i,w in enumerate(('aa','ab','ba','bb','aba','abb','baa'))]
    model = Chain(rows,paired.Spelling(rows,False),.25,False,lambda:None)
    left = model.pair(0,(2,False),(3,True))
    right = model.pair(0,(3,True),(2,False))
    assert left.q==right.p
    stock = [(x,y,z,left.p[x]*left.q[y]*right.q[z]*(1+.95*left.feature(x,y))*
              (1+.95*right.feature(y,z))) for x in left.p for y in left.q for z in right.q]
    for axis,marginal in enumerate((left.p,left.q,right.q)):
        for w,p in marginal.items():
            assert abs(fsum(r[3] for r in stock if r[axis]==w)-p)<1e-12
    slots = [dict(width=n,role=1+(i%2)) for i,n in enumerate((2,3,2,3))]
    for seed in range(60):
        drawn = [model.sample_line(slots,mode,.95,Random(seed),Random(seed+1000)) for mode in range(3)]
        expected = [w in model.stock for w in drawn[0]]
        assert all([w in model.stock for w in z]==expected for z in drawn[1:])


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
            for r,split,folds in previous.fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['words']>=(5000 if name.startswith('ZL') else 12676)
            assert p['support'] and len(p['generation']['simulations']['CHAIN_MIX'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['inherited pair kernel checks','all three marginals in an enumerated chain','width and membership invariance','both full-size invented phases']))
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

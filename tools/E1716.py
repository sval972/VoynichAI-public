"""Replace a normalized run class within a complete retained-word model."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, product
from math import fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import re
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1715 as transfer

fresh,reuse,prior = transfer.fresh,transfer.reuse,transfer.prior
base,page,edits,aligned,encode = transfer.base,transfer.page,transfer.edits,transfer.aligned,transfer.encode
SOURCE = transfer.SOURCE
OUT = 'results/E1716'
REG = 'data/metadata/E1716_registration.json'
PROTOCOL = 'experiments/E1716_UNSUPPLIED_RUN_CLASS_PROTOCOL.md'
CODE = 'tools/E1716.py'
MODELS = ('BASE','MATCHED','CALIBRATED')
ROLES = transfer.ROLES
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
EOS = len(ALPHABET)
INDEX = {c:i for i,c in enumerate(ALPHABET)}
SIGN = INDEX['i']
PANELS = {'FULL':(500,20),'CLASS':(200,20),'NOVEL':(80,15),'NOVEL_CLASS':(80,15)}
METRICS = ('class_rate','S2','S3','width','novel','repeat','class_stretch')
MARGINS = (.02,.05,.02,.5,.05,.005,.005)


def typed(word,audit=False):
    if audit:
        m = re.fullmatch(r'([^i]+)(i+)([^i]+)',word)
        return ((m[1],m[3]),len(m[2])) if m else None
    start = word.find('i')
    if start<=0:
        return None
    stop = start+1
    while stop<len(word) and word[stop]=='i':
        stop += 1
    if stop==len(word) or 'i' in word[stop:]:
        return None
    return (word[:start],word[stop:]),stop-start


def project(records,audit,budget):
    rows = []
    for locus,r in sorted(records.items()):
        budget()
        words = r['tokens']
        for i,w in enumerate(words[1:],1):
            assert w and not set(w)-set(ALPHABET)
            rows.append(dict(locus=locus,page=r['page'],group=r['group'],fold=r['fold'],
                source_line_start=r['role']['source_line_start'],i=i,
                role=prior.prefix.role(i,len(words)),word=w,kind=typed(w,audit)))
    key = lambda r:(r['page'],r['source_line_start'],r['i'])
    assert len({key(r) for r in rows})==len(rows)
    return sorted(rows,key=key)


def absorbing(initial,trans,target,audit):
    others = [j for j in range(len(initial)) if j!=target]
    T = trans[np.ix_(others,others)]
    stop = trans[others,-1]
    into = trans[others,target]
    exits = trans[target,others]
    stay = trans[target,target]
    if audit:
        before = np.zeros(len(others))
        after = np.zeros(len(others))
        running = 0.
        contraction = 1-float(min(trans[:,-1]))
        for _ in range(20000):
            b = T@before + into*running
            a = stop + T@after
            r = stay*running + float(exits@after)
            change = max(float(np.max(np.abs(before-b))),float(np.max(np.abs(after-a))),abs(r-running))
            before,after,running = b,a,r
            if change/(1-contraction)<1e-13:
                break
        else:
            raise ValueError('ABSORPTION_CONTRACTION_CAP')
    else:
        A = np.eye(len(others))-T
        after = np.linalg.solve(A,stop)
        running = float(exits@after)/(1-stay)
        before = np.linalg.solve(A,into*running)
    mass = float(initial[others]@before)
    assert 0<mass<1
    return mass


def word_model(rows,audit,need_class):
    table = {r:[] for r in ROLES}
    for r in rows:
        table[r['role']].append(r)
    out = {}
    for role,items in table.items():
        counts = np.zeros((EOS+1,EOS+1),dtype=np.int64)
        for r in items:
            sequence = [EOS,*[INDEX[c] for c in r['word']],EOS]
            for a,b in zip(sequence,sequence[1:]):
                counts[a,b] += 1
        marginal = counts.sum(axis=0)
        smooth = (10*marginal+1)/(10*sum(marginal)+EOS+1)
        transition = (counts+20*smooth)/(counts.sum(axis=1)[:,None]+20)
        assert np.max(np.abs(transition.sum(axis=1)-1))<1e-12 and transition.min()>0
        initial = transition[EOS,:EOS]
        initial = initial/initial.sum()
        empirical = transfer.group_weights([r | dict(shape=r['word']) for r in items])
        stock = sorted(empirical)
        cdf = list(accumulate(empirical[w] for w in stock))
        spec = dict(p0=initial,trans=transition[:EOS],start_cdf=list(accumulate(initial)),
                    cdf=[list(accumulate(row)) for row in transition[:EOS]],
                    empirical=empirical,stock=stock,stock_cdf=cdf,mix=.5 if stock else 0.,cache={})
        if need_class:
            q = absorbing(initial,spec['trans'],SIGN,audit)
            p = fsum(empirical[w] for w in stock if typed(w,audit))
            spec['class_mass'] = spec['mix']*p+(1-spec['mix'])*q
            groups = len({r['group'] for r in items})
            spec['learned_mass'] = (p*groups+.5)/(groups+1)
        out[role] = spec
    return out


def baseline(spec,word):
    if word not in spec['cache']:
        units = [INDEX[c] for c in word]
        p = spec['p0'][units[0]]
        for a,b in zip(units,[*units[1:],EOS],strict=True):
            p *= spec['trans'][a,b]
        spec['cache'][word] = spec['mix']*spec['empirical'].get(word,0.)+(1-spec['mix'])*p
    return float(spec['cache'][word])


def choose(cdf,rng):
    return min(len(cdf)-1,bisect_right(cdf,rng.random()*cdf[-1]))


def draw_baseline(spec,rng):
    if rng.random()<spec['mix']:
        return spec['stock'][choose(spec['stock_cdf'],rng)]
    i = choose(spec['start_cdf'],rng)
    word = [ALPHABET[i]]
    while True:
        i = choose(spec['cdf'][i],rng)
        if i==EOS:
            return ''.join(word)
        if len(word)>=256:
            raise ValueError('STOPPED_WORD_CAP')
        word.append(ALPHABET[i])


def fit_eta(rows,audit,budget):
    data = defaultdict(list)
    folds = sorted({r['fold'] for r in rows})
    if len(folds)<2:
        return 0.,dict(sites=0,groups=0,objective={})
    for f in folds:
        budget()
        build = [r for r in rows if r['fold']!=f]
        test = [r for r in rows if r['fold']==f]
        assert not ({r['group'] for r in build}&{r['group'] for r in test})
        model = word_model(build,audit,False)
        past,counts = Counter(),defaultdict(Counter)
        for r in test:
            p,w = r['page'],r['word']
            if past[p]:
                data[r['group']].append((baseline(model[r['role']],w),counts[p][w]/past[p]))
            past[p] += 1
            counts[p][w] += 1
    if not data:
        return 0.,dict(sites=0,groups=0,objective={})
    obj = {e:fsum(fsum(log2((1-e)*q+e*p) for q,p in z)/len(z)
                  for g,z in sorted(data.items()))/len(data) for e in reuse.ETA}
    eta = max(reuse.ETA,key=lambda e:(round(obj[e],12),-e))
    return eta,dict(sites=sum(map(len,data.values())),groups=len(data),objective={str(k):v for k,v in obj.items()})


def fit_class(rows,audit,budget):
    admitted = [r | dict(shape=r['kind'][0],k=r['kind'][1]) for r in rows if r['kind']]
    assert len({r['group'] for r in admitted})>=2
    sc = reuse.scaffold_fit(admitted,'i')
    stock,roles,available = transfer.prepare(admitted,'i',sc,audit)
    p = transfer.calibrate(admitted,0.,available,budget)
    clk,_ = reuse.clock(admitted,audit)
    return dict(scaffold=sc,global_seen=stock,roles=roles,masses=p,lexical=False,clock=clk)


def class_probability(model,role,kind,audit):
    s,k = kind
    return transfer.law(model,role,s)[2]*prior.duration_pmf('CLOCK',model['clock'],k,audit)[-1]


def draw_class(model,role,rng):
    known,cross,new = model['masses'][role]['probabilities']
    z = rng.random()
    if z<known:
        shape = fresh.draw_seen(model['scaffold'],role,rng)
    elif z<known+cross:
        spec = model['roles'][role]
        shape = spec['cross'][choose(spec['cross_cdf'],rng)]
    else:
        shape,_ = transfer.novel_draw(model,role,rng,True)
    k = prior.sample_duration('CLOCK',model['clock'],rng)
    assert k<=8192
    return shape[0]+'i'*k+shape[1]


def fresh_laws(fit,row,audit):
    spec = fit['base'][row['role']]
    old = baseline(spec,row['word'])
    p,m = spec['class_mass'],spec['learned_mass']
    if row['kind']:
        q = class_probability(fit['class'],row['role'],row['kind'],audit)
        return old,p*q,m*q
    return old,old,old*(1-m)/(1-p)


def score(rows,fits,seed,audit,budget):
    past,counts = Counter(),defaultdict(Counter)
    panels = {k:defaultdict(list) for k in PANELS}
    ledger = []
    for j,r in enumerate(rows):
        if j%200==0:
            budget()
        fit = fits[r['fold']]
        p,w = r['page'],r['word']
        eta = fit['eta'] if past[p] else 0.
        copy = counts[p][w]/past[p] if past[p] else 0.
        q = fresh_laws(fit,r,audit)
        logs = [log2((1-eta)*x+eta*copy) for x in q]
        assert r['kind'] or logs[0]==logs[1]
        novel = w not in fit['stock']
        for k,flag in zip(PANELS,(True,bool(r['kind']),novel,novel and bool(r['kind'])),strict=True):
            if flag:
                panels[k][r['group']].append(logs)
        ledger.append(dict(group=r['group'],locus=r['locus'],index=r['i'],
                           word_sha=edits.word_hash(w),in_class=bool(r['kind']),novel=novel,bits=logs))
        past[p] += 1
        counts[p][w] += 1
    out = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j,(k,groups) in enumerate(panels.items()):
        n = sum(map(len,groups.values()))
        a,b = PANELS[k]
        support = dict(words=n,groups=len(groups),passes=n>=a and len(groups)>=b)
        z = dict(support=support)
        if support['passes']:
            sums = {g:[fsum(row[i] for row in rs) for i in range(3)] for g,rs in sorted(groups.items())}
            z['scores'] = {m:fsum(x[i]/len(groups[g]) for g,x in sums.items())/len(groups)
                           for i,m in enumerate(MODELS)}
            z['comparisons'] = {}
            for m,n in ((1,0),(2,0),(2,1)):
                d = [dict(group=g,glyphs=len(groups[g]),gain_bits=x[m]-x[n]) for g,x in sums.items()]
                u = boot(d,seed+j)['summary']
                u['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in d)
                z['comparisons'][MODELS[m]+'-'+MODELS[n]] = u
        out[k] = z
    return out,ledger


def sample_paths(rows,fits,seed,budget):
    raw_rng,choice_rng,inside_rng,outside_rng,memory_rng = [Random(seed+i) for i in range(5)]
    results = {m:[] for m in MODELS}
    history = defaultdict(list)
    actions = Counter()
    for j,r in enumerate(rows):
        if j%500==0:
            budget()
        f = fits[r['fold']]
        past = history[r['page']]
        if past and memory_rng.random()<f['eta']:
            k = past[memory_rng.randrange(len(past))]
            for m in MODELS:
                results[m].append(results[m][k])
            actions['memory'] += 1
        else:
            spec = f['base'][r['role']]
            results['BASE'].append(draw_baseline(spec,raw_rng))
            u = choice_rng.random()
            flags = (u<spec['class_mass'],u<spec['learned_mass'])
            if any(flags):
                inside = draw_class(f['class'],r['role'],inside_rng)
                assert typed(inside)
            if not all(flags):
                for _ in range(10000):
                    outside = draw_baseline(spec,outside_rng)
                    if not typed(outside):
                        break
                else:
                    raise ValueError('COMPLEMENT_REJECTION_CAP')
            for m,flag in zip(MODELS[1:],flags,strict=True):
                results[m].append(inside if flag else outside)
                actions[m+'_fresh_class'] += flag
        past.append(j)
    return results,dict(actions=dict(actions))


def measures(rows,words,fits):
    by_group = defaultdict(lambda:[0]*9)
    previous = None
    for row,w in zip(rows,words,strict=True):
        g = by_group[row['group']]
        kind = typed(w)
        g[0] += 1
        g[1] += kind is not None
        if kind:
            g[2] += kind[1]>=2
            g[3] += kind[1]>=3
        g[4] += len(w)
        g[5] += w not in fits[row['fold']]['stock']
        if previous and previous[0]==row['locus']:
            _,old,before = previous
            g[6] += 1
            g[7] += old==w
            g[8] += bool(kind and before and kind[0]==before[0] and kind[1]!=before[1])
        previous = row['locus'],w,kind
    pairs,pgroups = 0,set()
    for a,b,w,u in zip(rows[:-1],rows[1:],words[:-1],words[1:],strict=True):
        if a['locus']==b['locus'] and typed(w) and typed(u):
            pairs += 1
            pgroups.add(b['group'])
    cols = ((1,0),(2,1),(3,1),(4,0),(5,0),(7,6),(8,6))
    values = {}
    for key,(a,b) in zip(METRICS,cols,strict=True):
        z = [r[a]/r[b] for r in by_group.values() if r[b]]
        values[key] = fsum(z)/len(z) if z else None
    absent = sorted(g for g,r in by_group.items() if not r[1])
    return dict(metrics=values,class_groups=len(by_group)-len(absent),missing_class_groups=absent,
                class_pairs=pairs,class_pair_groups=len(pgroups),cohort_sha=sha256(encode(words)).hexdigest())


def generate(rows,fits,seed,budget):
    native = measures(rows,[r['word'] for r in rows],fits)
    sims,receipts = {m:[] for m in MODELS},[]
    for j in range(39):
        budget()
        z,record = sample_paths(rows,fits,seed+100*j,budget)
        receipts.append(record)
        for m,words in z.items():
            sims[m].append(measures(rows,words,fits))
    out = {}
    for m,series in sims.items():
        stats = {}
        for key,tol in zip(METRICS,MARGINS,strict=True):
            x = native['metrics'][key]
            vals = [r['metrics'][key] for r in series]
            if x is None or any(y is None for y in vals):
                stats[key] = dict(passes=False)
                continue
            lo,mid,hi = min(vals),median(vals),max(vals)
            stats[key] = dict(minimum=lo,median=mid,maximum=hi,
                              passes=lo<=x<=hi and abs(x-mid)<=tol)
        out[m] = dict(metrics=stats,passes=native['class_pairs']>=30 and native['class_pair_groups']>=10 and
                      native['class_groups']>=20 and min(q['class_groups'] for q in series)>=20 and
                      all(x['passes'] for x in stats.values()))
    return dict(native=native,simulations=sims,shared=receipts,summary=out)


def decision(views):
    forecasts = [r['forecasts'] for r in views.values()]
    if not all(p['support']['passes'] for r in forecasts for p in r.values()):
        return dict(matched=False,calibrated=False,joint=[],status='UNASSESSABLE_COMPLETE_CLASS_SUPPORT')
    def passes(panel,comparison):
        x = panel['comparisons'][comparison]
        return x['mean']>.03 and x['low']>1e-10
    matched = all(passes(r[k],'MATCHED-BASE') for r in forecasts for k in ('FULL','CLASS'))
    calibrated = all(passes(r['FULL'],'CALIBRATED-MATCHED') for r in forecasts)
    joint = [m for m in MODELS if all(r['generation']['summary'][m]['passes'] for r in views.values())]
    return dict(matched=matched,calibrated=calibrated,joint=joint,
                status='MATCHED_CLASS_ADVANTAGE' if matched else 'UNRESOLVED_COMPLETE_CLASS')


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    output = {}
    for i,v in enumerate(prior.prefix.VIEWS):
        rows = project(entries[v],audit,budget)
        fits,training = {},{}
        for f in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold']!=f]
            assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==f})
            eta,detail = fit_eta(build,audit,budget)
            a = word_model(build,audit,True)
            c = fit_class(build,audit,budget)
            fits[f] = dict(base=a,eta=eta,stock={r['word'] for r in build},**{'class':c})
            training[str(f)] = dict(eta=eta,nested=detail,
                class_mass={k:[x['class_mass'],x['learned_mass']] for k,x in a.items()},
                class_clock=c['clock'],fresh_classes=c['masses'])
        forecasts,ledger = score(rows,fits,1716000+100*i,audit,budget)
        sim = generate(rows,fits,1716100+10000*i,budget)
        output[v] = dict(forecasts=forecasts,generation=sim,training=training,ledger=ledger)
        checkpoint(dict(view=v,words=len(rows),cohorts=117))
    flag = decision(output)
    return dict(outcome=flag['status'],decision=flag,views=output,source_policy_counts=policy)


def qualify():
    initial = np.array([.7,.3])
    transition = np.array([[.2,.2,.6],[.3,.2,.5]])
    a,b = [absorbing(initial,transition,1,z) for z in (False,True)]
    assert abs(a-b)<1e-12
    exact = 0.
    for n in range(1,11):
        for w in product(range(2),repeat=n):
            s = ''.join('ai'[j] for j in w)
            assert typed(s)==typed(s,True)
            if typed(s):
                p = initial[w[0]]*transition[w[-1],-1]
                for x,y in zip(w,w[1:]):
                    p *= transition[x,y]
                exact += p
    assert exact<=a<=exact+.5**10
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def fixture():
    yield from prior.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,
            error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    z = base.readgz(out+'/producer.json.gz')
    assert all(r['forecasts']['NOVEL_CLASS']['support']['passes'] and
               len(r['generation']['shared'])==39 for r in z['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['absorbing system versus bounded recursion and exhaustive words',
                'exact matched complement scores','actual metadata loader',
                'full invented held-group forecast and generation audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

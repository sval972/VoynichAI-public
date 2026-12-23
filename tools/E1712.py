"""Generate complete spellings in a fixed single-internal-run class."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, product
from math import comb, fsum, log, log1p, log2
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
from tools import E1711 as prefix

base, page, edits, aligned, encode = prefix.base,prefix.page,prefix.edits,prefix.aligned,prefix.encode
SOURCE = prefix.SOURCE
OUT = 'results/E1712'
REG = 'data/metadata/E1712_registration.json'
PROTOCOL = 'experiments/E1712_SINGLE_RUN_COMPLETE_SPELLING_PROTOCOL.md'
CODE = 'tools/E1712.py'
MODELS = ('GEOM','CLOCK','BURST')
GRID = tuple(i/50 for i in range(1,50))
METRICS = ('S2','S3','width','novel','repeats','stretch')
TOLERANCE = (.05,.02,.5,.05,.02,.02)


def duration_pmf(model,theta,n,audit):
    r = theta[0]
    if model=='GEOM':
        return [(1-r)*r**(k-1) for k in range(1,n+1)]
    u = theta[1]
    if model=='CLOCK':
        return [1-r] + [r*(1-u)*u**(k-2) for k in range(2,n+1)]
    if audit:
        return [fsum((1-r)*r**(k-b-1)*comb(k-b,b)*u**(k-2*b)*(1-u)**b
                     for b in range(k//2+1)) for k in range(1,n+1)]
    coefficients = [1.0]
    for k in range(1,n+1):
        previous = coefficients[k-2] if k>=2 else 0.0
        coefficients.append(r*(u*coefficients[k-1]+(1-u)*previous))
    return [(1-r)/r*x for x in coefficients[1:]]


def best_model(hist,model,audit):
    support = sorted(hist.items())
    choices = ((r,) for r in GRID) if model=='GEOM' else product(GRID,repeat=2)
    winner = None
    for theta in choices:
        masses = duration_pmf(model,theta,support[-1][0],audit)
        score = fsum(n*log2(masses[k-1]) for k,n in support)
        rank = round(score,12),tuple(-x for x in theta)
        if winner is None or rank>winner[0]:
            winner = rank,theta
    return winner[1]


def project(records,sign,audit,budget):
    result, dispositions = [],Counter()
    for locus,r in sorted(records.items()):
        budget()
        words = r['tokens']
        for i,w in enumerate(words[1:],1):
            spans = [(a,k) for c,a,k in prefix.prior.duration.word_runs(w,audit) if c==sign]
            if len(spans)!=1:
                dispositions['ZERO_OR_MULTIPLE'] += 1
                continue
            a,k = spans[0]
            if a==0 or a+k==len(w) or not all('a'<=c<='z' for c in w):
                dispositions['EDGE_OR_OTHER'] += 1
                continue
            result.append(dict(group=r['group'],locus=locus,fold=r['fold'],i=i,role=prefix.role(i,len(words)),
                               shape=(w[:a],w[a+k:]),k=k,word=w))
            dispositions['ADMITTED'] += 1
    return result,dict(dispositions)


def open_law(shapes,sign):
    alphabet = ''.join(c for c in 'abcdefghijklmnopqrstuvwxyz' if c!=sign)
    count = Counter(''.join(shapes))
    assert not set(count)-set(alphabet)
    weights = [2*count[c]+1 for c in alphabet]
    cumulative = list(accumulate(weights))
    p = {c:n/cumulative[-1] for c,n in zip(alphabet,weights,strict=True)}
    size = sum(map(len,shapes))
    stay = (size-len(shapes)+.5)/(size+1)
    return stay,alphabet,cumulative,p


def fit(rows,sign,audit):
    assert rows
    counts = defaultdict(Counter)
    for r in rows:
        counts[r['role']][r['shape']] += 1
    stock = {r['word'] for r in rows}
    mixture = {}
    for role,hist in counts.items():
        selected = sorted(hist)
        mixture[role] = selected,list(accumulate(hist[k] for k in selected)),hist
    open_shapes = [open_law([r['shape'][i] for r in rows],sign) for i in range(2)]
    hist = Counter(r['k'] for r in rows)
    duration = {m:best_model(hist,m,audit) for m in MODELS}
    return dict(stock=stock,mixture=mixture,open=open_shapes,duration=duration)


def scaffold_probability(model,role,shape):
    _,cdf,hist = model['mixture'].get(role,([],[],{}))
    n = cdf[-1] if cdf else 0
    prob = 1.0
    for w,(stay,_,_,p) in zip(shape,model['open'],strict=True):
        q = (1-stay)*stay**(len(w)-1)
        for c in w:
            q *= p[c]
        prob *= q
    return (hist.get(shape,0)+12*prob)/(n+12)


def geom(rng,stay):
    return 1 + int(log1p(-rng.random())/log(stay))


def sample_shape(model,role,rng):
    options,cdf,_ = model['mixture'].get(role,([],[],{}))
    total = cdf[-1] if cdf else 0
    pick = rng.randrange(total+12)
    if pick<total:
        return options[bisect_right(cdf,pick)]
    words = []
    for stay,alphabet,cumulative,_ in model['open']:
        n = geom(rng,stay)
        assert n<=4096
        words.append(''.join(alphabet[bisect_right(cumulative,rng.randrange(cumulative[-1]))] for _ in range(n)))
    return tuple(words)


def sample_duration(model,theta,rng):
    r = theta[0]
    if model=='GEOM':
        return geom(rng,r)
    u = theta[1]
    if model=='CLOCK':
        return 1+geom(rng,u) if rng.random()<r else 1
    atoms = geom(rng,r)
    assert atoms<=4096
    return atoms + sum(rng.random()>=u for _ in range(atoms))


def links(rows):
    result = []
    for i in range(1,len(rows)):
        a,b = rows[i-1:i+1]
        if a['locus']==b['locus']:
            assert a['group']==b['group'] and a['i']<b['i']
            result.append((i-1,i,a['group'],a['i']+1==b['i']))
    return result


def outcomes(rows,shapes,lengths,stocks,sign,pairs):
    counts = defaultdict(lambda:[0]*5)
    words = []
    for r,(a,b),k in zip(rows,shapes,lengths,strict=True):
        assert 0<k<=8192
        word = a+sign*k+b
        words.append(word)
        group = counts[r['group']]
        group[0] += 1
        group[1] += k>=2
        group[2] += k>=3
        group[3] += len(word)
        group[4] += word not in stocks[r['fold']]
    values = [fsum(g[i]/g[0] for g in counts.values())/len(counts) for i in range(1,5)]
    def pair_rates(p):
        data = defaultdict(lambda:[0]*3)
        for a,b,g,_ in p:
            row = data[g]
            row[0] += 1
            row[1] += words[a]==words[b]
            row[2] += shapes[a]==shapes[b] and lengths[a]!=lengths[b]
        rates = [fsum(z[j]/z[0] for z in data.values())/len(data) for j in (1,2)] if data else [None,None]
        return rates,dict(pairs=len(p),groups=len(data),passes=len(p)>=30 and len(data)>=10)
    relative,support = pair_rates(pairs)
    adjacent,adjacent_support = pair_rates([p for p in pairs if p[-1]])
    return dict(metrics=dict(zip(METRICS,values+relative,strict=True)),links=support,
                adjacent=adjacent,adjacent_support=adjacent_support,
                cohort_sha=sha256(encode(words)).hexdigest())


def forecast(rows,fits,audit,seed):
    panels, ledger = {}, []
    groups = {k:defaultdict(list) for k in ('FULL','NOVEL')}
    for r in rows:
        f = fits[r['fold']]
        q = scaffold_probability(f,r['role'],r['shape'])
        logs = [log2(q)+log2(duration_pmf(m,f['duration'][m],r['k'],audit)[-1]) for m in MODELS]
        novel = r['word'] not in f['stock']
        groups['FULL'][r['group']].append(logs)
        if novel:
            groups['NOVEL'][r['group']].append(logs)
        ledger.append(dict(group=r['group'],locus=r['locus'],index=r['i'],role=r['role'],k=r['k'],
                           word_sha=edits.word_hash(r['word']),novel=novel,bits=logs))
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j,(cohort,table) in enumerate(groups.items()):
        n = sum(map(len,table.values()))
        floor = (200,20) if cohort=='FULL' else (80,15)
        support = dict(words=n,groups=len(table),passes=n>=floor[0] and len(table)>=floor[1])
        item = dict(support=support)
        if support['passes']:
            rows_by_group = {g:[fsum(row[i] for row in vals) for i in range(3)] for g,vals in sorted(table.items())}
            scores = {m:fsum(xs[i]/len(table[g]) for g,xs in rows_by_group.items())/len(table)
                      for i,m in enumerate(MODELS)}
            comparison = {}
            for a,b in product(range(3),repeat=2):
                if a==b:
                    continue
                values = [dict(group=g,glyphs=len(table[g]),gain_bits=xs[a]-xs[b]) for g,xs in rows_by_group.items()]
                stats = boot(values,seed+j)['summary']
                stats['negative_groups'] = sum(v['gain_bits']<-1e-10 for v in values)
                comparison[MODELS[a]+'-'+MODELS[b]] = stats
            item |= dict(scores=scores,comparisons=comparison)
        panels[cohort] = item
    return panels,ledger


def generate(rows,fits,sign,seed,budget):
    stocks = {k:f['stock'] for k,f in fits.items()}
    pairs = links(rows)
    native = outcomes(rows,[r['shape'] for r in rows],[r['k'] for r in rows],stocks,sign,pairs)
    sims = {m:[] for m in MODELS}
    shape_hashes = []
    for j in range(39):
        budget()
        common = Random(seed+100*j)
        shapes = [sample_shape(fits[r['fold']],r['role'],common) for r in rows]
        shape_hashes.append(sha256(encode(shapes)).hexdigest())
        for i,m in enumerate(MODELS):
            rng = Random(seed+100*j+i+1)
            lengths = [sample_duration(m,fits[r['fold']]['duration'][m],rng) for r in rows]
            sims[m].append(outcomes(rows,shapes,lengths,stocks,sign,pairs))
    summaries = {}
    for model,samples in sims.items():
        by_measure = {}
        for key,tol in zip(METRICS,TOLERANCE,strict=True):
            y = native['metrics'][key]
            if y is None:
                by_measure[key] = dict(passes=False)
                continue
            z = [s['metrics'][key] for s in samples]
            lo,mid,hi = min(z),median(z),max(z)
            by_measure[key] = dict(minimum=lo,median=mid,maximum=hi,
                                   passes=lo<=y<=hi and abs(y-mid)<=tol)
        summaries[model] = dict(metrics=by_measure,passes=native['links']['passes'] and
                                all(q['passes'] for q in by_measure.values()))
    return dict(native=native,simulations=sims,summary=summaries,shared_shape_hashes=shape_hashes)


def decision(views):
    full = [r['forecasts'][k] for r in views.values() for k in ('FULL','NOVEL')]
    if not all(q['support']['passes'] for q in full):
        return dict(score='UNASSESSABLE_SPELLING_SUPPORT',joint=[])
    winners = [a for a in MODELS if all(q['comparisons'][a+'-'+b]['mean']>.03 and
               q['comparisons'][a+'-'+b]['low']>1e-10 for q in full for b in MODELS if b!=a)]
    joint = [m for m in MODELS if all(r['generation']['summary'][m]['passes'] for r in views.values())]
    return dict(score=winners[0]+'_SCORE_ADVANTAGE' if winners else 'UNRESOLVED_COMPLETE_SPELLING',joint=joint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    signs = {s:{} for s in prefix.SIGNS}
    for i,v in enumerate(prefix.VIEWS):
        for j,s in enumerate(prefix.SIGNS):
            rows,dispos = project(entries[v],s,audit,budget)
            fold_ids = sorted({r['fold'] for r in rows})
            if len(fold_ids)<2:
                panel = dict(support=dict(words=len(rows),groups=len({r['group'] for r in rows}),passes=False))
                signs[s][v] = dict(forecasts={'FULL':panel,'NOVEL':panel},dispositions=dispos)
                continue
            fits,training = {},{}
            for fold in fold_ids:
                budget()
                build = [r for r in rows if r['fold']!=fold]
                assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==fold})
                fits[fold] = fit(build,s,audit)
                training[str(fold)] = dict(words=len(build),groups=sorted({r['group'] for r in build}),
                                           duration=fits[fold]['duration'])
            forecasts,ledger = forecast(rows,fits,audit,1712000+100*i+10*j)
            generated = generate(rows,fits,s,1712100+10000*i+5000*j,budget)
            signs[s][v] = dict(dispositions=dispos,training=training,forecasts=forecasts,
                               ledger=ledger,generation=generated)
            checkpoint(dict(view=v,sign=s,eligible=len(rows),generated_cohorts=117))
    flags = {s:decision(v) for s,v in signs.items()}
    return dict(outcome=flags['i']['score'],decisions=flags,signs=signs,source_policy_counts=policy)


def qualify():
    for model,theta in [('GEOM',(.4,)),('CLOCK',(.75,.16)),('BURST',(.48,.30)),('BURST',(.82,.54))]:
        a,b = [duration_pmf(model,theta,140,audit) for audit in (False,True)]
        assert max(abs(x-y) for x,y in zip(a,b,strict=True))<1e-13
        assert abs(fsum(a)-1)<1e-7 and min(a)>0
    for winner,theta in [('CLOCK',(.74,.16)),('BURST',(.48,.30))]:
        p = duration_pmf(winner,theta,20,True)
        hist = {i+1:n for i,x in enumerate(p) if (n:=round(10**7*x))}
        fitted = {m:duration_pmf(m,best_model(hist,m,True),max(hist),True) for m in MODELS}
        losses = {m:fsum(n*log2(p[i-1]) for i,n in hist.items()) for m,p in fitted.items()}
        assert max(losses,key=losses.get)==winner
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    outside = ''.join(c for c in alphabet if c not in 'ie')
    for row,split,folds in prefix.prior.prior.bound.fixture():
        words = list(row['tokens'])
        key = row['source_line_start']
        flank = ''.join(outside[(key//len(outside)**j)%len(outside)] for j in range(3))
        words[1:5] = [flank+'i'*(1+key%3)+'n','d'+'i'*(1+key%2)+'l',
                      flank+'e'*(1+key%4)+'r','d'+'e'*(1+key%2)+'l']
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
    r = base.readgz(out+'/producer.json.gz')
    assert all(len(x['generation']['shared_shape_hashes'])==39 and x['forecasts']['NOVEL']['support']['passes']
               for v in r['signs'].values() for x in v.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent normalized width masses','opposed CLOCK and BURST known answers',
                'actual layout loader','full-size forecast, novelty and common generated scaffold audit']))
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

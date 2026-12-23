"""Compare rigid word reuse with common scaffold reuse and fresh width."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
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
from tools import E1712 as prior

base, page, edits, aligned, encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1713'
REG = 'data/metadata/E1713_registration.json'
PROTOCOL = 'experiments/E1713_RIGID_VS_SCAFFOLD_REUSE_PROTOCOL.md'
CODE = 'tools/E1713.py'
MODELS = ('STATIC','RIGID','REDRAW')
ETA = (0.,.05,.10,.20,.35,.50,.65)


def project(entries,sign,audit,budget):
    rows,dispositions = prior.project(entries,sign,audit,budget)
    for row in rows:
        r = entries[row['locus']]
        row['page'] = r['page']
        row['source_line_start'] = r['role']['source_line_start']
    keys = [(r['page'],r['source_line_start'],r['i']) for r in rows]
    assert len(set(keys))==len(rows)
    return sorted(rows,key=lambda r:(r['page'],r['source_line_start'],r['i'])),dispositions


def scaffold_fit(rows,sign):
    assert rows
    groups = defaultdict(lambda:defaultdict(Counter))
    for r in rows:
        groups[r['role']][r['group']][r['shape']] += 1
    roles = {}
    for role,table in groups.items():
        weights = defaultdict(list)
        count, options = 0,[]
        for group,hist in sorted(table.items()):
            n = hist.total()
            count += n
            shapes = sorted(hist)
            options.append((shapes,list(accumulate(hist[s] for s in shapes))))
            for s,k in sorted(hist.items()):
                weights[s].append(k/n)
        roles[role] = (count,options,{s:fsum(ps)/len(table) for s,ps in weights.items()})
    return dict(roles=roles,open=[prior.open_law([r['shape'][i] for r in rows],sign) for i in range(2)])


def scaffold_prob(model,role,shape):
    n,_,weights = model['roles'].get(role,(0,[],{}))
    fallback = 1.
    for w,(stay,_,_,p) in zip(shape,model['open'],strict=True):
        q = (1-stay)*stay**(len(w)-1)
        for c in w:
            q *= p[c]
        fallback *= q
    return (n*weights.get(shape,0.)+12*fallback)/(n+12)


def draw_shape(model,role,rng):
    n,options,_ = model['roles'].get(role,(0,[],{}))
    if rng.randrange(n+12)<n:
        shapes,cdf = options[rng.randrange(len(options))]
        return shapes[bisect_right(cdf,rng.randrange(cdf[-1]))]
    return prior.sample_shape(dict(mixture={},open=model['open']),role,rng)


def clock(rows,audit):
    by_group = defaultdict(Counter)
    for r in rows:
        by_group[r['group']][r['k']] += 1
    balanced = defaultdict(Fraction)
    for g,hist in sorted(by_group.items()):
        for k,n in sorted(hist.items()):
            balanced[k] += Fraction(n,hist.total())
    weights = {k:float(n) for k,n in balanced.items()}
    return (prior.best_model(weights,'CLOCK',audit),
            prior.best_model(Counter(r['k'] for r in rows),'CLOCK',audit))


def score_mixture(shape_prob,width_prob,donor_shape,donor_word,eta):
    fresh = shape_prob*width_prob
    return fresh, (1-eta)*fresh+eta*donor_word, (1-eta)*fresh+eta*donor_shape*width_prob


def nested_eta(rows,sign,audit,budget):
    folds = sorted({r['fold'] for r in rows})
    if len(folds)<2:
        return 0.,dict(groups=0,eligible=0,objective={})
    values = defaultdict(list)
    for inner in folds:
        budget()
        build = [r for r in rows if r['fold']!=inner]
        targets = [r for r in rows if r['fold']==inner]
        assert not ({r['group'] for r in build}&{r['group'] for r in targets})
        fit = scaffold_fit(build,sign)
        counts = defaultdict(Counter)
        history = defaultdict(list)
        sizes = Counter()
        for r in targets:
            page_id,shape = r['page'],r['shape']
            if sizes[page_id]:
                q = scaffold_prob(fit,r['role'],shape)
                p = counts[page_id][shape]/sizes[page_id]
                if audit:
                    assert p==history[page_id].count(shape)/len(history[page_id])
                values[r['group']].append((q,p))
            counts[page_id][shape] += 1
            if audit:
                history[page_id].append(shape)
            sizes[page_id] += 1
    if not values:
        return 0.,dict(groups=0,eligible=0,objective={})
    objective = {eta:fsum(fsum(log2((1-eta)*q+eta*p) for q,p in v)/len(v)
                          for g,v in sorted(values.items()))/len(values) for eta in ETA}
    winner = max(ETA,key=lambda e:(round(objective[e],12),-e))
    return winner,dict(groups=len(values),eligible=sum(map(len,values.values())),
                       objective={str(e):x for e,x in objective.items()})


def forecast(rows,fits,seed,audit,budget):
    shapes, words, histories = defaultdict(Counter),defaultdict(Counter),defaultdict(list)
    groups = {c:defaultdict(list) for c in ('FULL','NOVEL','STRICT_NEW')}
    ledger, widths = [],defaultdict(list)
    for j,r in enumerate(rows):
        if j%100==0:
            budget()
        f = fits[r['fold']]
        p,s,w = r['page'],r['shape'],r['word']
        n = len(histories[p])
        d_s = shapes[p][s]/n if n else 0.
        d_w = words[p][w]/n if n else 0.
        if audit and n:
            assert d_s==sum(x[0]==s for x in histories[p])/n
            assert d_w==sum(x[1]==w for x in histories[p])/n
        q = scaffold_prob(f['scaffold'],r['role'],s)
        d = prior.duration_pmf('CLOCK',f['clock'],r['k'],audit)[-1]
        probabilities = score_mixture(q,d,d_s,d_w,f['eta'] if n else 0.)
        bits = [log2(x) for x in probabilities]
        novel = w not in f['stock']
        strict = novel and not words[p][w]
        for key,condition in zip(groups,(True,novel,strict),strict=True):
            if condition:
                groups[key][r['group']].append(bits)
        widths[r['group']].append((f['clock'][0],f['pooled_clock'][0]))
        ledger.append(dict(group=r['group'],page=p,locus=r['locus'],index=r['i'],
                           word_sha=edits.word_hash(w),shape_sha=sha256(encode(s)).hexdigest(),
                           k=r['k'],memory_sites=n,novel=novel,strict=strict,bits=bits))
        shapes[p][s] += 1
        words[p][w] += 1
        histories[p].append((s,w))
    fit_balance = [fsum(fsum(t[i] for t in x)/len(x) for x in widths.values())/len(widths) for i in range(2)]
    results = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j,(name,table) in enumerate(groups.items()):
        n = sum(map(len,table.values()))
        need = (200,20) if name=='FULL' else (80,15)
        support = dict(words=n,groups=len(table),passes=n>=need[0] and len(table)>=need[1])
        row = dict(support=support)
        if support['passes']:
            total = {g:[fsum(x[i] for x in data) for i in range(3)] for g,data in sorted(table.items())}
            scores = {m:fsum(xs[i]/len(table[g]) for g,xs in total.items())/len(table)
                      for i,m in enumerate(MODELS)}
            comparisons = {}
            for a,b in product(range(3),repeat=2):
                if a==b:
                    continue
                observations = [dict(group=g,glyphs=len(table[g]),gain_bits=xs[a]-xs[b])
                                for g,xs in total.items()]
                stats = boot(observations,seed+j)['summary']
                stats['negative_groups'] = sum(x['gain_bits']<-1e-10 for x in observations)
                comparisons[MODELS[a]+'-'+MODELS[b]] = stats
            row |= dict(scores=scores,comparisons=comparisons)
        results[name] = row
    return results,ledger,dict(group_balanced_S2=fit_balance[0],token_weighted_S2=fit_balance[1])


def generated_paths(rows,fits,seed,budget):
    random_shape, random_width, random_memory = (Random(seed+i) for i in (0,1,2))
    fresh_shapes,fresh_widths,rigid_widths,shared_shapes = [],[],[],[]
    pages = defaultdict(list)
    copies = 0
    for i,r in enumerate(rows):
        if i%500==0:
            budget()
        f = fits[r['fold']]
        s = draw_shape(f['scaffold'],r['role'],random_shape)
        k = prior.sample_duration('CLOCK',f['clock'],random_width)
        fresh_shapes.append(s)
        fresh_widths.append(k)
        history = pages[r['page']]
        if history and random_memory.random()<f['eta']:
            donor = history[random_memory.randrange(len(history))]
            shared_shapes.append(shared_shapes[donor])
            rigid_widths.append(rigid_widths[donor])
            copies += 1
        else:
            shared_shapes.append(s)
            rigid_widths.append(k)
        history.append(i)
    return {'STATIC':(fresh_shapes,fresh_widths),'RIGID':(shared_shapes,rigid_widths),
            'REDRAW':(shared_shapes,fresh_widths)},copies


def generate(rows,fits,sign,seed,budget):
    links = prior.links(rows)
    stock = {f:x['stock'] for f,x in fits.items()}
    native = prior.outcomes(rows,[r['shape'] for r in rows],[r['k'] for r in rows],stock,sign,links)
    sims = {m:[] for m in MODELS}
    receipts = []
    for j in range(39):
        budget()
        paths,copies = generated_paths(rows,fits,seed+100*j,budget)
        assert paths['RIGID'][0]==paths['REDRAW'][0]
        receipts.append(dict(scaffold_hash=sha256(encode(paths['RIGID'][0])).hexdigest(),memory_draws=copies))
        for m,(shapes,widths) in paths.items():
            sims[m].append(prior.outcomes(rows,shapes,widths,stock,sign,links))
    summary = {}
    for m,cohorts in sims.items():
        stats = {}
        for k,tol in zip(prior.METRICS,prior.TOLERANCE,strict=True):
            y = native['metrics'][k]
            if y is None:
                stats[k] = dict(passes=False)
                continue
            z = [r['metrics'][k] for r in cohorts]
            lo,mid,hi = min(z),median(z),max(z)
            stats[k] = dict(minimum=lo,median=mid,maximum=hi,passes=lo<=y<=hi and abs(y-mid)<=tol)
        summary[m] = dict(metrics=stats,passes=native['links']['passes'] and all(x['passes'] for x in stats.values()))
    return dict(native=native,summary=summary,simulations=sims,shared_memory=receipts)


def decision(views):
    full = [r['forecasts'][k] for r in views.values() for k in ('FULL','NOVEL')]
    if not all(q['support']['passes'] for q in full):
        return dict(score='UNASSESSABLE_REUSE_SUPPORT',joint=[])
    winners = [a for a in MODELS if all(q['comparisons'][a+'-'+b]['mean']>.03 and
               q['comparisons'][a+'-'+b]['low']>1e-10 for q in full for b in MODELS if b!=a)]
    joint = [m for m in MODELS if all(r['generation']['summary'][m]['passes'] for r in views.values())]
    return dict(score=winners[0]+'_SCORE_ADVANTAGE' if winners else 'UNRESOLVED_SCAFFOLD_REUSE',joint=joint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    signs = {s:{} for s in prior.prefix.SIGNS}
    for i,v in enumerate(prior.prefix.VIEWS):
        for j,s in enumerate(prior.prefix.SIGNS):
            rows,dispos = project(entries[v],s,audit,budget)
            fold_ids = sorted({r['fold'] for r in rows})
            if len(fold_ids)<2:
                panel = dict(support=dict(words=len(rows),groups=len({r['group'] for r in rows}),passes=False))
                signs[s][v] = dict(forecasts={'FULL':panel,'NOVEL':panel},dispositions=dispos)
                continue
            fits,train = {},{}
            for f in fold_ids:
                budget()
                build = [r for r in rows if r['fold']!=f]
                assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==f})
                weight,info = nested_eta(build,s,audit,budget)
                clk,pooled = clock(build,audit)
                fits[f] = dict(scaffold=scaffold_fit(build,s),clock=clk,pooled_clock=pooled,
                               eta=weight,stock={r['word'] for r in build})
                train[str(f)] = dict(words=len(build),clock=clk,pooled_clock=pooled,eta=weight,nested=info)
            scores,ledger,balance = forecast(rows,fits,1713000+100*i+10*j,audit,budget)
            gen = generate(rows,fits,s,1713100+10000*i+5000*j,budget)
            signs[s][v] = dict(dispositions=dispos,training=train,forecasts=scores,
                               weighting=balance,generation=gen,ledger=ledger)
            checkpoint(dict(view=v,sign=s,eligible=len(rows),earlier_donor_sites=sum(r['memory_sites']>0 for r in ledger)))
    flags = {s:decision(v) for s,v in signs.items()}
    return dict(outcome=flags['i']['score'],decisions=flags,signs=signs,source_policy_counts=policy)


def qualify():
    p = score_mixture(.2,.3,.7,.1,.4)
    assert abs(p[0]-.06)<1e-12 and p[2]>p[1]>p[0]
    shape = (.3,.7)
    widths = (.2,.8)
    history = {(0,0):.25,(0,1):.5,(1,0):0.,(1,1):.25}
    groups = [score_mixture(shape[s],widths[w],sum(history[s,k] for k in range(2)),history[s,w],.6)
              for s,w in product(range(2),repeat=2)]
    assert all(abs(fsum(r[i] for r in groups)-1)<1e-12 for i in range(3))
    assert all(abs(fsum(groups[2*s+w][1]-groups[2*s+w][2] for w in range(2)))<1e-12 for s in range(2))
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    safe = ''.join(c for c in alphabet if c not in 'ie')
    for row,split,folds in prior.prefix.prior.prior.bound.fixture():
        g = int(row['folio_group'][1:])
        shape = safe[g%len(safe)] + safe[g//len(safe)%len(safe)]
        k = 1+((row['source_line_start']-1)//45)%2
        words = list(row['tokens'])
        words[1:5] = [shape+'i'*k+'l',shape+'i'*(3-k)+'l',shape+'e'*k+'r',shape+'e'*(3-k)+'r']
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
    assert all(any(y['eta']>0 for y in z['training'].values()) and
               any(x['cohort_sha']!=y['cohort_sha'] for x,y in zip(z['generation']['simulations']['RIGID'],
                       z['generation']['simulations']['REDRAW'],strict=True))
               for v in r['signs'].values() for z in v.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['normalized equal scaffold memory laws','nested fold exclusion','actual metadata loader',
                'positive memory fit and paired scaffold paths in both synthetic views','complete audit']))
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

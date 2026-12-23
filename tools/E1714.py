"""Separate novel scaffold frequency from the distribution of new scaffolds."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E1713 as reuse

prior = reuse.prior
base, page, edits, aligned, encode = reuse.base,reuse.page,reuse.edits,reuse.aligned,reuse.encode
SOURCE = reuse.SOURCE
OUT = 'results/E1714'
REG = 'data/metadata/E1714_registration.json'
PROTOCOL = 'experiments/E1714_FRESH_SCAFFOLD_COMPOSITION_PROTOCOL.md'
CODE = 'tools/E1714.py'
MODELS = ('BASE','OPEN','PARTS')
ROLES = ('SECOND','INTERIOR','LAST')
METRICS = prior.METRICS+('role_unseen',)
MARGINS = prior.TOLERANCE+(.05,)


def seen(fit,role):
    return fit['roles'].get(role,(0,[],{}))[2]


def calibration(rows,eta,budget):
    samples = defaultdict(lambda:defaultdict(list))
    folds = sorted({r['fold'] for r in rows})
    memory = Fraction(str(eta))
    for fold in folds:
        budget()
        stock = defaultdict(set)
        build = {r['group'] for r in rows if r['fold']!=fold}
        targets = [r for r in rows if r['fold']==fold]
        assert not (build & {r['group'] for r in targets})
        for r in rows:
            if r['fold']!=fold:
                stock[r['role']].add(r['shape'])
        histories = defaultdict(list)
        for r in targets:
            role = r['role']
            past = histories[r['page']]
            matched = memory if past else Fraction()
            donor = Fraction(sum(s not in stock[role] for s in past),len(past)) if past else Fraction()
            event = int(r['shape'] not in stock[role])
            samples[role][r['group']].append((event,matched*donor,1-matched))
            past.append(r['shape'])
    out = {}
    for role in ROLES:
        g = samples[role]
        if not g:
            out[role] = dict(probability=.5,groups=0)
            continue
        observed,donor,fresh = [sum(sum(row[i] for row in a)/Fraction(len(a)) for a in g.values())/len(g)
                                for i in range(3)]
        raw = (observed-donor)/fresh
        clamped = min(Fraction(49,50),max(Fraction(1,50),raw))
        out[role] = dict(probability=float(clamped),exact_raw=str(raw),clipped=clamped!=raw,groups=len(g),
                         expected=str(donor+fresh*clamped),observed=str(observed),events=sum(map(len,g.values())))
    return out


def open_probability(word,side):
    stay,_,_,p = side
    value = (1-stay)*stay**(len(word)-1)
    for c in word:
        value *= p[c]
    return value


def product_prob(shape,role,scaffold,marginals,lexical):
    n,_,_ = scaffold['roles'].get(role,(0,[],{}))
    z = [open_probability(w,side) for w,side in zip(shape,scaffold['open'],strict=True)]
    if lexical:
        for i,w in enumerate(shape):
            z[i] = (n*marginals[i].get(w,0.)+12*z[i])/(n+12)
    return z[0]*z[1]


def complements(scaffold,audit):
    out = {}
    for role in ROLES:
        stock = seen(scaffold,role)
        terms = [defaultdict(list),defaultdict(list)]
        for (a,b),p in sorted(stock.items()):
            terms[0][a].append(p)
            terms[1][b].append(p)
        marginals = [{w:fsum(v) for w,v in d.items()} for d in terms]
        masses = []
        for lexical in (False,True):
            values = [product_prob(shape,role,scaffold,marginals,lexical) for shape in sorted(stock)]
            remainder = fsum([1., *(-x for x in values)]) if audit else 1-fsum(values)
            assert 0<remainder<=1
            masses.append(remainder)
        out[role] = dict(marginals=marginals,complements=masses)
    return out


def probs(fit,role,shape):
    s = fit['scaffold']
    n,_,stock = s['roles'].get(role,(0,[],{}))
    base_p = reuse.scaffold_prob(s,role,shape)
    pi = fit['calibration'][role]['probability'] if n else 1.
    if shape in stock:
        known = (1-pi)*stock[shape]
        return base_p,known,known
    spec = fit['complement'][role]
    tails = [pi*product_prob(shape,role,s,spec['marginals'],i==1)/r
             for i,r in enumerate(spec['complements'])]
    return base_p,*tails


def draw_seen(scaffold,role,rng):
    _,options,_ = scaffold['roles'][role]
    shapes,cdf = options[rng.randrange(len(options))]
    return shapes[bisect_right(cdf,rng.randrange(cdf[-1]))]


def draw_side(profile,rng):
    stay,alphabet,cdf,_ = profile
    n = prior.geom(rng,stay)
    assert n<=4096
    return ''.join(alphabet[bisect_right(cdf,rng.randrange(cdf[-1]))] for _ in range(n))


def draw_new(scaffold,role,rng,lexical):
    n,_,stock = scaffold['roles'].get(role,(0,[],{}))
    for attempt in range(1,10001):
        shape = tuple(draw_seen(scaffold,role,rng)[i] if lexical and rng.randrange(n+12)<n
                      else draw_side(scaffold['open'][i],rng) for i in (0,1))
        if shape not in stock:
            return shape,attempt
    raise ValueError('UNSEEN_SCAFFOLD_REJECTION_CAP')


def summarize(data,seed,audit):
    panels = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for k,(name,groups) in enumerate(data.items()):
        n = sum(map(len,groups.values()))
        need = (200,20) if name=='FULL' else (80,15)
        support = dict(words=n,groups=len(groups),passes=n>=need[0] and len(groups)>=need[1])
        row = dict(support=support)
        if support['passes']:
            sums = {g:[fsum(x[i] for x in vals) for i in range(3)] for g,vals in sorted(groups.items())}
            scores = {m:fsum(xs[i]/len(groups[g]) for g,xs in sums.items())/len(groups)
                      for i,m in enumerate(MODELS)}
            contrasts = {}
            for i,j in product(range(3),repeat=2):
                if i==j:
                    continue
                q = [dict(group=g,glyphs=len(groups[g]),gain_bits=xs[i]-xs[j]) for g,xs in sums.items()]
                stats = boot(q,seed+k)['summary']
                stats['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in q)
                contrasts[MODELS[i]+'-'+MODELS[j]] = stats
            row |= dict(scores=scores,comparisons=contrasts)
        panels[name] = row
    return panels


def score(rows,fits,seed,audit,budget):
    histories, tallies = defaultdict(list),defaultdict(Counter)
    data = {k:defaultdict(list) for k in ('FULL','NOVEL_WORD','NOVEL_SCAFFOLD')}
    ledger = []
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        fit = fits[r['fold']]
        p,w,s,role = (r[k] for k in ('page','word','shape','role'))
        past = histories[p]
        eta = fit['eta'] if past else 0.
        donor = tallies[p][w]/len(past) if past else 0.
        if audit and past:
            assert donor==past.count(w)/len(past)
        width = prior.duration_pmf('CLOCK',fit['clock'],r['k'],audit)[-1]
        ps = [(1-eta)*q*width+eta*donor for q in probs(fit,role,s)]
        logs = [log2(q) for q in ps]
        novel_word = w not in fit['stock']
        novel_shape = s not in seen(fit['scaffold'],role)
        for k,ok in zip(data,(True,novel_word,novel_shape),strict=True):
            if ok:
                data[k][r['group']].append(logs)
        ledger.append(dict(locus=r['locus'],group=r['group'],index=r['i'],
                           word_sha=edits.word_hash(w),shape_sha=sha256(encode(s)).hexdigest(),
                           novel_word=novel_word,novel_scaffold=novel_shape,bits=logs))
        past.append(w)
        tallies[p][w] += 1
    return summarize(data,seed,audit),ledger


def paths(rows,fits,seed,budget):
    base_rng, member, known, open_rng, parts_rng, clock_rng, memory = [Random(seed+i) for i in range(7)]
    shapes = {m:[] for m in MODELS}
    widths, history = [],defaultdict(list)
    branches = Counter()
    max_attempts = {'OPEN':0,'PARTS':0}
    for j,r in enumerate(rows):
        if j%500==0:
            budget()
        f = fits[r['fold']]
        past = history[r['page']]
        role = r['role']
        if past and memory.random()<f['eta']:
            k = past[memory.randrange(len(past))]
            for m in MODELS:
                shapes[m].append(shapes[m][k])
            widths.append(widths[k])
            branches['MEMORY'] += 1
        else:
            widths.append(prior.sample_duration('CLOCK',f['clock'],clock_rng))
            s = f['scaffold']
            shapes['BASE'].append(reuse.draw_shape(s,role,base_rng))
            pi = f['calibration'][role]['probability'] if seen(s,role) else 1.
            if member.random()<pi:
                for m,rng,lexical in (('OPEN',open_rng,False),('PARTS',parts_rng,True)):
                    x,k = draw_new(s,role,rng,lexical)
                    shapes[m].append(x)
                    max_attempts[m] = max(max_attempts[m],k)
                branches['UNSEEN_FRESH'] += 1
            else:
                x = draw_seen(s,role,known)
                shapes['OPEN'].append(x)
                shapes['PARTS'].append(x)
                branches['SEEN_FRESH'] += 1
        past.append(j)
    return shapes,widths,dict(branches=dict(branches),max_attempts=max_attempts,
                             width_sha=sha256(encode(widths)).hexdigest())


def outcomes(rows,shapes,widths,fits,stock,sign,links):
    r = prior.outcomes(rows,shapes,widths,stock,sign,links)
    by_group = defaultdict(list)
    for row,s in zip(rows,shapes,strict=True):
        by_group[row['group']].append(s not in seen(fits[row['fold']]['scaffold'],row['role']))
    r['metrics']['role_unseen'] = fsum(sum(z)/len(z) for z in by_group.values())/len(by_group)
    return r


def generate(rows,fits,sign,seed,budget):
    stock = {k:f['stock'] for k,f in fits.items()}
    links = prior.links(rows)
    native = outcomes(rows,[r['shape'] for r in rows],[r['k'] for r in rows],fits,stock,sign,links)
    results,receipts = {m:[] for m in MODELS},[]
    for j in range(39):
        budget()
        shapes,widths,receipt = paths(rows,fits,seed+100*j,budget)
        receipts.append(receipt)
        for m,s in shapes.items():
            results[m].append(outcomes(rows,s,widths,fits,stock,sign,links))
    summary = {}
    for m,series in results.items():
        by_key = {}
        for key,tol in zip(METRICS,MARGINS,strict=True):
            actual = native['metrics'][key]
            if actual is None:
                by_key[key] = dict(passes=False)
                continue
            values = [z['metrics'][key] for z in series]
            lo,mid,hi = min(values),median(values),max(values)
            by_key[key] = dict(minimum=lo,median=mid,maximum=hi,passes=lo<=actual<=hi and abs(actual-mid)<=tol)
        summary[m] = dict(metrics=by_key,passes=native['links']['passes'] and
                          all(by_key[k]['passes'] for k in prior.METRICS))
    return dict(native=native,simulations=results,shared_draws=receipts,summary=summary)


def decision(views):
    forecasts = [x['forecasts'] for x in views.values()]
    if not all(x[k]['support']['passes'] for x in forecasts for k in ('FULL','NOVEL_WORD','NOVEL_SCAFFOLD')):
        return dict(score='UNASSESSABLE_COMPOSITION_SUPPORT',joint=[])
    winners = []
    for m,rival in (('OPEN','PARTS'),('PARTS','OPEN')):
        k = m+'-'+rival
        if all(q['NOVEL_SCAFFOLD']['comparisons'][k]['mean']>.03 and
               q['NOVEL_SCAFFOLD']['comparisons'][k]['low']>1e-10 and
               q['FULL']['comparisons'][k]['mean']>0 for q in forecasts):
            winners.append(m)
    joint = [m for m in MODELS if all(v['generation']['summary'][m]['passes'] for v in views.values())]
    return dict(score=winners[0]+'_COMPOSITION_ADVANTAGE' if winners else 'UNRESOLVED_FRESH_COMPOSITION',joint=joint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    signs = {s:{} for s in prior.prefix.SIGNS}
    for i,v in enumerate(prior.prefix.VIEWS):
        for j,s in enumerate(prior.prefix.SIGNS):
            rows,dispositions = reuse.project(entries[v],s,audit,budget)
            fset = sorted({r['fold'] for r in rows})
            if len(fset)<2:
                p = dict(support=dict(words=len(rows),groups=len({r['group'] for r in rows}),passes=False))
                signs[s][v] = dict(forecasts={k:p for k in ('FULL','NOVEL_WORD','NOVEL_SCAFFOLD')},
                                   dispositions=dispositions)
                continue
            fits, training = {},{}
            for f in fset:
                budget()
                build = [r for r in rows if r['fold']!=f]
                assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==f})
                eta, nested = reuse.nested_eta(build,s,audit,budget)
                clock,_ = reuse.clock(build,audit)
                scaffolds = reuse.scaffold_fit(build,s)
                membership = calibration(build,eta,budget)
                complement = complements(scaffolds,audit)
                fits[f] = dict(scaffold=scaffolds,clock=clock,eta=eta,stock={r['word'] for r in build},
                               calibration=membership,complement=complement)
                training[str(f)] = dict(clock=clock,eta=eta,membership=membership,nested_eta=nested,
                                       complement={k:z['complements'] for k,z in complement.items()})
            panels,ledger = score(rows,fits,1714000+100*i+10*j,audit,budget)
            generated = generate(rows,fits,s,1714100+10000*i+5000*j,budget)
            signs[s][v] = dict(dispositions=dispositions,forecasts=panels,training=training,
                               generation=generated,ledger=ledger)
            checkpoint(dict(view=v,sign=s,words=len(rows),cohorts=117))
    flags = {s:decision(v) for s,v in signs.items()}
    return dict(outcome=flags['i']['score'],decisions=flags,signs=signs,source_policy_counts=policy)


def qualify():
    r = [dict(role='SECOND',group='A',shape=('a','b')),dict(role='SECOND',group='B',shape=('c','d'))]
    f = reuse.scaffold_fit(r,'i')
    c,d = [complements(f,a) for a in (False,True)]
    for role in ROLES:
        for i in (0,1):
            assert abs(c[role]['complements'][i]-d[role]['complements'][i])<1e-14
    fit = dict(scaffold=f,calibration={k:{'probability':.4} for k in ROLES},complement=c)
    assert probs(fit,'SECOND',('a','b'))[1:]==(.3,.3)
    assert probs(fit,'SECOND',('a','d'))[2]>probs(fit,'SECOND',('a','d'))[1]
    for lex in (False,True):
        assert all(draw_new(f,'SECOND',Random(j),lex)[0] not in seen(f,'SECOND') for j in range(40))
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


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
        for row,split,folds in reuse.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(x['forecasts']['NOVEL_SCAFFOLD']['support']['passes'] and
               sum(q['branches'].get('UNSEEN_FRESH',0) for q in x['generation']['shared_draws'])>0
               for v in r['signs'].values() for x in v.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['positive exact finite complement and membership parity','nested held groups',
                'actual metadata loader','full novel-scaffold forecasts and 39 coupled cohorts']))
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

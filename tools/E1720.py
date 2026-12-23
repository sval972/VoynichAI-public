"""Test matched y-to-q boundary odds in a normalized complete-word law."""
from collections import Counter, defaultdict
from fractions import Fraction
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

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1719 as familiar

whole,swap,prior = familiar.whole,familiar.swap,familiar.prior
base,page,edits,aligned,encode = familiar.base,familiar.page,familiar.edits,familiar.aligned,familiar.encode
SOURCE = familiar.SOURCE
OUT = 'results/E1720'
REG = 'data/metadata/E1720_registration.json'
PROTOCOL = 'experiments/E1720_COMPLETE_WORD_BOUNDARY_ODDS_PROTOCOL.md'
CODE = 'tools/E1720.py'
MODELS = ('BASE','FORWARD','REVERSE')
PANELS = {'ELIGIBLE':(500,20),'FULL':(500,20),'NOVEL':(80,15)}
Q_METRICS = ('q_rate','edge_gap','matched_excess')
Q_TOLS = (.02,.03,.005)


def observed_context(rows):
    groups = defaultdict(lambda:defaultdict(Counter))
    prior_row = None
    for r in rows:
        if prior_row and prior_row['locus']==r['locus']:
            groups[r['role']][r['group']][prior_row['word'].endswith('y')] += 1
        prior_row = r
    return {role:fsum(z[True]/z.total() for z in g.values())/len(g) for role,g in groups.items()}


def tilted(q,weight):
    return q*weight/(1-q+q*weight)


def solve(q,y,ratio):
    if q==0 or q==1:
        return 1.,1.
    lo,hi = min(1.,1/ratio),max(1.,1/ratio)
    for _ in range(55):
        mid = (lo+hi)/2
        if (1-y)*tilted(q,mid)+y*tilted(q,ratio*mid)<q:
            lo = mid
        else:
            hi = mid
    a = (lo+hi)/2
    b = ratio*a
    assert abs((1-y)*tilted(q,a)+y*tilted(q,b)-q)<1e-13
    return a,b


def q_law(spec,cells,clock,stock,y,audit):
    ix = whole.INDEX['q']
    initial = np.zeros(len(spec['p0']))
    initial[ix] = spec['p0'][ix]
    markov_class = whole.absorbing(initial,spec['trans'],whole.SIGN,audit)
    emp = [fsum(p for w,p in spec['empirical'].items() if w.startswith('q') and
                bool(whole.typed(w,audit))==bool(c)) for c in (0,1)]
    totals = [spec['mix']*emp[c]+(1-spec['mix'])*q for c,q in
              enumerate((float(initial[ix])-markov_class,markov_class))]
    known = [fsum(familiar.pair_probability(spec,clock,w,k,audit)[1] for w,k in stock
                  if w.startswith('q') and bool(k)==bool(c)) for c in (0,1)]
    result = {}
    for c in (0,1):
        result[c] = {}
        for unseen,p in ((False,known[c]/cells[c]['known'][1]),
                         (True,(totals[c]-known[c])/cells[c]['unseen'][1])):
            assert -1e-10<=p<=1+1e-10
            p = min(1.,max(0.,p))
            weights = ((1.,1.),solve(p,y,2.),solve(p,y,.5))
            result[c][unseen] = dict(q=p,weights=weights)
    return result


def fit_train(rows,audit,budget):
    eta,nested = whole.fit_eta(rows,audit,budget)
    word_law = {r:swap.initialize(s) for r,s in whole.word_model(rows,audit,True).items()}
    admitted = [r | {'k':r['kind'][1]} for r in rows if r['kind']]
    clk,_ = swap.transfer.reuse.clock(admitted,audit)
    stock = sorted({r['word']:r['kind'] for r in rows}.items())
    cells = {role:familiar.fit_cells(spec,clk,stock,audit) for role,spec in word_law.items()}
    pi = familiar.calibration(rows,word_law,eta,audit,budget)
    histories = observed_context(rows)
    q = {r:q_law(s,cells[r],clk,stock,histories.get(r,0.),audit) for r,s in word_law.items()}
    fit = dict(base=word_law,eta=eta,clock=clk,cells=cells,calibration=pi,stock={w for w,_ in stock},q=q)
    receipt = dict(eta=eta,nested=nested,clock=clk,y_context=histories,
                   q={r:{str(c):{str(n):z for n,z in t.items()} for c,t in p.items()} for r,p in q.items()})
    return fit,receipt


def score(rows,fits,seed,audit,budget):
    past,counts = Counter(),defaultdict(Counter)
    groups = {k:defaultdict(list) for k in PANELS}
    ledger,previous = [],None
    for i,r in enumerate(rows):
        if i%200==0:
            budget()
        f = fits[r['fold']]
        p,role,w = (r[k] for k in ('page','role','word'))
        y = previous['word'].endswith('y') if previous and previous['locus']==r['locus'] else None
        raw,novel = familiar.probabilities(f,r,audit)
        q = f['q'][role][int(bool(r['kind']))][novel]
        weights = [p[int(y)] for p in q['weights']] if y is not None else [1.]*3
        eta = f['eta'] if past[p] else 0.
        copy = counts[p][w]/past[p] if past[p] else 0.
        logs = [log2((1-eta)*raw[3]*(t if w.startswith('q') else 1)/(1-q['q']+q['q']*t)+eta*copy)
                for t in weights]
        for k,ok in zip(PANELS,(y is not None,True,novel),strict=True):
            if ok:
                groups[k][r['group']].append(logs)
        ledger.append(dict(locus=r['locus'],index=r['i'],group=r['group'],prior_y=y,
                           word_sha=edits.word_hash(w),q=w.startswith('q'),novel=novel,bits=logs))
        past[p] += 1
        counts[p][w] += 1
        previous = r
    result = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,(k,g) in enumerate(groups.items()):
        n = sum(map(len,g.values()))
        a,b = PANELS[k]
        support = dict(words=n,groups=len(g),passes=n>=a and len(g)>=b)
        out = dict(support=support)
        if support['passes']:
            out['contrasts'] = {}
            for x,y in ((1,0),(2,0),(1,2)):
                values = [dict(group=h,glyphs=len(q),gain_bits=fsum(z[x]-z[y] for z in q))
                          for h,q in sorted(g.items())]
                u = boot(values,seed+i)['summary']
                u['negative_groups'] = sum(x['gain_bits']<-1e-10 for x in values)
                out['contrasts'][MODELS[x]+'-'+MODELS[y]] = u
        result[k] = out
    return result,ledger


def draw_cell(f,role,c,novel,rng):
    if novel:
        return familiar.draw_unseen(f,role,c,1,rng)[0]
    t = f['cells'][role][c]
    return t['words'][whole.choose(t['cdf'][1],rng)]


def sample(rows,fits,seed,budget):
    branch,mem,shared_rng = [Random(seed+i) for i in range(3)]
    rng = {m:Random(seed+3+i) for i,m in enumerate(MODELS)}
    histories = defaultdict(list)
    words = {m:[] for m in MODELS}
    previous_locus = None
    assignments,attempts = [],0
    for i,r in enumerate(rows):
        if i%500==0:
            budget()
        f = fits[r['fold']]
        p,role,locus = (r[k] for k in ('page','role','locus'))
        past = histories[p]
        if past and mem.random()<f['eta']:
            donor = past[mem.randrange(len(past))]
            for m in MODELS:
                words[m].append(words[m][donor])
            assignments.append(('memory',donor))
        else:
            c = int(branch.random()<f['base'][role]['class_mass'])
            novel = branch.random()<f['calibration'][role][c]['unseen']
            assignments.append((c,novel))
            spec = f['q'][role][c][novel]
            common = draw_cell(f,role,c,novel,shared_rng)
            for k,m in enumerate(MODELS):
                y = words[m][-1].endswith('y') if previous_locus==locus else None
                weight = spec['weights'][k][int(y)] if y is not None else 1.
                w = common
                for j in range(1,1001):
                    accept = (weight if w.startswith('q') else 1.)/max(1.,weight)
                    if accept==1. or rng[m].random()<accept:
                        break
                    w = draw_cell(f,role,c,novel,rng[m])
                else:
                    raise ValueError('BOUNDARY_TILT_REJECTION_CAP')
                attempts = max(attempts,j)
                assert bool(whole.typed(w))==bool(c) and (w not in f['stock'])==novel
                words[m].append(w)
        histories[p].append(i)
        previous_locus = locus
    return words,dict(shared_assignments=sha256(encode(assignments)).hexdigest(),max_tilt_attempts=attempts)


def boundary(rows,words):
    strata = defaultdict(lambda:[0]*4)
    groups = defaultdict(lambda:[0]*6)
    before = None
    for r,w in zip(rows,words,strict=True):
        g = groups[r['group']]
        q = w.startswith('q')
        g[0] += 1
        g[1] += q
        if before and before[0]==r['locus']:
            y = before[1].endswith('y')
            k = 2 if y else 4
            g[k] += 1
            g[k+1] += q
            stripped = w[1:] if q else w
            if stripped:
                z = strata[r['group'],r['page'],r['role'],stripped]
                z[0] += 1
                z[1] += q
                z[2] += y
                z[3] += y and q
        before = r['locus'],w
    residual = defaultdict(Fraction)
    count = cells = 0
    active_groups = set()
    for (g,*_), (n,q,y,observed) in strata.items():
        if 0<q<n and 0<y<n:
            count += n
            cells += 1
            active_groups.add(g)
        residual[g] += observed-Fraction(q*y,n)
    q_rate = fsum(z[1]/z[0] for z in groups.values())/len(groups)
    gaps = [z[3]/z[2]-z[5]/z[4] for z in groups.values() if z[2] and z[4]]
    eligible = [float(residual[g])/(z[2]+z[4]) for g,z in groups.items() if z[2]+z[4]]
    return dict(q_rate=q_rate,edge_gap=fsum(gaps)/len(gaps) if gaps else None,
                matched_excess=fsum(eligible)/len(eligible) if eligible else None,
                support=dict(events=count,cells=cells,groups=len(active_groups),
                             passes=count>=50 and cells>=10 and len(active_groups)>=5))


def generate(rows,fits,seed,budget):
    def measures(words):
        r = whole.measures(rows,words,fits)
        b = boundary(rows,words)
        r['metrics'].update({k:b[k] for k in Q_METRICS})
        return r | dict(boundary_support=b['support'])
    observed = measures([r['word'] for r in rows])
    sims,shared = {m:[] for m in MODELS},[]
    for j in range(39):
        budget()
        outputs,r = sample(rows,fits,seed+100*j,budget)
        shared.append(r)
        for m,words in outputs.items():
            sims[m].append(measures(words))
    summary = {}
    for m,cohorts in sims.items():
        z = {}
        for key,tol in zip(whole.METRICS+Q_METRICS,whole.MARGINS+Q_TOLS,strict=True):
            x = observed['metrics'][key]
            y = [r['metrics'][key] for r in cohorts]
            if x is None or any(q is None for q in y):
                z[key] = dict(passes=False)
                continue
            lo,mid,hi = min(y),median(y),max(y)
            z[key] = dict(minimum=lo,median=mid,maximum=hi,passes=lo<=x<=hi and abs(x-mid)<=tol)
        q_support = observed['boundary_support']['passes'] and all(r['boundary_support']['passes'] for r in cohorts)
        q_joint = q_support and all(z[k]['passes'] for k in Q_METRICS)
        word_joint = (observed['class_pairs']>=30 and observed['class_pair_groups']>=10 and
                      observed['class_groups']>=20 and min(r['class_groups'] for r in cohorts)>=20 and
                      all(z[k]['passes'] for k in whole.METRICS))
        summary[m] = dict(metrics=z,q_support=q_support,q_joint=q_joint,word_joint=word_joint)
    return dict(native=observed,summary=summary,simulations=sims,shared=shared)


def decision(views):
    data = [z['forecasts']['ELIGIBLE'] for z in views.values()]
    supported = all(q['support']['passes'] for q in data)
    wins = supported and all(q['contrasts'][key]['mean']>.01 and q['contrasts'][key]['low']>1e-10
                             for q in data for key in ('FORWARD-BASE','FORWARD-REVERSE'))
    q = [m for m in MODELS if all(r['generation']['summary'][m]['q_joint'] for r in views.values())]
    joint = [m for m in q if all(r['generation']['summary'][m]['word_joint'] for r in views.values())]
    return dict(status='FORWARD_BOUNDARY_SCORE_ADVANTAGE' if wins else 'UNRESOLVED_BOUNDARY_SCORE' if supported
                else 'UNASSESSABLE_BOUNDARY_SUPPORT',q_joint=q,complete_joint=joint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    output = {}
    for i,v in enumerate(prior.prefix.VIEWS):
        rows = whole.project(entries[v],audit,budget)
        fits,training = {},{}
        for f in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold']!=f]
            assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==f})
            fits[f],training[str(f)] = fit_train(build,audit,budget)
        forecasts,ledger = score(rows,fits,1720000+100*i,audit,budget)
        gen = generate(rows,fits,1720100+10000*i,budget)
        output[v] = dict(forecasts=forecasts,generation=gen,training=training,ledger=ledger)
        checkpoint(dict(view=v,words=len(rows),generated_cohorts=117))
    flag = decision(output)
    return dict(outcome=flag['status'],decision=flag,views=output,source_policy_counts=policy)


def qualify():
    for p in (0.,.001,.23,.94,1.):
        for y in (0.,.12,.5,.91,1.):
            for ratio in (.5,2.):
                a,b = solve(p,y,ratio)
                assert abs((1-y)*tilted(p,a)+y*tilted(p,b)-p)<1e-12
                assert p in (0,1) or abs(b/a-ratio)<1e-12
    rows = [dict(word='qain',group='A',role='SECOND'),dict(word='aiin',group='B',role='SECOND'),
            dict(word='qoy',group='A',role='SECOND'),dict(word='dal',group='B',role='SECOND')]
    spec = swap.initialize(whole.word_model(rows,True,True)['SECOND'])
    stock = [(r['word'],whole.typed(r['word'])) for r in rows]
    clock = (.7,.04)
    cells = familiar.fit_cells(spec,clock,stock,True)
    a,b = [q_law(spec,cells,clock,stock,.4,z) for z in (False,True)]
    assert all(abs(a[c][n]['q']-b[c][n]['q'])<1e-10 for c in (0,1) for n in (False,True))
    familiar.qualify()


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for row,split,folds in whole.fixture():
        words = list(row['tokens'])
        j = row['source_line_start']
        if len(words)>=6:
            words[1] = 'doy' if j%2 else 'dor'
            words[2] = ('q' if j%2 else '')+words[2].lstrip('q')
            words[4] = ('q' if j%3==0 else '')+words[4].lstrip('q')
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
    assert all(z['forecasts']['ELIGIBLE']['support']['passes'] and len(z['generation']['shared'])==39
               for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['finite plus absorbing q mass','fixed context odds and matched marginal',
                'actual metadata loader','full generated history and independent audit']))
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

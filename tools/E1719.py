"""Calibrate exact complete-word familiarity at fixed typed class mass."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from math import fsum, isclose, log2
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
from tools import E1717 as swap

whole,prior = swap.whole,swap.prior
base,page,edits,aligned,encode = swap.base,swap.page,swap.edits,swap.aligned,swap.encode
SOURCE = swap.SOURCE
OUT = 'results/E1719'
REG = 'data/metadata/E1719_registration.json'
PROTOCOL = 'experiments/E1719_COMPLETE_WORD_FAMILIARITY_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1718_TRAIN_PRESELECTION.md'
CODE = 'tools/E1719.py'
MODELS = ('BASE','CLOCK','CAL_BASE','CAL_CLOCK')
PANELS = whole.PANELS


def pair_probability(spec,theta,word,kind,audit):
    original = whole.baseline(spec,word)
    if not kind:
        return original,original
    s,k = kind
    marginal = swap.shape_terms(spec,s)[0]
    width = prior.duration_pmf('CLOCK',theta,k,audit)[-1]
    return original,marginal*width


def fit_cells(spec,theta,stock,audit):
    tables = {0:[[],[],[]],1:[[],[],[]]}
    for w,kind in stock:
        c = int(bool(kind))
        a,b = pair_probability(spec,theta,w,kind,audit)
        r = tables[c]
        r[0].append(w)
        r[1].append(a)
        r[2].append(b)
    out = {}
    for c,(words,a,b) in tables.items():
        class_mass = spec['class_mass'] if c else 1-spec['class_mass']
        assert words
        known = [fsum(x) for x in (a,b)]
        unseen = [class_mass-p for p in known]
        assert min(known)>0 and min(unseen)>0
        out[c] = dict(words=words,cdf=[list(accumulate(x)) for x in (a,b)],
                      class_mass=class_mass,known=known,unseen=unseen)
    return out


def calibration(rows,fit,eta,audit,budget):
    groups = defaultdict(list)
    word_groups = defaultdict(set)
    for r in rows:
        groups[r['group']].append(r)
        word_groups[r['word']].add(r['group'])
    rho = Fraction(str(eta))
    receipt = defaultdict(list)
    for g,rs in sorted(groups.items()):
        budget()
        past = Counter()
        novel_history = defaultdict(Counter)
        values = defaultdict(list)
        for r in rs:
            w,p,role = (r[k] for k in ('word','page','role'))
            c = int(bool(r['kind']))
            outside = word_groups[w]=={g}
            weight = rho if past[p] else Fraction()
            for k in (0,1):
                memory = weight*Fraction(novel_history[p][k],past[p]) if past[p] else Fraction()
                values[role,k].append((Fraction(int(c==k and outside))-memory,1-weight))
            past[p] += 1
            novel_history[p][c] += outside
        for key,r in values.items():
            receipt[key].append(tuple(sum(x[i] for x in r)/len(r) for i in (0,1)))
    out = {}
    for role,spec in fit.items():
        out[role] = {}
        canonical = spec['class_mass']
        if audit:
            empirical = fsum(p for w,p in spec['empirical'].items() if whole.typed(w))
            solved = whole.absorbing(spec['p0'],spec['trans'],whole.SIGN,False)
            canonical = spec['mix']*empirical+(1-spec['mix'])*solved
            assert isclose(canonical,spec['class_mass'],rel_tol=1e-8,abs_tol=1e-14)
        for c in (0,1):
            r = receipt[role,c]
            class_mass = canonical if c else 1-canonical
            a,b = [sum(x[i] for x in r)/len(r) for i in (0,1)] if r else [Fraction(1,2),Fraction(1)]
            raw = float(a/b)/class_mass if r else .5
            pi = min(.98,max(.02,raw))
            if audit and r:
                independent = spec['class_mass'] if c else 1-spec['class_mass']
                alternative = float(a/b)/independent
                assert isclose(raw,alternative,rel_tol=1e-8,abs_tol=1e-12)
                assert abs(pi-min(.98,max(.02,alternative)))<1e-10
            out[role][c] = dict(raw=raw,unseen=pi,groups=len(r),clipped=pi!=raw,
                                residual_observed=str(a),fresh_fraction=str(b))
    return out


def matched(raw,cells,pi,novel):
    mass = cells['unseen'] if novel else cells['known']
    rate = pi if novel else 1-pi
    return [q*cells['class_mass']*rate/m for q,m in zip(raw,mass,strict=True)]


def probabilities(fit,row,audit):
    role,c = row['role'],int(bool(row['kind']))
    raw = pair_probability(fit['base'][role],fit['clock'],row['word'],row['kind'],audit)
    outside = row['word'] not in fit['stock']
    conditioned = matched(raw,fit['cells'][role][c],fit['calibration'][role][c]['unseen'],outside)
    return (*raw,*conditioned),outside


def score(rows,fits,seed,audit,budget):
    tables = {k:defaultdict(list) for k in PANELS}
    past,counts = Counter(),defaultdict(Counter)
    ledger = []
    for j,r in enumerate(rows):
        if j%200==0:
            budget()
        f = fits[r['fold']]
        p,w = r['page'],r['word']
        eta = f['eta'] if past[p] else 0.
        copy = counts[p][w]/past[p] if past[p] else 0.
        raw,novel = probabilities(f,r,audit)
        logs = [log2((1-eta)*q+eta*copy) for q in raw]
        if not r['kind']:
            assert logs[0]==logs[1] and logs[2]==logs[3]
        for k,yes in zip(PANELS,(True,bool(r['kind']),novel,novel and bool(r['kind'])),strict=True):
            if yes:
                tables[k][r['group']].append(logs)
        ledger.append(dict(group=r['group'],locus=r['locus'],index=r['i'],word_sha=edits.word_hash(w),
                           in_class=bool(r['kind']),novel=novel,bits=logs))
        past[p] += 1
        counts[p][w] += 1
    panels = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j,(k,g) in enumerate(tables.items()):
        n = sum(map(len,g.values()))
        a,b = PANELS[k]
        support = dict(words=n,groups=len(g),passes=n>=a and len(g)>=b)
        z = dict(support=support)
        if support['passes']:
            sums = {g:[fsum(x[i] for x in rs) for i in range(4)] for g,rs in sorted(g.items())}
            z['contrasts'] = {}
            for i,h in ((1,0),(2,0),(3,1),(3,2),(3,0)):
                r = [dict(group=k,glyphs=len(g[k]),gain_bits=x[i]-x[h]) for k,x in sums.items()]
                q = boot(r,seed+j)['summary']
                q['negative_groups'] = sum(x['gain_bits']<-1e-10 for x in r)
                z['contrasts'][MODELS[i]+'-'+MODELS[h]] = q
        panels[k] = z
    return panels,ledger


def draw_unseen(f,role,c,law,rng):
    original = f['base'][role]
    stock = f['stock']
    redraw = c and law==1
    spec = original if redraw else original | {'mix':0.}
    for attempt in range(1,10001):
        w = whole.draw_baseline(spec,rng)
        k = whole.typed(w)
        if bool(k)!=bool(c):
            continue
        if redraw:
            (a,b),_ = k
            n = prior.sample_duration('CLOCK',f['clock'],rng)
            w = a+'i'*n+b
        if w not in stock:
            return w,attempt
    raise ValueError('UNSEEN_WORD_DRAW_CAP')


def simulate(rows,fits,seed,budget):
    class_rng,novel_rng,base_rng,clock_rng,memory_rng = [Random(seed+i) for i in range(5)]
    words = {m:[] for m in MODELS}
    history = defaultdict(list)
    choices,classes,peak = Counter(),[],0
    for j,r in enumerate(rows):
        if j%500==0:
            budget()
        f = fits[r['fold']]
        p,role = r['page'],r['role']
        past = history[p]
        if past and memory_rng.random()<f['eta']:
            k = past[memory_rng.randrange(len(past))]
            for m in MODELS:
                words[m].append(words[m][k])
            classes.append(classes[k])
            choices['memory'] += 1
        else:
            c = int(class_rng.random()<f['base'][role]['class_mass'])
            classes.append(c)
            cells = f['cells'][role][c]
            z = novel_rng.random()
            pi = f['calibration'][role][c]['unseen']
            flags = [z<x/cells['class_mass'] for x in cells['unseen']]+[z<pi,z<pi]
            candidates = {}
            for i,m in enumerate(MODELS):
                law = i%2 if c else 0
                novel = flags[i]
                key = (law,novel)
                if key not in candidates:
                    rng = (base_rng,clock_rng)[law]
                    if novel:
                        w,steps = draw_unseen(f,role,c,law,rng)
                        peak = max(peak,steps)
                    else:
                        w = cells['words'][whole.choose(cells['cdf'][law],rng)]
                    assert bool(whole.typed(w))==bool(c) and (w not in f['stock'])==novel
                    candidates[key] = w
                words[m].append(candidates[key])
                choices[m+'_novel_fresh'] += novel
        past.append(j)
    assert all([int(bool(whole.typed(w))) for w in ws]==classes for ws in words.values())
    return words,dict(branches=dict(choices),class_sha=sha256(encode(classes)).hexdigest(),max_attempts=peak)


def measurements(rows,words,fits):
    y = whole.measures(rows,words,fits)
    groups = {0:defaultdict(Counter),1:defaultdict(Counter)}
    for r,w in zip(rows,words,strict=True):
        g = groups[int(bool(whole.typed(w)))][r['group']]
        g[w not in fits[r['fold']]['stock']] += 1
    y['novel_by_class'] = {
        str(c):fsum(a[True]/a.total() for a in groups[c].values())/len(groups[c]) if groups[c] else None
        for c in (0,1)
    }
    return y


def generate(rows,fits,seed,budget):
    native = measurements(rows,[r['word'] for r in rows],fits)
    sims,receipts = {m:[] for m in MODELS},[]
    for j in range(39):
        budget()
        words,q = simulate(rows,fits,seed+100*j,budget)
        receipts.append(q)
        for m,w in words.items():
            sims[m].append(measurements(rows,w,fits))
    out = {}
    for m,z in sims.items():
        checks = {}
        for key,tol in zip(whole.METRICS,whole.MARGINS,strict=True):
            v = [r['metrics'][key] for r in z]
            y = native['metrics'][key]
            if y is None or any(x is None for x in v):
                checks[key] = dict(passes=False)
                continue
            lo,mid,hi = min(v),median(v),max(v)
            checks[key] = dict(minimum=lo,median=mid,maximum=hi,
                               passes=lo<=y<=hi and abs(y-mid)<=tol)
        rates = {str(c):median(vals) if (vals:=[x['novel_by_class'][str(c)] for x in z if
                                               x['novel_by_class'][str(c)] is not None]) else None for c in (0,1)}
        out[m] = dict(metrics=checks,novel_by_class_medians=rates,
                      passes=native['class_pairs']>=30 and native['class_pair_groups']>=10 and
                      native['class_groups']>=20 and min(x['class_groups'] for x in z)>=20 and
                      all(a['passes'] for a in checks.values()))
    return dict(native=native,summary=out,simulations=sims,shared=receipts)


def decision(views):
    score = [v['forecasts'] for v in views.values()]
    if not all(r['support']['passes'] for q in score for r in q.values()):
        return dict(status='UNASSESSABLE_FAMILIARITY_SUPPORT',calibration=False,duration=False,joint=[])
    def check(panels,name):
        return all(r[k]['contrasts'][name]['mean']>.03 and r[k]['contrasts'][name]['low']>1e-10
                   for r in score for k in panels)
    calibration_gain = check(('FULL','NOVEL'),'CAL_CLOCK-CLOCK')
    duration_gain = check(('FULL','CLASS'),'CAL_CLOCK-CAL_BASE')
    joint = [m for m in MODELS if all(r['generation']['summary'][m]['passes'] for r in views.values())]
    return dict(status='FAMILIARITY_AND_CLOCK_SCORE_GAINS' if calibration_gain and duration_gain else
                'FAMILIARITY_SCORE_GAIN' if calibration_gain else
                'CLOCK_GAIN_AFTER_CALIBRATION' if duration_gain else 'UNRESOLVED_FAMILIARITY',
                calibration=calibration_gain,duration=duration_gain,joint=joint)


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
            eta,nested = whole.fit_eta(build,audit,budget)
            a = {r:swap.initialize(x) for r,x in whole.word_model(build,audit,True).items()}
            admissible = [r | {'k':r['kind'][1]} for r in build if r['kind']]
            clock,_ = swap.transfer.reuse.clock(admissible,audit)
            stock = sorted({r['word']:r['kind'] for r in build}.items())
            cells = {role:fit_cells(spec,clock,stock,audit) for role,spec in a.items()}
            pi = calibration(build,a,eta,audit,budget)
            fits[f] = dict(base=a,eta=eta,clock=clock,cells=cells,calibration=pi,stock={w for w,_ in stock})
            training[str(f)] = dict(eta=eta,nested=nested,clock=clock,calibration=pi,
                masses={r:{str(c):{k:z[k] for k in ('class_mass','known','unseen')}
                            for c,z in x.items()} for r,x in cells.items()})
        forecasts,ledger = score(rows,fits,1719000+100*i,audit,budget)
        g = generate(rows,fits,1719100+10000*i,budget)
        output[v] = dict(forecasts=forecasts,ledger=ledger,generation=g,training=training)
        checkpoint(dict(view=v,words=len(rows),cohorts=156))
    flag = decision(output)
    return dict(outcome=flag['status'],decision=flag,views=output,source_policy_counts=policy)


def qualify():
    rows = [dict(word='aib',role='SECOND',group='A'),dict(word='aiib',role='SECOND',group='B'),
            dict(word='ab',role='SECOND',group='C')]
    spec = swap.initialize(whole.word_model(rows,True,True)['SECOND'])
    clock = (.72,.04)
    stock = [(r['word'],whole.typed(r['word'])) for r in rows]
    cells = fit_cells(spec,clock,stock,True)
    for c in (0,1):
        values = [pair_probability(spec,clock,w,k,True) for w,k in stock if bool(k)==bool(c)]
        for i in (0,1):
            assert isclose(sum(matched(x,cells[c],.3,False)[i] for x in values),
                           .7*cells[c]['class_mass'],rel_tol=1e-12)
    assert isclose(sum(x['class_mass'] for x in cells.values()),1.,rel_tol=1e-12)
    swap.qualify()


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
        for row,split,folds in whole.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['forecasts']['NOVEL_CLASS']['support']['passes'] and len(z['generation']['shared'])==39
               for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact known mass and unchanged within-cell conditionals','actual metadata loader',
                'held-group membership calibration and full generated audit']))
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
    for path in (REG,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

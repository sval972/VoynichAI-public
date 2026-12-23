"""Swap exact scaffold and duration factors inside a fixed word class."""
from collections import Counter, defaultdict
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
from tools import E1716 as whole

base,page,edits,aligned,encode = whole.base,whole.page,whole.edits,whole.aligned,whole.encode
prior,transfer = whole.prior,whole.transfer
SOURCE = whole.SOURCE
OUT = 'results/E1717'
REG = 'data/metadata/E1717_registration.json'
PROTOCOL = 'experiments/E1717_RUN_SCAFFOLD_FACTOR_SWAP_PROTOCOL.md'
CODE = 'tools/E1717.py'
MODELS = ('BASE','CLOCK_ONLY','SCAFFOLD_ONLY','BOTH')
PANELS = whole.PANELS


def initialize(spec):
    by_shape = defaultdict(dict)
    for w,p in spec['empirical'].items():
        split = whole.typed(w)
        if split:
            shape,n = split
            by_shape[shape][n] = p
    spec['empirical_widths'] = dict(by_shape)
    spec['shape_cache'] = {}
    return spec


def shape_terms(spec,shape):
    if shape not in spec['shape_cache']:
        word = shape[0]+'i'+shape[1]
        seq = [whole.INDEX[c] for c in word]
        p = spec['p0'][seq[0]]
        for a,b in zip(seq,[*seq[1:],whole.EOS],strict=True):
            p *= spec['trans'][a,b]
        mix = spec['mix']
        r = float(spec['trans'][whole.SIGN,whole.SIGN])
        mark = (1-mix)*float(p)
        hist = spec['empirical_widths'].get(shape,{})
        empirical = mix*fsum(hist.values())
        total = empirical+mark/(1-r)
        lengths = sorted(hist)
        cdf = list(accumulate(hist[k] for k in lengths))
        spec['shape_cache'][shape] = (total,mark,r,empirical,hist,lengths,cdf)
    return spec['shape_cache'][shape]


def factors(fit,row,audit):
    spec = fit['base'][row['role']]
    old = whole.baseline(spec,row['word'])
    if not row['kind']:
        return (old,)*4,None
    shape,k = row['kind']
    total,mark,r,_,hist,_,_ = shape_terms(spec,shape)
    class_mass = spec['class_mass']
    bs = total/class_mass
    bw = (spec['mix']*hist.get(k,0.)+mark*r**(k-1))/total
    q = fit['class']
    ts = transfer.law(q,row['role'],shape)[2]
    tw = prior.duration_pmf('CLOCK',q['clock'],k,audit)[-1]
    assert isclose(old,class_mass*bs*bw,rel_tol=1e-12,abs_tol=0.)
    clocks,scaffold = log2(tw/bw),log2(ts/bs)
    new = class_mass*ts*tw
    assert abs((log2(new)-log2(old))-(clocks+scaffold))<1e-11
    return (old,total*tw,class_mass*ts*bw,new),(clocks,scaffold)


def conditional_draw(spec,inside,rng):
    for _ in range(10000):
        w = whole.draw_baseline(spec,rng)
        if bool(whole.typed(w))==inside:
            return w
    raise ValueError('CONDITIONAL_WORD_DRAW_CAP')


def width_draw(spec,shape,rng):
    total,_,r,empirical,_,lengths,cdf = shape_terms(spec,shape)
    if rng.random()<empirical/total:
        return lengths[whole.choose(cdf,rng)]
    return prior.geom(rng,r)


def sample(rows,fits,seed,budget):
    choice_rng,base_rng,shape_rng,width_rng,alt_rng,history_rng = [Random(seed+i) for i in range(6)]
    streams = {m:[] for m in MODELS}
    prior_rows, flags = defaultdict(list),[]
    for j,row in enumerate(rows):
        if j%500==0:
            budget()
        fit = fits[row['fold']]
        past = prior_rows[row['page']]
        if past and history_rng.random()<fit['eta']:
            k = past[history_rng.randrange(len(past))]
            for m in MODELS:
                streams[m].append(streams[m][k])
            flags.append(flags[k])
        else:
            role = row['role']
            spec = fit['base'][role]
            inside = choice_rng.random()<spec['class_mass']
            w = conditional_draw(spec,inside,base_rng)
            flags.append(inside)
            if inside:
                (a,b),_ = whole.typed(w)
                (x,y),_ = whole.typed(whole.draw_class(fit['class'],role,shape_rng))
                n = prior.sample_duration('CLOCK',fit['class']['clock'],width_rng)
                k = width_draw(spec,(x,y),alt_rng)
                assert max(n,k)<=8192
                outputs = (w,a+'i'*n+b,x+'i'*k+y,x+'i'*n+y)
            else:
                outputs = (w,)*4
            for m,x in zip(MODELS,outputs,strict=True):
                streams[m].append(x)
        past.append(j)
    assert all([bool(whole.typed(w)) for w in words]==flags for words in streams.values())
    return streams,sha256(encode(flags)).hexdigest()


def score(rows,fits,seed,audit,budget):
    past,counts = Counter(),defaultdict(Counter)
    panels = {k:defaultdict(list) for k in PANELS}
    pieces = {k:defaultdict(list) for k in ('CLASS','NOVEL_CLASS')}
    ledger = []
    for j,r in enumerate(rows):
        if j%200==0:
            budget()
        f = fits[r['fold']]
        page_id,w = r['page'],r['word']
        eta = f['eta'] if past[page_id] else 0.
        old = counts[page_id][w]/past[page_id] if past[page_id] else 0.
        probs,component = factors(f,r,audit)
        logs = [log2((1-eta)*p+eta*old) for p in probs]
        novel = w not in f['stock']
        for k,yes in zip(PANELS,(True,bool(r['kind']),novel,novel and bool(r['kind'])),strict=True):
            if yes:
                panels[k][r['group']].append(logs)
        if component is not None:
            pieces['CLASS'][r['group']].append(component)
            if novel:
                pieces['NOVEL_CLASS'][r['group']].append(component)
        ledger.append(dict(group=r['group'],locus=r['locus'],index=r['i'],novel=novel,kind=bool(r['kind']),
                           word_sha=edits.word_hash(w),bits=logs,components=component))
        past[page_id] += 1
        counts[page_id][w] += 1
    out,parts = {},{}
    boot = base.reference_bootstrap if audit else base.bootstrap
    def summarize(table,index,values):
        records = [dict(group=g,glyphs=len(rows),gain_bits=fsum(values(x) for x in rows))
                   for g,rows in sorted(table.items())]
        u = boot(records,index)['summary']
        u['negative_groups'] = sum(x['gain_bits']<-1e-10 for x in records)
        return u
    for j,(k,table) in enumerate(panels.items()):
        n = sum(map(len,table.values()))
        a,b = PANELS[k]
        support = dict(words=n,groups=len(table),passes=n>=a and len(table)>=b)
        z = dict(support=support)
        if support['passes']:
            z['comparisons'] = {m+'-'+n:summarize(table,seed+j,lambda x:x[i]-x[k])
                                for i,m in enumerate(MODELS) for k,n in enumerate(MODELS) if i!=k}
        out[k] = z
    for j,(k,table) in enumerate(pieces.items()):
        if out[k]['support']['passes']:
            parts[k] = dict(clock=summarize(table,seed+10+j,lambda x:x[0]),
                            scaffold=summarize(table,seed+10+j,lambda x:x[1]),
                            both=summarize(table,seed+10+j,sum))
    return out,parts,ledger


def generate(rows,fits,seed,budget):
    native = whole.measures(rows,[r['word'] for r in rows],fits)
    sims,shared = {m:[] for m in MODELS},[]
    for j in range(39):
        budget()
        words,digest = sample(rows,fits,seed+100*j,budget)
        shared.append(digest)
        for m,w in words.items():
            sims[m].append(whole.measures(rows,w,fits))
    out = {}
    for m,series in sims.items():
        measurements = {}
        for key,tol in zip(whole.METRICS,whole.MARGINS,strict=True):
            actual = native['metrics'][key]
            vals = [q['metrics'][key] for q in series]
            if actual is None or any(z is None for z in vals):
                measurements[key] = dict(passes=False)
                continue
            lo,mid,hi = min(vals),median(vals),max(vals)
            measurements[key] = dict(minimum=lo,median=mid,maximum=hi,
                                     passes=lo<=actual<=hi and abs(actual-mid)<=tol)
        out[m] = dict(metrics=measurements,passes=native['class_pairs']>=30 and native['class_pair_groups']>=10
                      and native['class_groups']>=20 and min(z['class_groups'] for z in series)>=20
                      and all(z['passes'] for z in measurements.values()))
    return dict(native=native,summary=out,simulations=sims,shared_class_paths=shared)


def decision(views):
    if not all(p['support']['passes'] for x in views.values() for p in x['forecast'].values()):
        return dict(status='UNASSESSABLE_FACTOR_SUPPORT',clock_recovery=False,scaffold_limited=False,joint=[])
    recovery = True
    scaffold = True
    for x in views.values():
        recovery &= all(x['forecast'][k]['comparisons'][m]['mean']>.03 and
                        x['forecast'][k]['comparisons'][m]['low']>1e-10
                        for k in ('FULL','CLASS') for m in ('CLOCK_ONLY-BASE','CLOCK_ONLY-BOTH'))
        novel = x['fresh_components']['NOVEL_CLASS']
        scaffold &= (novel['scaffold']['high']<-1e-10 and novel['clock']['low']>1e-10 and
                     x['forecast']['NOVEL_CLASS']['comparisons']['CLOCK_ONLY-BOTH']['low']>1e-10)
    joint = [m for m in MODELS if all(x['generation']['summary'][m]['passes'] for x in views.values())]
    return dict(status='SCAFFOLD_LIMITED_CLOCK_RECOVERY' if recovery and scaffold else
                'CLOCK_RECOVERY' if recovery else 'SCAFFOLD_LIMITED_NOVEL_CLASS' if scaffold else
                'UNRESOLVED_FACTOR_SWAP',clock_recovery=recovery,scaffold_limited=scaffold,joint=joint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    result = {}
    for i,v in enumerate(prior.prefix.VIEWS):
        rows = whole.project(entries[v],audit,budget)
        fits,training = {},{}
        for fold in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold']!=fold]
            assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==fold})
            eta,detail = whole.fit_eta(build,audit,budget)
            specs = {k:initialize(s) for k,s in whole.word_model(build,audit,True).items()}
            c = whole.fit_class(build,audit,budget)
            fits[fold] = dict(base=specs,eta=eta,stock={r['word'] for r in build},**{'class':c})
            training[str(fold)] = dict(eta=eta,nested=detail,clock=c['clock'],
                                       mass={k:s['class_mass'] for k,s in specs.items()})
        forecasts,components,ledger = score(rows,fits,1717000+100*i,audit,budget)
        gen = generate(rows,fits,1717100+10000*i,budget)
        result[v] = dict(forecast=forecasts,fresh_components=components,training=training,ledger=ledger,generation=gen)
        checkpoint(dict(view=v,words=len(rows),cohorts=156))
    flag = decision(result)
    return dict(outcome=flag['status'],decision=flag,views=result,source_policy_counts=policy)


def qualify():
    rows = [dict(word='aib',role='SECOND',group='A'),dict(word='aiib',role='SECOND',group='B'),
            dict(word='ab',role='SECOND',group='C')]
    spec = initialize(whole.word_model(rows,True,True)['SECOND'])
    for shape in (('a','b'),('p','l')):
        total,mark,r,e,hist,_,_ = shape_terms(spec,shape)
        assert abs((e+mark/(1-r))/total-1)<1e-12
        for k in range(1,10):
            assert isclose(spec['mix']*hist.get(k,0.)+mark*r**(k-1),
                           whole.baseline(spec,shape[0]+'i'*k+shape[1]),rel_tol=1e-12)
        assert all(width_draw(spec,shape,Random(j))>=1 for j in range(20))
    whole.qualify()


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
    assert all(z['forecast']['NOVEL_CLASS']['support']['passes'] and len(z['generation']['shared_class_paths'])==39
               for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['geometric and finite empirical factors recover direct word probabilities',
                'absorbing class mass and complement identity','actual layout loader',
                'full invented paired score and generation audit']))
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

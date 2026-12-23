"""Bound the line-sharing advantage over every recorded whole-line reading."""
from collections import defaultdict
from hashlib import sha256
from itertools import accumulate, product
from math import exp2, fsum, log2
from pathlib import Path
from random import Random
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1911 as held

free,partition,markers = held.free,held.partition,held.markers
base,page,encode = held.base,held.page,held.encode
SOURCE = held.SOURCE
OUT = 'results/E1913'
REG = 'data/metadata/E1913_registration.json'
PROTOCOL = 'experiments/E1913_WHOLE_LINE_SHARING_BOUND_PROTOCOL.md'
CODE = 'tools/E1913.py'
WEIGHTS = 'data/metadata/E1912_closure.json'
MARGIN = .025
GUARD = 1e-9


def soft(log_ratio,weight):
    return held.mixed_log(0.,log_ratio,weight)


def probability(log_ratio,weight):
    log_odds = log2(weight/(1.-weight))+log_ratio
    if log_odds>=0.:
        return 1./(1.+exp2(-log_odds))
    z = exp2(log_odds)
    return z/(1.+z)


def entropy_dual(p,weight):
    values = ((p,weight),(1.-p,1.-weight))
    return fsum(a*log2(a/b) for a,b in values if a)


def rate(chosen,weight):
    n = sum(k for k,_ in chosen)
    logs = [q for _,q in chosen]
    return (fsum(soft(d,weight) for d in logs)-soft(fsum(logs),weight))/n,n


def minimum_residual(options,weight,reference):
    pieces = [tuple((soft(d,weight)-reference*n,d,n) for n,d in row) for row in options]
    switches = {0.,1.}
    for (a,d,_),(b,e,_) in pieces:
        if d!=e:
            t = (a-b)/(d-e)
            if 0.<t<1.:
                switches.add(t)
    candidates = []
    boundaries = sorted(switches)
    for lo,hi in zip(boundaries,boundaries[1:]):
        mid = (lo+hi)*.5
        chosen = [min(row,key=lambda r:r[0]-mid*r[1]) for row in pieces]
        pooled = fsum(r[1] for r in chosen)
        t = min(hi,max(lo,probability(pooled,weight)))
        value = fsum(a-t*d for a,d,_ in chosen)+entropy_dual(t,weight)
        candidates.append((value,chosen))
    objective,choice = min(candidates,key=lambda r:r[0])
    realized,n = rate([(k,d) for _,d,k in choice],weight)
    assert abs((realized-reference)*n-objective)<1e-8
    return objective,realized


def group_floor(options,weight,audit):
    pure = [rate([row[i] for row in options],weight)[0] for i in range(2)]
    if weight in (0.,1.):
        return dict(pure=pure,lower=0.,upper=0.)
    assert 0.<weight<1.
    minimum_words = sum(min(n for n,_ in row) for row in options)
    if audit:
        estimate = min(pure)
        for _ in range(64):
            residual,witness = minimum_residual(options,weight,estimate)
            if abs(residual)/minimum_words<1e-12:
                break
            assert witness<estimate
            estimate = witness
        else:
            raise AssertionError('fractional bound failed to converge')
        lower,upper = estimate-GUARD,witness+GUARD
    else:
        maximum = fsum(max(abs(d) for _,d in row) for row in options)
        lo,hi = -2.*maximum/minimum_words-1.,min(pure)+1.
        for _ in range(49):
            middle = (lo+hi)*.5
            residual,_ = minimum_residual(options,weight,middle)
            if residual<0.:
                hi = middle
            else:
                lo = middle
        lower,upper = lo-GUARD,hi+GUARD
    assert lower<=upper and upper-lower<3.*GUARD
    assert lower<=min(pure)+GUARD
    return dict(pure=pure,lower=lower,upper=upper)


def component_scores(src,rows,common,audit,budget,checkpoint,view):
    scored = {}
    for fold in sorted({r['fold'] for r in src.values()}):
        fits,law = held.fold_member(src,rows,fold,audit)
        fitted_groups = {r['group'] for r in fits.values()}
        index = defaultdict(int)
        n = 0
        for locus,r in src.items():
            if r['fold']!=fold:
                continue
            g = r['group']
            ordinal = index[g]
            index[g] += 1
            if locus not in common:
                continue
            budget()
            assert g not in fitted_groups
            words = r['tokens']
            cuts = tuple(accumulate(map(len,words[:-1])))
            nodes,graphs,source,sink = law.weight_graphs(''.join(words),budget)
            values = {name:held.truth_log(nodes,graph,source,sink,cuts,audit)
                      for name,graph in zip(free.LAWS,graphs,strict=True) if name in held.COMPONENTS}
            scored[locus] = dict(original_group_index=ordinal,words=len(words),**values)
            n += 1
        law.log_symbol.cache_clear()
        del law
        gc.collect()
        checkpoint(dict(view=view,fold=fold,scored=n,training_groups=len(fitted_groups)))
    assert set(scored)==common
    return scored


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,weights):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    names = tuple(entries)
    assert names==('ZL_EVA','IT_EVA')
    zl,it = (entries[name] for name in names)
    common = zl.keys()&it.keys()
    scored = {name:component_scores(src,markers.spelling.project(src,audit,budget),common,
                                     audit,budget,checkpoint,name)
              for name,src in entries.items()}
    groups = defaultdict(list)
    geometry = {}
    for l in sorted(common):
        a,b = zl[l],it[l]
        assert (a['page'],a['group'],a['fold'])==(b['page'],b['group'],b['fold'])
        group,fold = a['group'],a['fold']
        assert geometry.setdefault(group,fold)==fold
        groups[group].append(dict(locus=l,fold=fold,page=a['page'],
            reference={name:scored[name][l] for name in names},
            identical_words=a['tokens']==b['tokens'],
            identical_stream=''.join(a['tokens'])==''.join(b['tokens'])))
    ledger = {}
    for g,z in sorted(groups.items()):
        budget()
        weight = weights[str(geometry[g])]
        options = []
        for r in z:
            scored_readings = []
            for name in names:
                ref = r['reference'][name]
                scored_readings.append((ref['words'],ref['words']*(ref['BEFORE']-ref['SPELL'])))
            options.append(scored_readings)
        ledger[g] = group_floor(options,weight,audit) | dict(records=z,weight=weight)
    support = len(common)>=300 and len(groups)>=30
    comparisons = {}
    if len(ledger)>=2:
        for i,k in enumerate(('lower','upper','ZL','IT','whole_group_choice')):
            if k in ('lower','upper'):
                numbers = {g:r[k] for g,r in ledger.items()}
            elif k=='whole_group_choice':
                numbers = {g:min(r['pure']) for g,r in ledger.items()}
            else:
                numbers = {g:r['pure'][0 if k=='ZL' else 1] for g,r in ledger.items()}
            comparisons[k] = partition.effects.effect(numbers,1913000+i,audit)[0]
    stable = (support and min(comparisons['lower']['mean'],comparisons['lower']['deletion'][0])>MARGIN
              and comparisons['lower']['range'][0]>0.)
    outcome = 'ROBUST_LINE_ADVANTAGE' if stable else 'OPEN' if support else 'UNASSESSABLE'
    return dict(outcome='WHOLE_LINE_SHARING_'+outcome,ledger=ledger,support=support,comparisons=comparisons,
        total=dict(common=len(common),groups=len(groups),identical_words=sum(r['identical_words'] for z in groups.values() for r in z),
                   identical_stream=sum(r['identical_stream'] for z in groups.values() for r in z),
                   unmatched={name:len(src)-len(common) for name,src in entries.items()}),
        source_policy_counts=policy)


def qualify():
    held.qualify()
    rng = Random(1913053)
    for _ in range(230):
        n = rng.randrange(2,9)
        weight = rng.uniform(.02,.98)
        rows = [[(rng.randrange(3,25),rng.uniform(-50.,50.)) for _ in range(2)] for _ in range(n)]
        exact = min(rate(x,weight)[0] for x in product(*rows))
        for audit in (False,True):
            z = group_floor(rows,weight,audit)
            assert z['lower']<=exact<=z['upper']
    same = [[(3,1.),(3,1.)],[(3,-2.),(3,-2.)]]
    assert group_floor(same,0.,False)['lower']==0.
    assert group_floor(same,1.,True)['upper']==0.
    for audit in (False,True):
        z = group_floor(same,.5,audit)
        assert z['lower']<=rate([r[0] for r in same],.5)[0]<=z['upper']


def run_once(path,digest,split,folds,out,audit,freeze,weights,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,weights)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        weights = {str(i):.23+.11*i for i in range(5)}
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,weights,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result['support'] and result['total']['common']>=600
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['230 exhaustive whole-line combinations','endpoint and tied-reading controls',
                'bisection and fractional witness enclosure','both full-size invented phases']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    weights = {k:v['before_probability'] for k,v in base.load(WEIGHTS)['learned_weights'].items()}
    assert set(weights)=={str(i) for i in range(5)} and all(0.<=w<=1. for w in weights.values())
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze,weights)))


if __name__=='__main__':
    main()

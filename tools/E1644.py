"""Find exact joint i and ii expectation regions over fitted width menus."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from heapq import merge
from itertools import groupby, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1643 as previous

prior = previous.prior
base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.working_set, prior.finalize
SOURCE = prior.SOURCE
OUT = 'results/E1644'
REG = 'data/metadata/E1644_registration.json'
PROTOCOL = 'experiments/E1644_FREE_WIDTH_CHOICE_PROTOCOL.md'


def chain(points,upper,audit):
    best = {}
    extreme = max if upper else min
    for x,y in points:
        best[x] = extreme(y,best.get(x,y))
    out = []
    for c in sorted(best.items()):
        while len(out)>1:
            a,b = out[-2:]
            if audit:
                turn = (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
            else:
                turn = (c[1]-b[1])/(c[0]-b[0])-(b[1]-a[1])/(b[0]-a[0])
            if turn<0 if upper else turn>0:
                break
            out.pop()
        out.append(c)
    return out


def edges(chain,weight,upper):
    for a,b in zip(chain,chain[1:]):
        dx,dy = b[0]-a[0],b[1]-a[1]
        slope = dy/dx
        yield (-slope if upper else slope),weight*dx,weight*dy


def combine(chains,weights,upper,audit):
    active = [(chains[k],w) for k,w in weights.items() if w]
    x = sum(w*p[0][0] for p,w in active)
    y = sum(w*p[0][1] for p,w in active)
    rows = [edges(p,w,upper) for p,w in active]
    if audit:
        sequence = merge(*rows,key=lambda e:e[0])
    else:
        sequence = sorted((e for row in rows for e in row),key=lambda e:e[0])
    out = [(x,y)]
    for _,es in groupby(sequence,key=lambda e:e[0]):
        for _,dx,dy in es:
            x,y = x+dx,y+dy
        out.append((x,y))
    return out


def at(path,x):
    assert path[0][0]<=x<=path[-1][0]
    j = bisect_right(path,x,key=lambda p:p[0])
    if j==len(path):
        return path[-1][1]
    a,b = path[j-1],path[j]
    return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])


def box(lower,upper,target,radius):
    assert lower[0][0]==upper[0][0] and lower[-1][0]==upper[-1][0]
    x,y = target
    xmin,xmax = lower[0][0],lower[-1][0]
    left,right = max(xmin,x-radius),min(xmax,x+radius)
    if left>right:
        label = 'I_TOO_HIGH' if x-radius>xmax else 'I_TOO_LOW'
        gap = x-radius-xmax if label=='I_TOO_HIGH' else xmin-x-radius
        return dict(decision=label,margin_exact=str(gap),y_range=None)
    lo = min(at(lower,left),at(lower,right),*(b for a,b in lower if left<a<right))
    hi = max(at(upper,left),at(upper,right),*(b for a,b in upper if left<a<right))
    assert lo<=hi
    if y-radius>hi:
        label,gap = 'II_TOO_HIGH',y-radius-hi
    elif y+radius<lo:
        label,gap = 'II_TOO_LOW',lo-y-radius
    else:
        label,gap = 'INTERSECTS',Fraction()
    return dict(decision=label,margin_exact=str(gap),x_range=list(map(str,(left,right))),y_range=list(map(str,(lo,hi))))


def menus(plans,conditional,audit,budget):
    cache,by_shape,out = {},{},{}
    for k,(counts,_,terms) in sorted(plans.items()):
        budget()
        m = []
        for width,shapes,_ in terms:
            key = k[0],tuple(shapes)
            if key not in by_shape:
                by_shape[key] = previous.widths_mass(shapes,k[0],conditional,cache,audit)
            first,second = by_shape[key][:2]
            assert first[0]==first[2]
            m.append((width,counts[width],first[0],second[0],second[2]))
        out[k] = m
    return out


def rows_by_group(rows,audit,budget):
    groups = {}
    cache = {}
    for r in rows:
        budget()
        g = groups.setdefault(r['group'],dict(words=0,obs=[0,0],slots=Counter()))
        g['words'] += 1
        w = r['word']
        if w not in cache:
            cache[w] = previous.observed(w,audit)[:2]
        n,m = cache[w]
        g['obs'][0] += n
        g['obs'][1] += m
        g['slots'][prior.key(r)] += 1
    return dict(sorted(groups.items()))


def frame(groups,lower,upper,old,audit):
    weights = Counter()
    target = [Fraction(),Fraction()]
    count = len(groups)
    for d in groups.values():
        scale = Fraction(1000,d['words']*count)
        for k,n in d['slots'].items():
            weights[k] += scale*n
        for i,n in enumerate(d['obs']):
            target[i] += scale*n
    assert sum(weights.values())==1000
    low = combine(lower,weights,False,audit)
    high = combine(upper,weights,True,audit)
    fixed = [sum(weights[k]*v[i] for k,v in old.items()) for i in (0,1)]
    p = dict(target_exact=list(map(str,target)),x_extent=list(map(str,(low[0][0],low[-1][0]))),
             point=box(low,high,target,0),box5=box(low,high,target,5),
             fixed_prior_i_and_ii_upper=list(map(str,fixed)))
    return p,low,high


def analyze(rows,plans,conditional,audit,budget):
    menu = menus(plans,conditional,audit,budget)
    lower,upper,old = {},{},{}
    for k,parts in menu.items():
        lower[k] = chain([(x,l) for _,_,x,l,_ in parts],False,audit)
        upper[k] = chain([(x,h) for _,_,x,_,h in parts],True,audit)
        n = sum(c for _,c,*_ in parts)
        old[k] = [sum(c*r[i] for _,c,*r in parts)/n for i in (0,2)]
    groups = rows_by_group(rows,audit,budget)
    report,lo,hi = frame(groups,lower,upper,old,audit)
    omitted = {}
    for name in groups:
        budget()
        omitted[name],_,_ = frame({g:r for g,r in groups.items() if g!=name},lower,upper,old,audit)
    packed = lambda p:[list(map(str,r)) for r in p]
    return dict(full=report,leave_one_group_out=omitted,lower_chain=packed(lo),upper_chain=packed(hi),
                menus=[[k,[[width,c,*map(str,p)] for width,c,*p in d]] for k,d in menu.items()],
                groups={g:dict(words=d['words'],observed=d['obs'],
                               slots=[[k,n] for k,n in sorted(d['slots'].items())]) for g,d in groups.items()})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(200,20)):
    entries,policy = prior.prior.prior.read_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v,records in entries.items():
        rows,_,identities = prior.prior.project(records,audit,budget)
        plans,conditional,known,training = prior.prepare(rows,budget)
        rows,gates = prior.support(rows,plans,known,(limits,(1,1)))
        views[v] = dict(identities=identities,support=gates['ALL'],training=training)
        prepared[v] = rows,plans,conditional
    checkpoint(dict(stage='FREE_WIDTH_SUPPORT',support={v:d['support'] for v,d in views.items()}))
    if not all(d['support']['passes'] for d in views.values()):
        return dict(outcome='UNASSESSABLE_FREE_WIDTH_SUPPORT',views=views,source_policy_counts=policy)
    for v,(rows,plans,conditional) in prepared.items():
        result = analyze(rows,plans,conditional,audit,budget)
        views[v].update(result)
        checkpoint(dict(stage='FREE_WIDTH_VIEW_COMPLETE',view=v,box5=result['full']['box5']))
    assessments = [v['full'] for v in views.values()]+[r for v in views.values() for r in v['leave_one_group_out'].values()]
    labels = {r['box5']['decision'] for r in assessments}
    if len(labels)==1 and 'INTERSECTS' not in labels:
        outcome = 'FREE_WIDTH_REGION_EXCLUDED_'+next(iter(labels))
    elif all(v['full']['point']['decision']=='INTERSECTS' for v in views.values()):
        outcome = 'BOTH_POINTS_FEASIBLE_WITH_FREE_WIDTHS'
    else:
        outcome = 'NO_ROBUST_FREE_WIDTH_REGION_DECISION'
    return dict(outcome=outcome,views=views,source_policy_counts=policy)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        a = [(0,0),(0,1),(2,3),(2,0),(1,2)]
        b = [(0,0),(1,0),(3,4),(3,3)]
        c = [(1,2),(1,3),(3,3),(3,2)]
        parts = [list(map(lambda q:tuple(map(Fraction,q)),p)) for p in (a,b,c)]
        w = dict(enumerate((Fraction(1,4),Fraction(1,2),Fraction(1,4))))
        truth = [(sum(w[j]*p[j][0] for j in w),sum(w[j]*p[j][1] for j in w)) for p in product(*parts)]
        for audit in (False,True):
            for upper in (False,True):
                chains = {j:chain(p,upper,audit) for j,p in enumerate(parts)}
                assert combine(chains,w,upper,audit)==chain(truth,upper,audit)
        p = [tuple(map(Fraction,x)) for x in ((0,0),(2,2))]
        assert box(p,p,(2,2),0)['decision']=='INTERSECTS'
        assert box(p,p,(0,2),0)['decision']=='II_TOO_HIGH'
        assert box(p,p,(2,0),0)['decision']=='II_TOO_LOW'
        assert box(p,p,(3,0),0)['decision']=='I_TOO_HIGH'
        assert box(p,p,(-1,0),0)['decision']=='I_TOO_LOW'
        assert box(p,p,(0,2),1)['decision']=='INTERSECTS'
        raw,split,folds = prior.prior.prior.fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1))
            assert all(v['support']['passes'] and len(v['leave_one_group_out'])>=2 for v in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,20))
        assert refused['outcome']=='UNASSESSABLE_FREE_WIDTH_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,exact_cartesian_vertex_sums=True,
                      strict_and_closed_box_cases=True,coordinatewise_not_joint=True,
                      independent_chain_and_slope_merge=True,leave_one_group_out=True,
                      gzip_json_lines=True,support_refusal=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1644.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()

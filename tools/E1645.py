"""Enclose the width-law variation required by the exact i/ii targets."""

from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1644 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.working_set, prior.finalize
OUT = 'results/E1645'
REG = 'data/metadata/E1645_registration.json'
PROTOCOL = 'experiments/E1645_WIDTH_DEPARTURE_PROTOCOL.md'
SOURCE_SHA = 'ec1fbe10d4fa678a2c0f62012d0219e8a3966c73d85649c886c32fc0fd81ba4a'
SOURCES = dict(producer='results/E1644/producer.json.gz',auditor='results/E1644/auditor_candidate.json.gz')
AXIS = ((1,0),(-1,0))
MAX_MOVEMENT = Fraction(1,20)


def dot(v,p):
    return v[0]*p[0]+v[1]*p[1]


def normalize(v):
    n = sum(abs(x) for x in v)
    return tuple(Fraction(x)/n for x in v)


def directions(low,high):
    normals = set(AXIS)
    for path,sign in ((low,-1),(high,1)):
        for a,b in zip(path,path[1:]):
            normals.add(normalize((sign*(a[1]-b[1]),sign*(b[0]-a[0]))))
    all_normals = set(normals)
    all_normals.update(normalize((a,b)) for a,b in product(range(-3,4),repeat=2) if a or b)
    return sorted(normals),sorted(all_normals)


def reconstruct(view):
    low,high = ([tuple(map(Fraction,r)) for r in view[k]] for k in ('lower_chain','upper_chain'))
    groups = {g:dict(words=d['words'],obs=d['observed'],slots={tuple(k):n for k,n in d['slots']})
              for g,d in view['groups'].items()}
    menus = {tuple(k):[(tuple(w),n,*map(Fraction,p)) for w,n,*p in records] for k,records in view['menus']}
    for d in groups.values():
        assert d['words']>0 and sum(d['slots'].values())==d['words'] and set(d['slots'])<=menus.keys()
    for k,rows in menus.items():
        assert len({w for w,*_ in rows})==len(rows)
        assert all(n>0 and sum(w)==k[-1] and 0<=l<=h<=x for w,n,x,l,h in rows)
    return groups,menus,low,high


def weights(groups):
    target = [Fraction(),Fraction()]
    result = Counter()
    for d in groups.values():
        w = Fraction(1000,len(groups)*d['words'])
        for i,n in enumerate(d['obs']):
            target[i] += w*n
        for k,n in d['slots'].items():
            result[k] += w*n
    assert sum(result.values())==1000
    return target,dict(sorted(result.items()))


def transfer(menus,slots,v,audit):
    old = [Fraction(),Fraction()]
    free_support = Fraction()
    moves = []
    for k,weight in slots.items():
        rows = menus[k]
        n = sum(p[1] for p in rows)
        points = [(x,h if v[1]>=0 else l) for _,_,x,l,h in rows]
        scores = [dot(v,p) for p in points]
        j = max(range(len(rows)),key=lambda i:(scores[i],points[i],rows[i][0]))
        dest = points[j]
        free_support += weight*scores[j]
        for p,s,row in zip(points,scores,rows,strict=True):
            mass = weight*Fraction(row[1],n)
            old[0] += mass*p[0]
            old[1] += mass*p[1]
            gain = scores[j]-s
            if gain:
                delta = dest[0]-p[0],dest[1]-p[1]
                assert dot(v,delta)==gain
                moves.append((gain,k,row[0],mass,delta))
    if audit:
        moves.sort(key=lambda x:(x[0],x[1],x[2]),reverse=True)
    else:
        moves = sorted(moves,key=lambda x:(-x[0],x[1],x[2]))
    assert dot(v,old)+sum(g*mass for g,_,_,mass,_ in moves)==free_support
    return old,free_support,moves


def directional_lower(plan,v,target,radius):
    old,_,moves = plan
    gap = max(0,dot(v,target)-radius-dot(v,old))
    cost = Fraction()
    for gain,_,_,amount,_ in moves:
        take = min(amount,gap/gain)
        cost += take
        gap -= take*gain
        if not gap:
            break
    assert gap==0, 'TARGET_OUTSIDE_DECLARED_FREE_REGION'
    return cost/1000


def attainable(plan,cap):
    old,_,moves = plan
    remaining = 1000*cap
    x,y = old
    for _,_,_,amount,(dx,dy) in moves:
        take = min(remaining,amount)
        x += take*dx
        y += take*dy
        remaining -= take
        if not remaining:
            break
    return x,y


def packed(point):
    return list(map(str,point))


def mixed_region(t,lo,hi,x,y0,y1):
    return ([(t*a+(1-t)*x,t*b+(1-t)*y0) for a,b in lo],
            [(t*a+(1-t)*x,t*b+(1-t)*y1) for a,b in hi])


def evaluate_view(d,audit,budget):
    groups,menus,low,high = reconstruct(d)
    target,slots = weights(groups)
    assert packed(target)==d['full']['target_exact']
    assert prior.box(low,high,target,0)==d['full']['point'] and d['full']['point']['decision']=='INTERSECTS'
    facets,vs = directions(low,high)
    # The optimizer uses a common lexicographic tie convention for feasible points.
    plans = {}
    for v in vs:
        budget()
        old,high_v,moves = transfer(menus,slots,v,audit)
        assert high_v==max(dot(v,p) for p in (*low,*high))
        moves = sorted(moves,key=lambda x:(-x[0],x[1],x[2]))
        plans[v] = old,high_v,moves
    i_fixed,ii_lo = plans[(0,-1)][0]
    x,ii_hi = plans[(0,1)][0]
    assert x==i_fixed and packed((x,ii_hi))==d['full']['fixed_prior_i_and_ii_upper']
    point = {v:directional_lower(p,v,target,0) for v,p in plans.items()}
    box = {v:directional_lower(p,v,target,5) for v,p in plans.items()}
    floor = max(point.values())
    near = max(box.values())
    box_normal = min(v for v,q in box.items() if q==near)
    start = Fraction()
    for v in facets:
        old,h,_ = plans[v]
        origin = dot(v,old)
        if h>origin:
            start = max(start,(dot(v,target)-origin)/(h-origin))
        else:
            assert dot(v,target)<=origin
    assert 0<=floor<=start<=1
    assert prior.box(*mixed_region(start,low,high,x,ii_lo,ii_hi),target,0)['decision']=='INTERSECTS'
    exact_upper,search_lower = start,floor
    attempts = []
    for _ in range(6):
        budget()
        cap = (exact_upper+search_lower)/2
        points = [attainable(plans[v],cap) for v in vs]
        lo = prior.chain(points,False,audit)
        hi = prior.chain(points,True,audit)
        allowed = prior.box(lo,hi,target,0)['decision']=='INTERSECTS'
        attempts.append(dict(cap_exact=str(cap),feasible=allowed,vertices=[packed(p) for p in points]))
        if allowed:
            exact_upper = cap
        else:
            search_lower = cap
    loo = {}
    for g in groups:
        budget()
        t,w = weights({k:d for k,d in groups.items() if k!=g})
        p = transfer(menus,w,box_normal,audit)
        loo[g] = str(directional_lower(p,box_normal,t,5))
    assert near<=floor<=exact_upper
    return dict(target=packed(target),lower_exact=str(floor),upper_exact=str(exact_upper),
                radius5_lower_exact=str(near),box_direction=packed(box_normal),initial_upper_exact=str(start),
                directions=[dict(normal=packed(v),point_lower=str(point[v]),radius5_lower=str(box[v])) for v in vs],
                leave_one_group_out_box_lower=loo,steps=attempts,
                fixed_prior_i_and_ii_bounds=packed((i_fixed,ii_lo,ii_hi)))


def evaluate(value,audit,budget,checkpoint):
    assert value['outcome']=='BOTH_POINTS_FEASIBLE_WITH_FREE_WIDTHS'
    assert set(value['views'])==set(edits.VIEWS)
    views = {}
    for v in edits.VIEWS:
        d = value['views'][v]
        assert d['support']['passes']
        r = evaluate_view(d,audit,budget)
        views[v] = r
        checkpoint(dict(stage='WIDTH_DEPARTURE_VIEW',view=v,lower=r['lower_exact'],upper=r['upper_exact']))
    substantial = all(Fraction(r['radius5_lower_exact'])>MAX_MOVEMENT and
                      all(Fraction(q)>MAX_MOVEMENT for q in r['leave_one_group_out_box_lower'].values()) for r in views.values())
    modest = all(Fraction(r['upper_exact'])<=MAX_MOVEMENT for r in views.values())
    outcome = ('SUBSTANTIAL_WIDTH_CHANGE_NECESSARY' if substantial else
               'MODEST_WIDTH_CHANGE_FEASIBLE' if modest else 'WIDTH_CHANGE_BRACKET_ONLY')
    return dict(outcome=outcome,views=views)


def invented():
    k = (0,'BODY',2)
    menus = {k:[((1,1),9,Fraction(1,10),Fraction(),Fraction()),
                ((2,),1,Fraction(1,2),Fraction(1,5),Fraction(1,3))]}
    groups = {f'invented-{j}':dict(words=100,obs=[20,6],slots={k:100}) for j in range(2)}
    lower = {k:[(x,l) for _,_,x,l,_ in menus[k]]}
    upper = {k:[(x,h) for _,_,x,_,h in menus[k]]}
    a,b = menus[k]
    old = {k:[(9*a[2]+b[2])/10,(9*a[4]+b[4])/10]}
    full,lo,hi = prior.frame(groups,lower,upper,old,False)
    d = dict(full=full,lower_chain=[packed(p) for p in lo],upper_chain=[packed(p) for p in hi],
             menus=[[list(k),[[list(w),n,*packed((x,l,h))] for w,n,x,l,h in menus[k]]]],
             groups={g:dict(words=d['words'],observed=d['obs'],slots=[[list(k),100]]) for g,d in groups.items()},
             support=dict(passes=True))
    return dict(outcome='BOTH_POINTS_FEASIBLE_WITH_FREE_WIDTHS',views={v:d for v in edits.VIEWS})


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        fixture = invented()
        path = folder+'/invented.json.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(encode(fixture),mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            x = json.loads(edits.archive.read_once(path,base.sha(path),cap=16*1024**2))
            r = evaluate(x,audit,noop,noop)
            assert r['outcome']=='SUBSTANTIAL_WIDTH_CHANGE_NECESSARY'
            for d in r['views'].values():
                assert Fraction(d['lower_exact'])==Fraction(3,20)
                assert Fraction(d['lower_exact'])<=Fraction(d['upper_exact'])<=Fraction(1,6)
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        plan = ([0,0],3,[(2,(),(),Fraction(1),(2,0)),(1,(),(),Fraction(1),(1,0))])
        for n in range(7):
            target = Fraction(n,2)
            costs = [(a+b)/4 for a,b in product(range(5),repeat=2) if Fraction(2*a+b,4)>=target]
            assert directional_lower(plan,(1,0),(target,0),0)<=Fraction(min(costs))/1000
        assert directional_lower(plan,(1,0),(Fraction(5,2),0),0)==Fraction(3,2000)
        assert attainable(plan,Fraction(3,2000))==(Fraction(5,2),0)
        checks = dict(status='PASS',source_payload_reads=0,exact_fractional_and_grid_controls=True,
                      exact_joint_width_bracket=True,box_direction_and_group_deletion=True,
                      inner_hull_and_bound_verification=True,phase_archive_and_complete_candidate=True,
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
    assert reg['sources']==SOURCES and reg['source_sha256']==SOURCE_SHA
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1645.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    path = SOURCES[phase]
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=path,role='DERIVED_TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak<512*1024**2, 'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=path,sha256=SOURCE_SHA))
            consumed.append(path)
            raw = json.loads(edits.archive.read_once(path,SOURCE_SHA,cap=16*1024**2))
            result = evaluate(raw,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()

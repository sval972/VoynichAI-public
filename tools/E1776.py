"""Certify cross-line disjoint exact and edit coupling capacity."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1775 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound,learned,relaxed = prior.matched,prior.aligned_scope,prior.bound,prior.learned,prior.relaxed
construct = learned.constructive
SOURCE = prior.SOURCE
OUT = 'results/E1776'
REG = 'data/metadata/E1776_registration.json'
PROTOCOL = 'experiments/E1776_MARGINAL_PRESERVING_EDIT_LINK_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1776.py'
PAIR_MARGIN,EDIT_MARGIN,GUARD = prior.PAIR_MARGIN,prior.EDIT_MARGIN,prior.GUARD


def reachable(network, source):
    depth,queue = {source:0},deque([source])
    while queue:
        i = queue.popleft()
        for j,_,c in network[i]:
            if c and j not in depth:
                depth[j] = depth[i]+1
                queue.append(j)
    return depth


def edit_transport(weights, edges, audit):
    """Return exact edit mass and a sparse primal and cut certificate."""
    words = sorted(w for w in weights if weights[w])
    index = {w:i for i,w in enumerate(words)}
    n,total = len(words),sum(weights.values())
    assert n and total>0 and all(x>=0 for x in weights.values())
    source,sink = 2*n,2*n+1
    network = [[] for _ in range(2*n+2)]
    def add(i,j,c):
        arc = [j,len(network[j]),c]
        network[j].append([i,len(network[i]),0])
        network[i].append(arc)
        return arc
    for w,i in index.items():
        add(source,i,weights[w])
        add(n+i,sink,weights[w])
    arcs = {}
    for a,b in sorted(edges):
        if a in index and b in index:
            arcs[a,b] = add(index[a],n+index[b],total+1)
            arcs[b,a] = add(index[b],n+index[a],total+1)
    sent = 0
    depth = reachable(network,source)
    while sink in depth:
        current = [0]*len(network)
        def augment(i,lim):
            if i==sink:
                return lim
            while current[i]<len(network[i]):
                arc = network[i][current[i]]
                j,rev,c = arc
                if c and depth.get(j)==depth[i]+1:
                    flow = augment(j,min(lim,c))
                    if flow:
                        arc[2] -= flow
                        network[j][rev][2] += flow
                        return flow
                current[i] += 1
            return 0
        while flow := augment(source,total):
            sent += flow
        depth = reachable(network,source)
    flow = {k:total+1-arc[2] for k,arc in arcs.items() if arc[2]!=total+1}
    cut_left = [w for w,i in index.items() if i in depth]
    cut_right = [w for w,i in index.items() if n+i in depth]
    left,right = set(cut_left),set(cut_right)
    assert not any(a in left and b not in right for a,b in arcs)
    cut = sum(weights[w] for w in words if w not in left)+sum(weights[w] for w in right)
    assert cut==sent==sum(flow.values())
    source_mass,target_mass = Counter(),Counter()
    for (a,b),x in flow.items():
        assert x>0 and a!=b and tuple(sorted((a,b))) in edges
        source_mass[a] += x
        target_mass[b] += x
    assert all(source_mass[w]<=weights[w] and target_mass[w]<=weights[w] for w in words)
    residual = {w:2*weights[w]-source_mass[w]-target_mass[w] for w in words}
    assert all(x>=0 for x in residual.values()) and sum(residual.values())+2*sent==2*total
    if audit:
        for w in words:
            assert residual[w]+sum(x for (a,b),x in flow.items() if w in (a,b))==2*weights[w]
    identity = {w:edits.word_hash(w) for w in words}
    certificate = dict(total=total,mass=sent,
        weights=[[identity[w],weights[w]] for w in words],
        flow=[[identity[a],identity[b],x] for (a,b),x in sorted(flow.items())],
        cut_left=[identity[w] for w in cut_left],cut_right=[identity[w] for w in cut_right],
        rounded_zero_count=len(weights)-n)
    return F(sent,total),certificate


def law_data(law, edges, audit):
    weights = {w:round(p*relaxed.SCALE) for w,p in law.items()}
    total = sum(weights.values())
    p2 = F(sum(x*x for x in weights.values()),total**2)
    near = F(sum(2*weights.get(a,0)*weights.get(b,0) for a,b in edges),total**2)
    cap,receipt = edit_transport(weights,edges,audit)
    assert 0<=near<=cap and 0<=p2<=1-near
    return (p2,near,cap),receipt


def project(rows,sites,stock,law,graphs,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,k,w = (r[x] for x in ('page','group','locus','fold','word'))
        assert identity.setdefault(p,(g,k))==(g,k)
        if (l,r['i']) in sites and w in stock[k]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    result = defaultdict(dict)
    for p,lines in sorted(pages.items()):
        budget()
        g,k = identity[p]
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            rs = [(l,z[c]) for l,z in sorted(lines.items()) if c in z]
            count = prior.exact_edit_counts([z for _,z in rs],graphs[k],audit)
            if count[0]:
                sizes = tuple(r.total() for _,r in rs)
                _,selected = construct.choose_slots(sizes,count[3],False,True)
                result[g][(p,*c)] = dict(count=count,moments=law[k][c],fold=k,
                    recipe=[[l,s,j] for (l,_),s,j in zip(rs,sizes,selected,strict=True)])
    return dict(sorted(result.items()))


def group_data(groups):
    result = {}
    for g,rs in groups.items():
        n,h,e = [sum(r['count'][i] for r in rs.values()) for i in range(3)]
        result[g] = dict(counts=[n,h,e],observed=[F(h,n),F(e,n)],
                         baseline=[sum(r['count'][0]*r['moments'][i] for r in rs.values())/n for i in (0,1)])
    return result


def vertices(groups, outer):
    n = len(groups)
    data = {}
    for rs in groups:
        den = sum(r['count'][0] for r in rs.values())*n
        for key,r in rs.items():
            p,e,m = r['moments']
            w = F(r['count'][3],den)
            assert key not in data
            q = [(F(0),F(0),'EMPTY'),(w*(1-p),-w*e,'COPY'),
                 (w*(1-m-p),w*(m-e),'MAX_EDIT')]
            if outer:
                q += [(-w*p,-w*e,'OUTER_ZERO'),(-w*p,w*(m-e),'OUTER_EDIT')]
            data[key] = q
    return data


def boundary(points,maximum):
    sign = -1 if maximum else 1
    by_x = {}
    for x,y,k in points:
        candidate = sign*y,k
        by_x[x] = min(candidate,by_x.get(x,candidate))
    hull = []
    for x,(y,k) in sorted(by_x.items()):
        while len(hull)>=2:
            a,b = hull[-2:]
            if (b[1]-a[1])*(x-b[0])<(y-b[1])*(b[0]-a[0]):
                break
            hull.pop()
        hull.append((x,y,k))
    return hull


def extreme(cells, exact_low, exact_high, maximum, audit, witness):
    sign = -1 if maximum else 1
    hulls = {k:boundary(points,maximum) for k,points in cells.items()}
    x0 = sum(h[0][0] for h in hulls.values())
    y0 = sum(h[0][1] for h in hulls.values())
    x1 = sum(h[-1][0] for h in hulls.values())
    left,right = max(F(0),exact_low-x0),min(x1-x0,exact_high-x0)
    if left>right:
        return None
    segments = []
    for k,h in hulls.items():
        for j,(a,b) in enumerate(zip(h,h[1:])):
            width = b[0]-a[0]
            slope = (b[1]-a[1])/width
            segments.append((slope,k,j,width))
    best = sum(w for m,_,_,w in segments if m<0)
    target = min(right,max(left,best))
    optimum = relaxed.optimize([(w,m*w,1) for m,_,_,w in segments],target,False,audit)
    y = sign*(y0+optimum)
    result = dict(exact=x0+target,edit=y)
    if not witness:
        return result
    selected = {k:h[0][0] for k,h in hulls.items()}
    remaining = target
    for _,k,_,w in sorted(segments):
        step = min(w,remaining)
        remaining -= step
        selected[k] += step
        if not remaining:
            break
    assert not remaining
    total_x,total_y = F(0),F(0)
    recipe = []
    for k,x in sorted(selected.items()):
        h = hulls[k]
        if len(h)==1:
            a=b=h[0]
        else:
            a,b = next((a,b) for a,b in zip(h,h[1:]) if a[0]<=x<=b[0])
        q = (x-a[0])/(b[0]-a[0]) if b[0]!=a[0] else F(0)
        total_x += (1-q)*a[0]+q*b[0]
        total_y += sign*((1-q)*a[1]+q*b[1])
        recipe.append([list(k),a[2],b[2],str(q)])
    assert total_x==result['exact'] and total_y==result['edit']
    return result | dict(recipe=recipe)


def band(cells, observed, baseline, audit, guard, witness):
    ep,ne = observed
    p0,e0 = baseline
    low = ep-p0-PAIR_MARGIN-guard
    high = ep-p0+PAIR_MARGIN+guard
    a,b = [extreme(cells,low,high,m,audit,witness) for m in (False,True)]
    if a is None or b is None:
        assert a is None and b is None
        return dict(status='EXACT_UNMATCHABLE')
    lo,hi = e0+a['edit'],e0+b['edit']
    assert lo<=hi
    gap = max(lo-ne,ne-hi)
    status = 'OPEN' if gap<=EDIT_MARGIN+guard else 'EXCESS' if ne>hi else 'DEFICIT'
    result = dict(status=status,edit_range=list(map(str,(lo,hi))),gap=str(gap))
    if status=='OPEN' and witness:
        goal = min(hi,max(lo,ne))
        mix = (goal-lo)/(hi-lo) if hi!=lo else F(0)
        pair = p0+(1-mix)*a['exact']+mix*b['exact']
        assert abs(pair-ep)<=PAIR_MARGIN and abs(goal-ne)<=EDIT_MARGIN
        result['witness'] = dict(exact=str(pair),edit=str(goal),upper_fraction=str(mix),
                                 lower_recipe=a['recipe'],upper_recipe=b['recipe'])
    return result


def panel(group_rows, geometry, audit, guard, witness):
    n = len(group_rows)
    obs = [sum(r['observed'][i] for r in group_rows)/n for i in (0,1)]
    baseline = [sum(r['baseline'][i] for r in group_rows)/n for i in (0,1)]
    cons = band(vertices(geometry,False),obs,baseline,audit,guard,witness)
    outer = band(vertices(geometry,True),obs,baseline,audit,guard,False)
    if 'edit_range' in cons:
        a,b = list(map(F,cons['edit_range']))
        x,y = list(map(F,outer['edit_range']))
        assert x<=a<=b<=y
    return dict(constructive=cons,outer=outer,observed=list(map(str,obs)),baseline=list(map(str,baseline)))


def decision(views):
    if not all(v['support'] for v in views.values()):
        return 'UNASSESSABLE'
    panels = [r for v in views.values() for r in v['panels'].values()]
    if not all(r['stable'] for r in panels):
        return 'UNRESOLVED'
    if all(r['constructive']['status']=='OPEN' for r in panels):
        return 'EXACT_EDIT_LINKS_CONSTRUCTIBLE'
    statuses = {r['outer']['status'] for r in panels}
    if len(statuses)==1:
        return {'EXCESS':'ROBUST_DISJOINT_LINK_EDIT_EXCESS',
                'DEFICIT':'ROBUST_DISJOINT_LINK_EDIT_DEFICIT',
                'EXACT_UNMATCHABLE':'ROBUST_EXACT_CAPACITY_FAILURE',
                'OPEN':'UNRESOLVED'}[statuses.pop()]
    return 'UNRESOLVED'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fits,training = {},{}
    for v,rs in rows.items():
        fits[v],training[v] = {},{}
        for k in sorted({r['fold'] for r in rs}):
            budget()
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in rs if r['fold']==k}&{r['group'] for r in build})
            fits[v][k],training[v][str(k)] = matched.prior.fit(build,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    graphs = {k:edits.model.edges({w:w for w in s},audit,budget) for k,s in stock.items()}
    adjacency = {k:prior.neighbors(z) for k,z in graphs.items()}
    views,signatures = {},[]
    for v,rs in rows.items():
        laws,certificates = {},{}
        for k,f in fits[v].items():
            laws[k],certificates[str(k)] = {},{}
            for c,p in learned.marginal(f,stock[k],audit).items():
                budget()
                laws[k][c],certificates[str(k)][str(c)] = law_data(p,graphs[k],audit)
            checkpoint(dict(view=v,fold=k,transport_certificates=len(laws[k])))
        groups = project(rs,sites[v],stock,laws,adjacency,audit,budget)
        signatures.append({g:{k:r['count'] for k,r in rs.items()} for g,rs in groups.items()})
        data = group_data(groups)
        n,h,e = [sum(r['counts'][j] for r in data.values()) for j in range(3)]
        support = len(data)>=20 and n>=10000 and h>=100 and e>=100
        panels = {}
        if support:
            for omit in (None,*data):
                budget()
                subset = [r for g,r in data.items() if g!=omit]
                geometry = [r for g,r in groups.items() if g!=omit]
                a,b,c = [panel(subset,geometry,audit,guard,omit is None and not guard) for guard in (-GUARD,F(0),GUARD)]
                statuses = [tuple(z[k]['status'] for k in ('constructive','outer')) for z in (a,b,c)]
                panels[omit or 'FULL'] = b | dict(stable=statuses[0]==statuses[1]==statuses[2])
        ledger = {g:[[list(k),r | {'moments':list(map(str,r['moments']))}] for k,r in cs.items()]
                  for g,cs in groups.items()}
        views[v] = dict(support=support,counts=[n,h,e],groups=len(data),panels=panels,
                        ledger=dict(geometry=ledger,transport=certificates),training=training[v])
        checkpoint(dict(view=v,support=support,groups=len(data),panels=len(panels)))
    assert signatures[0]==signatures[1]
    result = decision(views)
    return dict(outcome=result,decision=dict(status=result),views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    prior.qualify()
    for weights,edges in (({'a':2,'b':1,'c':1},{('a','b'),('b','c')}),
                          ({'a':1,'b':1,'c':1},{('a','b'),('b','c'),('a','c')}),
                          ({'a':2,'b':1},set())):
        words = [w for w,n in weights.items() for _ in range(n)]
        brute = max(sum(tuple(sorted((a,b))) in edges for a,b in zip(words,row,strict=True))
                    for row in set(permutations(words)))
        a = edit_transport(weights,edges,False)
        b = edit_transport(weights,edges,True)
        assert a==b and a[0]==F(brute,len(words))
    points = {('p','M',0):[(F(0),F(0),'EMPTY'),(F(1,4),F(-1,16),'COPY'),
                         (F(1,8),F(1,8),'MAX_EDIT')]}
    for audit in (False,True):
        a = extreme(points,F(1,16),F(3,16),True,audit,True)
        assert (a['exact'],a['edit'])==(F(1,8),F(1,8))
        b = extreme(points,F(1,16),F(3,16),False,audit,True)
        assert (b['exact'],b['edit'])==(F(3,16),F(-3,64))
        q = band(points,[F(1,4),F(1,4)],[F(1,8),F(1,8)],audit,F(0),True)
        assert q['status']=='OPEN' and F(q['witness']['edit'])==F(1,4)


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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(v['support'] and v['panels'] for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['maximum transport and exact minimum cut','symmetric marginal and true matching recipes','signed fractional hull with witness','full invented aligned edit link audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

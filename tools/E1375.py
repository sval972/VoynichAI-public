"""Bound pair moments for reversible one-substitution couplings with one pair per line."""
from collections import defaultdict, deque
from fractions import Fraction as F
from itertools import product
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1374 as prior

family,gen = prior.family,prior.gen
base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1375"
REG = "data/metadata/E1375_registration.json"
CLOSURE = "data/metadata/E1374_exposure_and_closure.json"
MODES = ("FIXED","AT_MOST_ONE")


def sources():
    one,moments = (base.load(p) for p in (CLOSURE,prior.CLOSURE))
    assert all(x["closed"] and x["auditor"]["status"]=="AUDIT_PASS" for x in (one,moments))
    return {phase:family.prior.sources() | one[phase]["outputs"] | moments[phase]["outputs"]
            for phase in ("producer","auditor")}


def flow_certificate(entries,source,sink):
    graph = [[] for _ in range(sink+1)]
    pointers = []
    for a,b,c in entries:
        pointers.append((a,len(graph[a])))
        graph[a].append([b,len(graph[b]),c])
        graph[b].append([a,len(graph[a])-1,0])
    limit = sum(c for a,_,c in entries if a==source)
    while True:
        level = [-1]*len(graph)
        level[source] = 0
        queue = deque([source])
        while queue:
            a = queue.popleft()
            for b,_,capacity in graph[a]:
                if capacity and level[b]<0:
                    level[b] = level[a]+1
                    queue.append(b)
        if level[sink]<0:
            break
        next_edge = [0]*len(graph)
        def augment(limit):
            path = []
            a = source
            while a!=sink:
                options = graph[a]
                while next_edge[a]<len(options):
                    b,_,c = options[next_edge[a]]
                    if c and level[b]==level[a]+1:
                        path.append((a,next_edge[a]))
                        a = b
                        break
                    next_edge[a] += 1
                else:
                    if not path:
                        return 0
                    a,_ = path.pop()
                    next_edge[a] += 1
            pushed = min(limit,*(graph[a][i][2] for a,i in path))
            for a,i in path:
                edge = graph[a][i]
                edge[2] -= pushed
                graph[edge[0]][edge[1]][2] += pushed
            return pushed
        while augment(limit):
            pass
    flows = [c-graph[a][i][2] for (_,_,c),(a,i) in zip(entries,pointers,strict=True)]
    return dict(flow=flows,cut=[i for i,x in enumerate(level) if x>=0])


def capacity(counts,index,certificate=None):
    words = sorted(counts)
    names = {w:i for i,w in enumerate(words)}
    n,total = len(words),counts.total()
    source,sink = 2*n,2*n+1
    entries = []
    for w,i in names.items():
        entries.extend(((source,i,counts[w]),(n+i,sink,counts[w])))
        entries.extend((i,n+names[x],total) for x in sorted(index[w]))
    cert = flow_certificate(entries,source,sink) if certificate is None else certificate
    balance = [0]*(sink+1)
    for (a,b,c),value in zip(entries,cert["flow"],strict=True):
        assert type(value) is int and 0<=value<=c
        balance[a] += value
        balance[b] -= value
    assert not any(balance[:source])
    seen = set(cert["cut"])
    assert source in seen and sink not in seen and all(0<=x<=sink for x in seen)
    cut = sum(c for a,b,c in entries if a in seen and b not in seen)
    assert cut==balance[source]==-balance[sink] and 0<=cut<=total
    return dict(capacity_count=int(cut),tokens=total,vocabulary=n,
                edges=sum(len(x) for x in index.values())//2,certificate=cert)


def cross(o,a,b):
    return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])


def hull(points):
    points = sorted(set(points))
    if len(points)<=2:
        return points
    def side(seq):
        out = []
        for p in seq:
            while len(out)>=2 and cross(out[-2],out[-1],p)<=1e-12:
                out.pop()
            out.append(p)
        return out
    return side(points)[:-1]+side(reversed(points))[:-1]


def region(start,components):
    points = [tuple(start)]
    for choices in components:
        points = hull([(a+x,b+y) for (a,b),(x,y) in product(points,choices)])
    return points


def distance_to_region(target,points):
    edges = list(zip(points,points[1:]+points[:1]))
    if len(points)>2 and all(cross(a,b,target)>=-1e-12 for a,b in edges):
        return 0.
    return min(prior.prior.minimum(target,a,b,False) for a,b in edges)


def support_distance(target,start,parts):
    # The sum polygon has edge normals drawn from its components.
    axes = [(1.,0.),(0.,1.)]
    for part in parts:
        for j,(x,y) in enumerate(part):
            for a,b in part[:j]:
                if (x,y)!=(a,b):
                    axes.append((b-y,x-a))
    gap = 0.
    for u,v in axes:
        sums = [[u*x+v*y for x,y in part] for part in parts]
        center = u*(target[0]-start[0])+v*(target[1]-start[1])
        raw_gap = max(center-fsum(max(xs) for xs in sums),fsum(min(xs) for xs in sums)-center)
        gap = max(gap,raw_gap/(abs(u)+abs(v)))
    return gap


def build_region(groups,caps,mode):
    n = len(groups)
    start = [fsum(row["base"][j] for row in groups.values())/n for j in range(2)]
    parts = []
    for f,c in sorted(caps.items()):
        rows = [r for r in groups.values() if r["fold"]==f]
        smax = c["capacity_count"]/c["tokens"]
        rate = [fsum(r[mode]*r["p0"][j] for r in rows)/n for j in (0,1)]
        weight = fsum(r[mode] for r in rows)/n
        opts = [(weight-rate[0],-rate[1]),(weight*(1-smax)-rate[0],weight*smax-rate[1])]
        if mode=="AT_MOST_ONE":
            opts.append((0.,0.))
        parts.append(opts)
    return start,parts


def compute(frame,v,moments,one,audit,budget,certificates):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    _,fits,coverage,support = family.prepare(frame,v,split,folds)
    assert support==one["support"]
    old_rows = {r["source_index"]:r for r in one["rows"]}
    counts_by_group = defaultdict(lambda:[0,0,F(),0])
    for idx,f,g,n,known in coverage:
        old = old_rows[idx]
        assert (old["group"],old["slots"],old["known"])==(g,n,len(known))
        sums = counts_by_group[g]
        sums[0] += comb(n,2)
        sums[1] += comb(len(known),2)
        sums[2] += prior.pair_probability(len(known))
        sums[3] += len(known)>=2
    caps,selfrates = {},{}
    for f,counts in fits.items():
        index = family.prior.neighbor_index(set(counts),audit)
        certificate = certificates[str(f)]["certificate"] if audit else None
        caps[str(f)] = capacity(counts,index,certificate)
        kernel = family.kernel(counts,audit)
        selfrates[str(f)] = float(sum((n*kernel[w][w] for w,n in counts.items()),F())/counts.total())
        assert 1-selfrates[str(f)]<=caps[str(f)]["capacity_count"]/counts.total()+1e-12
        budget()
    groups = {}
    for g,ref in moments["groups"].items():
        f = str(folds[g])
        total,known,q,eligible = counts_by_group[g]
        assert (total,known)==(ref["total_pairs"],ref["known_pairs"])
        assert ref["observed"]==one["groups"][g]["observed"]
        p0 = moments["fold_endpoints"][f][0]
        fixed,free = float(1000*q/total),1000*eligible/total
        check = [ref["start"][i]+fixed*(p-p0[i]) for i,p in enumerate((selfrates[f],1-selfrates[f]))]
        assert max(abs(a-b) for a,b in zip(check,one["groups"][g]["expected"][0]))<1e-9
        groups[g] = dict(fold=f,base=ref["start"],observed=ref["observed"],p0=p0,
                         FIXED=fixed,AT_MOST_ONE=free)
    return groups,caps


def analyze(groups,caps,audit,seed):
    target = [fsum(r["observed"][j] for r in groups.values())/len(groups) for j in range(2)]
    results = {}
    for mode in MODES:
        start,parts = build_region(groups,caps,mode)
        poly = region(start,parts)
        point = distance_to_region(target,poly)
        if audit:
            assert abs(point-support_distance(target,start,parts))<1e-8
        results[mode] = dict(polygon=[list(x) for x in poly],minimum=point,
                             outcome="POINT_EXCLUDED" if point>2 else "POINT_COMPATIBLE")
    sampler = base.reference_bootstrap if audit else base.bootstrap
    total_gap = sampler([dict(group=g,glyphs=1,gain_bits=fsum(r["observed"])-fsum(r["base"])
                                                   -r["FIXED"]*(1-fsum(r["p0"])))
                         for g,r in sorted(groups.items())],seed)["summary"]
    return dict(observed=target,regions=results,fixed_total_shortfall=total_gap)


def run(read,phase,audit,budget,producer):
    moments = read(f"{prior.prior.OUT}/{phase}.json.gz")["views"]
    old = read(f"{prior.OUT}/{phase}.json.gz")["views"]
    views = {}
    for i,v in enumerate(VIEWS):
        certificates = producer["views"][v]["capacities"] if audit else None
        groups,caps = compute(read(f"results/E1165/v1/{v}/frame.json.gz"),v,moments[v],old[v],audit,budget,certificates)
        views[v] = dict(groups=groups,capacities=caps,**analyze(groups,caps,audit,1375000+i))
    return dict(views=views,outcome={m:{v:r["regions"][m]["outcome"] for v,r in views.items()} for m in MODES})


def selfcheck(audit):
    from collections import Counter
    c = Counter({"ab":3,"at":1,"zz":2})
    index = family.prior.neighbor_index(set(c),audit)
    r = capacity(c,index)
    assert r["capacity_count"]==2 and capacity(c,index,r["certificate"])==r
    try:
        capacity(c,index,dict(flow=r["certificate"]["flow"],cut=[]))
    except AssertionError:
        pass
    else:
        raise AssertionError("Invalid cut accepted")
    assert capacity(Counter({"ab":1}),{"ab":{}})["capacity_count"]==0
    parts = [[(0.,0.),(2.,0.),(0.,2.)],[(0.,0.),(1.,0.)]]
    p = region([1.,1.],parts)
    for target,d in (([2.,2.],0.),([4.,3.],1.),([1.,1.],0.)):
        assert abs(distance_to_region(target,p)-d)<1e-12
        assert abs(support_distance(target,[1.,1.],parts)-d)<1e-12


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==4
    if preflight:
        print(f"{phase}: exact transport cut and polygon fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    producer = None
    def budget():
        assert time.monotonic()-start<90
    try:
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            producer = base.readgz(p)
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,phase,audit,budget,producer)
        assert set(consumed)==set(allowed)
        if audit:
            base.near(result,producer,"stationary one-pair capacity")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<4*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries={v:{k:r[k] for k in ("observed","regions","fixed_total_shortfall")}
                                  | {"capacities":{f:{k:x for k,x in c.items() if k!="certificate"}
                                                   for f,c in r["capacities"].items()}}
                                  for v,r in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)

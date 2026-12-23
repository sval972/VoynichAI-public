"""Certified capacity of wider reversible one-sign stationary pair laws."""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1972 as ref
from tools import E930_energy_reference as independent

base,page,encode,markers=ref.base,ref.page,ref.encode,ref.markers
half,parity,full=ref.half,ref.parity,ref.full
VIEWS,METRICS=ref.VIEWS,ref.METRICS
TRAIN=next(iter(ref.SOURCE))
AGGREGATE="results/E1972/producer.json.gz"
SOURCE=ref.SOURCE | {AGGREGATE:"db83a6a53fe6daa055dcb858f67e58c214213303711e61ccc37e0653939c3c79"}
OUT="results/E1974"
REG="data/metadata/E1974_registration.json"
PROTOCOL="experiments/E1974_WIDE_EDIT_FLOW_PROTOCOL.md"
CODE="tools/E1974.py"
FLOW_SCALE=10**8
Q=ref.Q
ZERO,ONE=Fraction(0),Fraction(1)


class SparseTransport:
    def __init__(self,edges):
        words=tuple(sorted({w for e in edges for w in e}))
        self.words=words
        n=len(words)
        self.n=n
        self.s=2*n
        self.t=2*n+1
        self.adj=[[] for _ in range(2*n+2)]
        self.to=[]
        self.from_node=[]
        self.seed=[]

        def add(a,b,c):
            i=len(self.to)
            self.adj[a].append(i)
            self.adj[b].append(i+1)
            self.to.extend((b,a))
            self.from_node.extend((a,b))
            self.seed.extend((c,0))
            return i

        self.inc=[add(self.s,i,0) for i in range(n)]
        self.out=[add(n+i,self.t,0) for i in range(n)]
        index={w:i for i,w in enumerate(words)}
        for a,b in edges:
            x,y=index[a],index[b]
            add(x,n+y,2*FLOW_SCALE)
            add(y,n+x,2*FLOW_SCALE)

    def layers(self,capacity):
        rank=[-1]*len(self.adj)
        rank[self.s]=0
        queue=deque((self.s,))
        for_sides=self.adj
        to=self.to
        while queue:
            a=queue.popleft()
            for e in for_sides[a]:
                b=to[e]
                if capacity[e] and rank[b]<0:
                    rank[b]=rank[a]+1
                    queue.append(b)
        return rank

    def feasible_cut(self,weights,audit):
        cap=self.seed.copy()
        for i,w in enumerate(weights):
            cap[self.inc[i]]=cap[self.out[i]]=w
        original=cap.copy()
        to=self.to
        links=self.adj
        s,t=self.s,self.t
        value=0
        while True:
            layers=self.layers(cap)
            if layers[t]<0:
                break
            next_edge=[0]*len(self.adj)
            nodes=[s]
            path=[]
            while nodes:
                u=nodes[-1]
                if u==t:
                    push=min(cap[e] for e in path)
                    assert push>0
                    first=None
                    for k,e in enumerate(path):
                        cap[e]-=push
                        cap[e^1]+=push
                        if not cap[e] and first is None:
                            first=k
                    value+=push
                    back=nodes[first]
                    next_edge[back]+=1
                    nodes=nodes[:first+1]
                    path=path[:first]
                    continue
                p=next_edge[u]
                items=links[u]
                while p<len(items):
                    e=items[p]
                    v=to[e]
                    if cap[e] and layers[v]==layers[u]+1:
                        break
                    p+=1
                next_edge[u]=p
                if p<len(items):
                    e=items[p]
                    path.append(e)
                    nodes.append(to[e])
                else:
                    layers[u]=-1
                    nodes.pop()
                    if path:
                        path.pop()
                        next_edge[nodes[-1]]+=1
        reachable=tuple(l>=0 for l in layers)
        cut=sum(original[e] for e in range(0,len(to),2)
                if reachable[self.from_node[e]] and not reachable[to[e]])
        assert cut==value<2*FLOW_SCALE and not reachable[t]
        if audit:
            node=[0]*len(links)
            for e in range(0,len(to),2):
                f=cap[e^1]
                assert cap[e]>=0 and 0<=f<=original[e] and cap[e]+f==original[e]
                node[self.from_node[e]]-=f
                node[to[e]]+=f
            assert node[s]==-value and node[t]==value and not any(node[:s])
        return value,reachable,original

    def capacity(self,q,audit):
        probability=[q[w] for w in self.words]
        scaled=[p*FLOW_SCALE for p in probability]
        weights=[p.numerator//p.denominator for p in scaled]
        lower,witness,_=self.feasible_cut(weights,audit)
        cut=sum((p for i,p in enumerate(probability) if not witness[i]),ZERO)+sum(
            (p for i,p in enumerate(probability) if witness[self.n+i]),ZERO)
        result=Fraction(lower,FLOW_SCALE),min(ONE,cut)
        assert 0<=result[0]<=result[1]<=1
        return result


def full_network_qualification():
    from random import Random
    rng=Random(1974000)
    for n in range(2,8):
        words=tuple(map(str,range(n)))
        for _ in range(7):
            arcs=tuple((a,b) for a,b in combinations(words,2) if rng.randrange(3))
            graph=SparseTransport(arcs)
            lower,_,original=graph.feasible_cut([rng.randrange(30) for _ in graph.words],True)
            dense=[[0]*len(graph.adj) for _ in graph.adj]
            for e in range(0,len(original),2):
                dense[graph.from_node[e]][graph.to[e]]=original[e]
            assert lower==independent.maxflow(dense,graph.s,graph.t)["value"]
    words=("aaa","aab","aaaab")
    g=SparseTransport((("aaa","aab"),))
    q=dict(zip(words,(Fraction(1,5),Fraction(1,2),Fraction(3,10)),strict=True))
    assert g.capacity(q,True)==(Fraction(2,5),Fraction(2,5))


def anchor_page(rows,fit,graphs,reference,audit):
    frame=parity.divide(rows,audit)
    identity=sha256(encode([[p.line,p.index,p.head,p.tail,p.cell] for p in rows])).hexdigest()
    assert len(rows)==reference["original_slots"] and identity==reference["original_stock_sha"]
    top=dict(original_slots=len(rows),original_stock_sha=identity,status=reference["status"])
    if not frame:
        assert reference["status"]=="INSUFFICIENT_PARITY_LINES"
        return top
    assert reference["status"]=="SCORED"
    familiar=[[p for p in a if p.word in fit.familiar] for a in frame]
    parts=[]
    for i,known in enumerate(familiar):
        source=reference["parts"][i]
        ids=sha256(encode([(x.line,x.index) for x in known])).hexdigest()
        assert (source["slots"],source["familiar"],source["known_sha256"])==(len(frame[i]),len(known),ids)
        assert source["line_count"]==len({x.line for x in frame[i]})
        roles=ref.hidden.role_pairs(known,audit)
        den=roles.total()
        assert den==source["pair_opportunities"]
        same=[(a,n) for (a,b),n in sorted(roles.items()) if a==b]
        profiles=ref.local_profiles(familiar[1-i],fit,{a for a,_ in same},audit)
        eligible=sum(n for _,n in same)
        caps=[[ZERO,ZERO] for _ in graphs]
        old_same=[[ZERO,ZERO] for _ in METRICS]
        support=0
        for a,n in same:
            q=profiles[a]
            lemma=[m.capacity(q,audit) for m in graphs]
            assert lemma[2][1]>=max(lemma[0][0],lemma[1][0])
            if min(x[0] for x in lemma[:2])>0:
                support+=n
            for row,actual in zip(caps,lemma,strict=True):
                for k,p in enumerate(actual):
                    row[k]+=n*p
            for row,actual in zip(old_same,ref.pair_rates(q,q,fit.edit_graph),strict=True):
                for k,p in enumerate(actual):
                    row[k]+=n*p
        assert 0<=support<=eligible<=den
        assert all(0<=x<=y<=eligible for x,y in caps)
        save=lambda rows:[[ref.outward_unit(x)[0],ref.outward_unit(y)[1]] for x,y in rows]
        parts.append(dict(pair_opportunities=den,original_same_role=eligible,
             observed=source["observed"],old_all=source["moments"][0],old_same=save(old_same),
             capacities=save(caps),support=support,known_sha256=ids,familiar=len(known),
             slots=len(frame[i]),line_count=source["line_count"]))
    return top | dict(parts=parts)


def group_block(parts):
    den=sum(p["pair_opportunities"] for p in parts)
    if not den:
        return None
    mult=Fraction(1000,den)
    return dict(observed=[sum(p["observed"][j] for p in parts)*mult for j in range(3)],
        same_pairs=sum(p["original_same_role"] for p in parts)*mult,
        **{k:[[sum(p[k][j][a] for p in parts)*mult/Q for a in range(2)] for j in range(3)]
            for k in ("old_all","old_same","capacities")})


def mean_block(rows):
    n=len(rows)
    return dict(observed=[sum(q["observed"][j] for q in rows)/n for j in range(3)],
        same_pairs=sum(x["same_pairs"] for x in rows)/n,
        **{k:[[sum(p[k][j][i] for p in rows)/n for i in range(2)] for j in range(3)]
           for k in ("old_all","old_same","capacities")})


def normalize_constraints(rules):
    out={}
    for a,b in rules:
        first=next((abs(x) for x in a if x), None)
        if first is None:
            if b<0:
                return [(tuple(ZERO for _ in a),-ONE)]
            continue
        key=tuple(x/first for x in a)
        v=b/first
        out[key]=min(out.get(key,v),v)
    return sorted(out.items())


def eliminate_last(rules):
    nonzero=[(a,b) for a,b in rules if a[-1]]
    low=[(a,b) for a,b in nonzero if a[-1]<0]
    high=[(a,b) for a,b in nonzero if a[-1]>0]
    combined=[(a[:-1],b) for a,b in rules if not a[-1]]
    for a,b in low:
        for c,d in high:
            terms=tuple(x/a[-1]*-1+y/c[-1] for x,y in zip(a[:-1],c[:-1],strict=True))
            combined.append((terms,-b/a[-1]+d/c[-1]))
    return normalize_constraints(combined)


def interval(rules):
    lo,hi=None,None
    for (x,),c in rules:
        if x>0:
            hi=c/x if hi is None else min(hi,c/x)
        elif x<0:
            lo=c/x if lo is None else max(lo,c/x)
        elif c<0:
            return None
    assert lo is not None and hi is not None
    return (lo,hi) if lo<=hi else None


def bound_rules(m,tight):
    a,b=(1,0) if tight else (0,1)
    obs=m["observed"]
    same,old=m["old_same"],m["old_all"]
    pair_n=m["same_pairs"]
    rules=[((ONE,ZERO,ZERO),ONE),((-ONE,ZERO,ZERO),ZERO),
           ((ZERO,-ONE,ZERO),ZERO),((ZERO,ZERO,-ONE),ZERO)]
    paired=(((-ONE,-ONE),(ONE,ZERO),(ZERO,ONE)))
    for j,(x,y) in enumerate(paired):
        v=pair_n if j==0 else ZERO
        rules.extend((((v-same[j][b],x,y),obs[j]+1-old[j][a]),
                      ((same[j][a]-v,-x,-y),1+old[j][b]-obs[j])))
    if tight:
        form=[]
        for j in range(2):
            a=m["capacities"][j][0]
            if not a:
                zero=(ONE,ZERO) if j==0 else (ZERO,ONE)
                rules.append(((ZERO,*zero),ZERO))
            form.append(1/a if a else ZERO)
        rules.append(((-ONE,*form),ZERO))
    else:
        a,b,c=(m["capacities"][j][1] for j in range(3))
        rules.extend((((-a,ONE,ZERO),ZERO),((-b,ZERO,ONE),ZERO),((-c,ONE,ONE),ZERO)))
    return normalize_constraints(rules)


def projected(rules):
    return interval(eliminate_last(eliminate_last(rules)))


def exact_witness(rules,gamma):
    rest=[((a[1],a[2]),b-a[0]*gamma) for a,b in rules]
    span=interval(eliminate_last(rest))
    assert span
    first=sum(span)/2
    after=[((a[1],),b-a[0]*first) for a,b in rest]
    tail=interval(after)
    assert tail
    second=sum(tail)/2
    witness=(gamma,first,second)
    assert all(sum(x*y for x,y in zip(a,witness,strict=True))<=b for a,b in rules)
    return witness


def serialize(x):
    return None if x is None else [dict(exact=str(p),decimal=round(float(p),10)) for p in x]


def determinant(rows):
    (a,b,c),(d,e,f),(g,h,i)=rows
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def vertex_projection(rules):
    values=[]
    for candidate in combinations(rules,3):
        matrix=[a for a,b in candidate]
        d=determinant(matrix)
        if not d:
            continue
        xyz=[]
        for i in range(3):
            replacement=[list(a) for a in matrix]
            for j,(_,rhs) in enumerate(candidate):
                replacement[j][i]=rhs
            xyz.append(determinant(replacement)/d)
        if all(sum(p*q for p,q in zip(a,xyz,strict=True))<=b for a,b in rules):
            values.append(xyz[0])
    return (min(values),max(values)) if values else None


def summary(block,audit=False):
    out,inside=bound_rules(block,False),bound_rules(block,True)
    ext,inner=projected(out),projected(inside)
    if audit:
        assert ext==vertex_projection(out) and inner==vertex_projection(inside)
    label="EXCLUDED" if ext is None else "CONSTRUCTIBLE" if inner is not None else "OPEN"
    if inner:
        assert ext and ext[0]<=inner[0]<=inner[1]<=ext[1]
    ans=dict(outward=serialize(ext),inward=serialize(inner),status=label)
    if inner:
        ans["inner_witness"]=serialize(exact_witness(inside,sum(inner)/2))
    return ans,ext,inner


def shared(frames):
    def common(k):
        x=[f[k] for f in frames]
        if not all(t is not None for t in x):
            return None
        lo=max(t[0] for t in x)
        hi=min(t[1] for t in x)
        return (lo,hi) if lo<=hi else None
    outer,inner=common(1),common(2)
    return dict(status="EXCLUDED" if outer is None else "CONSTRUCTIBLE" if inner is not None else "OPEN",
                outward=serialize(outer),inward=serialize(inner))


def evaluate(raw,anchor,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    if not owned:
        assert anchor["outcome"]=="HIDDEN_WIDTH_EDIT_COUPLING_ALL_EXCLUDED"
    assert policy==anchor["source_policy_counts"]
    views={}
    by_view={}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        ff={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert ff.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        ledger={}
        relation=anchor["views"][v]["ledger"]
        assert set(relation)==set(groups)
        for f in sorted(set(ff.values())):
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if ff[g]!=f for seq in b.values() for r in seq])
            graph=ref.Graph(fit.familiar,audit)
            fit.edit_graph=graph
            assert list(map(len,graph.edges))==anchor["views"][v]["graph_sizes"][str(f)]
            graphs=[SparseTransport(x) for x in (*graph.edges,tuple(sorted(graph.edges[0]+graph.edges[1])))]
            for g,b in sorted(groups.items()):
                if ff[g]!=f:
                    continue
                budget()
                assert set(relation[g])==set(b)
                ledger[g]={p:anchor_page(r,fit,graphs,relation[g][p],audit) for p,r in b.items()}
                checkpoint(dict(view=v,group=g,stage="CERTIFIED_EDIT_CAPACITY",pages=len(b)))
        parts={g:full.all_parts(b) for g,b in ledger.items()}
        support={g:sum(p["support"] for p in seq) for g,seq in parts.items()}
        n,g=sum(support.values()),sum(x>0 for x in support.values())
        views[v]=dict(ledger=ledger,support=dict(pairs=n,groups=g,passes=n>=200 and g>=25))
        by_view[v]={g:y for g,p in parts.items() if (y:=group_block(p)) is not None}
    prefix="WIDE_EDIT_FLOW_"
    result=dict(views=views,source_policy_counts=policy)
    if not all(x["support"]["passes"] for x in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    frames={}
    for v,b in by_view.items():
        m=mean_block(list(b.values()))
        frames[v]=summary(m,audit)
        report={k:[float(a) for a in m[k]] if k=="observed" else
                [[float(a) for a in pair] for pair in m[k]]
                for k in ("observed","old_all","old_same","capacities")}
        views[v].update(full=frames[v][0],rates=report,same_pairs=float(m["same_pairs"]))
    joint=shared(list(frames.values()))
    deletes={}
    for v,book in by_view.items():
        watch=[x for w,x in frames.items() if w!=v]
        ds={}
        for g in book:
            m=mean_block([x for s,x in book.items() if s!=g])
            x=summary(m,audit)
            ds[g]=dict(single=x[0]["status"],joint=shared(watch+[x])["status"])
            budget()
        deletes[v]=ds
    outcome=prefix+joint["status"]
    return result | dict(outcome=outcome,joint=joint,deletions=deletes,
        stable_joint=all(q["joint"]==joint["status"] for b in deletes.values() for q in b.values()))


def read_anchor(path,digest):
    data=(ROOT/path).read_bytes()
    assert sha256(data).hexdigest()==digest and len(data)<4*1024**2
    obj=gzip.decompress(data)
    assert len(obj)<4*1024**2
    return json.loads(obj)


def qualify():
    ref.qualify()
    full_network_qualification()
    c=lambda x:[Fraction(x),Fraction(x)]
    values=dict(observed=list(map(Fraction,(20,20,20))),same_pairs=Fraction(300),
        old_all=list(map(c,(12,10,10))),old_same=list(map(c,(9,8,6))),
        capacities=list(map(c,(250,250,290))))
    p,outer,inner=summary(values,True)
    assert p["status"]=="CONSTRUCTIBLE" and inner
    assert outer[0]<=inner[0]<=inner[1]<=outer[1]
    assert summary(values|dict(capacities=[c(2),c(2),c(4)]),True)[0]["status"]=="EXCLUDED"


def fixture():
    yield from ref.fixture()


def run_once(paths,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,source=paths))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<1800,"RESOURCE_CAP"
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            def intake(path,digest,aggregate):
                budget()
                assert path not in consumed and paths[path]==digest
                journal.write(encode(dict(path=path,sha256=digest,
                    role="E1972_ARCHIVED_AGGREGATE" if aggregate else "E008_STRICT_TRAIN")))
                journal.flush()
                consumed.append(path)
                return read_anchor(path,digest) if aggregate else markers.edits.read_archive(path,digest,True)
            (text,td),(summary_path,sd)=paths.items()
            assert owned or (text,summary_path)==(TRAIN,AGGREGATE)
            result=evaluate(intake(text,td,False),intake(summary_path,sd,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def benchmark():
    from random import Random
    rng=Random(1974)
    n=3000
    words=[str(i) for i in range(n)]
    edges={tuple(sorted((words[i],words[(i+d)%n]))) for i in range(n) for d in (1,17,39)}
    network=SparseTransport(tuple(sorted(edges)))
    weights=[rng.randrange(1,241) for _ in words]
    mass=sum(weights)
    q={w:Fraction(v,mass) for w,v in zip(words,weights,strict=True)}
    out={}
    for audit in (False,True):
        start=time.monotonic()
        result=network.capacity(q,audit)
        out[str(audit)]=dict(seconds=time.monotonic()-start,bound=serialize(result))
    assert out["False"]["bound"]==out["True"]["bound"]
    return dict(words=n,edges=len(edges),phases=out)


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        cost=benchmark()
        base.write(out+"/owned_sparse_flow_benchmark.json",cost)
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        anchor=out+"/invented_edit_anchor.json.gz"
        src=markers.edits.read_archive(p,base.sha(p),True)
        manufactured=ref.evaluate(src,split,folds,False,lambda:None,lambda r:None,True)
        with gzip.open(ROOT/anchor,"xb") as f:
            f.write(encode(manufactured))
        for audit in (False,True):
            result=run_once({p:base.sha(p),anchor:base.sha(anchor)},split,folds,out,audit,"0"*40,True)
        assert result["status"]=="AUDIT_PASS"
        r=base.readgz(out+"/producer.json.gz")
        assert all(v["support"]["passes"] for v in r["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=result,
        checks=["sparse transport versus dense exact reference and cuts",
                "source-free graph of representative size","independent exact elimination and determinant regions",
                "both full invented two-source paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()

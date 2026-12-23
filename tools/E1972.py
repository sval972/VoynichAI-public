"""Compare substitution and length-changing links at matched whole-word rates."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1971 as hidden
from tools import E1969 as cap

full,half,parity=hidden.full,hidden.half,hidden.parity
base,page,encode,markers=hidden.base,hidden.page,hidden.encode,hidden.markers
SOURCE,VIEWS=hidden.SOURCE,hidden.VIEWS
OUT="results/E1972"
REG="data/metadata/E1972_registration.json"
PROTOCOL="experiments/E1972_HIDDEN_WIDTH_EDIT_COUPLING_PROTOCOL.md"
CODE="tools/E1972.py"
METRICS=("EXACT","SUBSTITUTION","INSERT_DELETE")
MODELS=("INDEPENDENT","MATCHED_COPY","SUBSTITUTION","INSERT_DELETE")
Q=10**12
FLOW_Q=10**12
ZERO,ONE=Fraction(0),Fraction(1)
TRIANGLE=(ONE,ONE,ONE)


def group_edges(words,audit):
    if audit:
        alphabet=tuple(sorted({c for w in words for c in w}))
        substitutions=set()
        for w in words:
            for i,x in enumerate(w):
                for c in alphabet:
                    if c<=x:
                        continue
                    v=w[:i]+c+w[i+1:]
                    if v in words:
                        substitutions.add((w,v))
    else:
        buckets=defaultdict(list)
        for w in sorted(words):
            for i in range(len(w)):
                buckets[i,w[:i]+w[i+1:]].append(w)
        substitutions={pair for b in buckets.values() for pair in combinations(b,2)}
    if audit:
        insertions=set()
        for a in words:
            for j in range(len(a)+1):
                for c in alphabet:
                    b=a[:j]+c+a[j:]
                    if b in words:
                        insertions.add((a,b))
    else:
        insertions={(a,b) for b in words for j in range(len(b))
                    if (a:=b[:j]+b[j+1:]) in words}
    return tuple(sorted(substitutions)),tuple(sorted(insertions))


class Graph:
    def __init__(self,words,audit):
        self.edges=group_edges(words,audit)
        self.degree=[Counter(t for e in bag for t in e) for bag in self.edges]
        self.neighbors=[]
        for bag in self.edges:
            adjacent=defaultdict(list)
            for a,b in bag:
                adjacent[a].append(b)
                adjacent[b].append(a)
            self.neighbors.append(adjacent)


def outward_unit(x):
    y=x*Q
    a=y.numerator//y.denominator
    b=-((-y.numerator)//y.denominator)
    assert a<=y<=b and b-a<=1
    return a,b


def edge_rate(a,b,edges):
    lo=hi=0
    for x,y in edges:
        n,z=outward_unit(a[x]*b[y]+a[y]*b[x])
        lo+=n
        hi+=z
    return Fraction(lo,Q),Fraction(hi,Q)


def graph_flow(q,edges,degree):
    scaled={w:p/degree[w] for w,p in q.items() if degree[w]}
    n=0
    for a,b in edges:
        p=min(scaled[a],scaled[b])*FLOW_Q
        n+=p.numerator//p.denominator
    flow=Fraction(2*n,FLOW_Q)
    assert 0<=flow<=1
    return flow


def observed_events(rows,graph,audit):
    lines=defaultdict(Counter)
    for r in rows:
        lines[r.line][r.word]+=1
    den,exact=hidden.matched.pair_counts({a:list(c.elements()) for a,c in lines.items()},audit)
    if audit:
        edges=[sum(sum(n*b[y] for x,n in a.items() for y in links.get(x,())) for a,b in combinations(lines.values(),2))
               for links in graph.neighbors]
    else:
        sum_all=sum(lines.values(),Counter())
        edges=[sum(sum_all[a]*sum_all[b]-sum(c[a]*c[b] for c in lines.values()) for a,b in links
                   if sum_all[a] and sum_all[b]) for links in graph.edges]
    counts=[exact.total(),*edges]
    assert 0<=sum(counts)<=den
    return den,counts


def local_profiles(donors,fit,roles,audit):
    ext=defaultdict(Counter)
    by_width=defaultdict(Counter)
    for row in donors:
        w,r=row.cell[:2]
        ext[r][w]+=1
        by_width[w,r][row.word]+=1
    profiles={}
    for r in roles:
        width=fit.width_laws(r,ext[r],audit)[1]
        combined={}
        for w in fit.widths:
            l=by_width[w,r]
            base_law=fit.fit((w,r),audit)[0]
            local=full.blend(base_law,l,l.total(),audit)
            combined[w]={x:width[w]*p for x,p in local.items()}
        q={w:p for d in combined.values() for w,p in d.items()}
        assert sum(q.values())==1
        profiles[r]=q
    return profiles


def pair_rates(a,b,graph):
    equality=sum((p*b[w] for w,p in a.items()),ZERO)
    k=[edge_rate(a,b,edges) for edges in graph.edges]
    return [(equality,equality),*k]


def endpoints(a,b,graph,same):
    previous=pair_rates(a,b,graph)
    if not same:
        return [previous]*4,False
    e=previous[0][0]
    r=[graph_flow(a,m,d) for m,d in zip(graph.edges,graph.degree,strict=True)]
    out=min(*r,(1-e)/2)
    exact=(1-out,1-out)
    matched=out/(1-e) if e<1 else ONE
    copy=[exact,*[tuple(matched*v for v in pair) for pair in previous[1:]]]
    sub=[exact,(out,out),(ZERO,ZERO)]
    indel=[exact,(ZERO,ZERO),(out,out)]
    return [previous,copy,sub,indel],out>0


def part(target,donors,fit,graph,audit):
    den,obs=observed_events(target,graph,audit)
    ps=local_profiles(donors,fit,{r.cell[1] for r in target},audit)
    roles=hidden.role_pairs(target,audit)
    assert roles.total()==den
    counts=[[[ZERO,ZERO] for m in METRICS] for k in MODELS]
    support=0
    for (r,s),n in sorted(roles.items()):
        q,active=endpoints(ps[r],ps[s],graph,r==s)
        if active:
            support+=n
        for out,a in zip(counts,q,strict=True):
            for dest,k in zip(out,a,strict=True):
                for i,p in enumerate(k):
                    dest[i]+=n*p
    assert len({tuple(c[0]) for c in counts[1:]})==1
    bounds=[[[outward_unit(x[0])[0],outward_unit(x[1])[1]] for x in k] for k in counts]
    return dict(pair_opportunities=den,observed=obs,moments=bounds,support=support)


def page_result(rows,fit,graph,audit):
    frame=parity.divide(rows,audit)
    stock=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    out=dict(original_slots=len(rows),original_stock_sha=stock)
    if not frame:
        return out | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[p for p in group if p.word in fit.familiar] for group in frame]
    parts=[]
    for i,a in enumerate(known):
        q=part(a,known[1-i],fit,graph,audit)
        parts.append(q | dict(familiar=len(a),slots=len(frame[i]),line_count=len({p.line for p in frame[i]}),
                              known_sha256=sha256(encode([(p.line,p.index) for p in a])).hexdigest()))
    return out | dict(status="SCORED",parts=parts)


def group_box(parts):
    den=sum(p["pair_opportunities"] for p in parts)
    if not den:
        return None
    weight=Fraction(1000,den)
    obs=[sum(p["observed"][m] for p in parts)*weight for m in range(3)]
    states=[[[sum(p["moments"][k][m][a] for p in parts)*weight/Q for a in range(2)]
              for m in range(3)] for k in range(4)]
    return obs,states


def average(rows):
    n=len(rows)
    obs=[sum(x[0][m] for x in rows)/n for m in range(3)]
    exp=[[[sum(x[1][k][m][a] for x in rows)/n for a in range(2)]
           for m in range(3)] for k in range(4)]
    return obs,exp


def constraints(values,ls,rs,tight):
    obs,exp=values
    a,b=(1,0) if tight else (0,1)
    rules=[]
    for m,target in enumerate(obs):
        low,high=exp[0][m][a],exp[0][m][b]
        first,second=exp[ls][m],exp[rs][m]
        rules.append((-(first[b]-high),-(second[b]-high),1+high-target))
        rules.append((first[a]-low,second[a]-low,1+target-low))
    return rules


def axis(rules,coordinate):
    lo,hi=ZERO,ONE
    for r in rules:
        p,c=r[coordinate],r[2]
        if p>0:
            hi=min(hi,c/p)
        elif p<0:
            lo=max(lo,c/p)
        elif c<0:
            return None
    return (lo,hi) if lo<=hi else None


def solve(blocks,audit):
    results={}
    for tight,name in ((False,"outward"),(True,"inward")):
        edit=[r for s in blocks for r in constraints(s,2,3,tight)]
        copy=[r for s in blocks for r in constraints(s,1,1,tight)]
        rules=edit+[TRIANGLE]
        vertices=cap.boundary_vertices(rules) if audit else cap.clipped(rules)
        results[name]=dict(
            copy=cap.display(axis(copy,0)),substitution=cap.display(axis(edit,0)),
            insert_delete=cap.display(axis(edit,1)),edit_mixture=[cap.display(p) for p in vertices])
    a,b=results["outward"],results["inward"]
    status=("COPY_FEASIBLE" if b["copy"] is not None else
            "SUBSTITUTION_FEASIBLE" if b["substitution"] is not None else
            "LENGTH_CHANGE_REQUIRED" if b["edit_mixture"] and a["copy"] is None and a["substitution"] is None else
            "ALL_EXCLUDED" if not a["edit_mixture"] and a["copy"] is None else "OPEN")
    return results | dict(decision=status)


def describe(obs,exp):
    return dict(observed=[float(x) for x in obs],
                modeled={k:[[float(t) for t in pair] for pair in seq]
                         for k,seq in zip(MODELS,exp,strict=True)})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    groups_by_view={}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        ff={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert ff.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        ledger={}
        graph_sizes={}
        for f in sorted(set(ff.values())):
            fit=hidden.WidthFit([r for g,b in groups.items() if ff[g]!=f for seq in b.values() for r in seq])
            graph=Graph(fit.familiar,audit)
            graph_sizes[f]=[len(k) for k in graph.edges]
            for g,b in sorted(groups.items()):
                if ff[g]!=f:
                    continue
                budget()
                ledger[g]={p:page_result(rows,fit,graph,audit) for p,rows in b.items()}
                checkpoint(dict(view=v,group=g,stage="HIDDEN_WIDTH_MATCHED_EDIT_GROUP",pages=len(b)))
        parts={g:full.all_parts(b) for g,b in ledger.items()}
        support={g:sum(p["support"] for p in seq) for g,seq in parts.items()}
        n,g=sum(support.values()),sum(x>0 for x in support.values())
        views[v]=dict(ledger=ledger,support=dict(pairs=n,groups=g,passes=n>=200 and g>=25),
                      graph_sizes=graph_sizes)
        groups_by_view[v]={g:k for g,r in parts.items() if (k:=group_box(r)) is not None}
    prefix="HIDDEN_WIDTH_EDIT_COUPLING_"
    result=dict(views=views,source_policy_counts=policy,quanta=Q)
    if not all(x["support"]["passes"] for x in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    full_blocks={v:average(list(g.values())) for v,g in groups_by_view.items()}
    both=solve(list(full_blocks.values()),audit)
    deletions={}
    for v,by_group in groups_by_view.items():
        frame=full_blocks[v]
        views[v].update(full=solve([frame],audit),moments=describe(*frame))
        other=[f for k,f in full_blocks.items() if k!=v]
        d={}
        for g in by_group:
            inside=average([x for k,x in by_group.items() if k!=g])
            d[g]=dict(one=solve([inside],audit)["decision"],joint=solve(other+[inside],audit)["decision"])
            budget()
        deletions[v]=d
    verdict=both["decision"]
    return result | dict(outcome=prefix+verdict,joint=both,deletions=deletions,
        stable_joint=all(x["joint"]==verdict for vv in deletions.values() for x in vv.values()))


def qualify():
    hidden.qualify()
    words={"aaa","aab","aaab","abaa","abaaab","baaa"}
    a,b=group_edges(words,False)
    assert (a,b)==group_edges(words,True)
    assert ("aaa","aab") in a and ("aaa","aaab") in b and ("aab","aaab") in b
    assert ("abaa","abaaab") not in b
    p={w:Fraction(1,len(words)) for w in words}
    laws,active=endpoints(p,p,Graph(words,False),True)
    assert active and len({tuple(x[0]) for x in laws[1:]})==1
    assert laws[2][1][0]>0 and laws[2][2][0]==0
    assert laws[3][1][0]==0 and laws[3][2][0]>0
    graph=Graph(words,False)
    for edges,degree in zip(graph.edges,graph.degree,strict=True):
        available=graph_flow(p,edges,degree)
        exact_mass=laws[2][1][0]
        off=defaultdict(Fraction)
        for a,b in edges:
            weight=min(p[a]/degree[a],p[b]/degree[b])*FLOW_Q
            flow=Fraction(weight.numerator//weight.denominator,FLOW_Q)*exact_mass/available
            off[a]+=flow
            off[b]+=flow
        assert all(off[w]<=p[w] for w in words)
        assert sum(p[w]-off[w] for w in words)==laws[2][0][0]
    pairs=lambda xs:[(Fraction(x),Fraction(x)) for x in xs]
    hand=(pairs((15,6,8)),[pairs((5,3,3)),pairs((100,0,0)),pairs((100,60,0)),pairs((100,0,100))])
    hand=([t[0] for t in hand[0]],hand[1])
    assert solve([hand],False)==solve([hand],True)
    assert solve([hand],False)["decision"]=="LENGTH_CHANGE_REQUIRED"


def fixture():
    yield from hidden.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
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
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert all(any(min(k)>0 for k in v['graph_sizes'].values()) for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact independent edit graphs and cross-line event counts',
                'fixed one-word and equality marginals with exact region audit','both full-size invented paths']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()

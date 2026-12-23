"""Compare a fixed TRAIN spelling list with direction- and width-matched controls."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
from statistics import median
from src.statistics import canonical_families as family
from src.statistics import dictionary_transport as transport
from src.statistics import occurrence_ambiguity as ambiguity


def valid(a,b):
    if len(a)>len(b):a,b=b,a
    return len(b)==len(a)+1 and any(b[:i]+b[i+1:]==a for i in range(len(b)))


def alternatives(table):
    tables=[{} for _ in range(199)];mobile=0
    for v,labels in sorted(table.items()):
        assert labels and len(set(labels))==len(labels)<=4 and all(l in table and (l==v or valid(v,l)) for l in labels)
        pools=[[w for w in sorted(table) if len(w)-len(v)==d and valid(v,w)] for d in (-1,1)]
        need=[sum(len(w)-len(v)==d for w in labels) for d in (-1,1)]
        mobile+=any(0<n<len(p) for p,n in zip(pools,need))
        for j,alt in enumerate(tables):
            selected=[v] if v in labels else []
            for pool,n in zip(pools,need):
                if n:
                    selected.extend(sorted(pool,key=lambda w:sha256(f"2254/{j}/{v}/{w}".encode()).digest())[:n])
            assert len(selected)==len(labels)
            alt[v]=sorted(selected)
    return [table,*tables],mobile


@lru_cache(maxsize=65536)
def max_covered(edges,domains,audit):
    if not edges:return 0
    vertices=sorted({v for a,b,n in edges for v in (a,b)})
    choices=dict(zip(vertices,domains,strict=True))
    # A non-endpoint can never cover an edge in this component.
    # Use an inert sentinel when all allowable labels fall outside it.
    if audit:
        size=1
        for row in domains:size*=len(row)
        assert size<=2000000
        best=0
        for labels in product(*domains):
            assignment=dict(zip(vertices,labels))
            best=max(best,sum(w for a,b,w in edges if assignment[a]==assignment[b] and assignment[a] in (a,b)))
        return best
    # Carry the shared label when processing the second endpoint of a live edge.
    def visit(i,pending):
        if i==len(vertices):return sum(edges[j][2] for j,_ in pending)
        word=vertices[i]
        best=0
        for label in choices[word]:
            nxt=[]
            for j,previous in pending:
                a,b,_=edges[j]
                if word not in (a,b):nxt.append((j,previous))
                elif label in (a,b) and (previous is None or label==previous):nxt.append((j,label))
            best=max(best,visit(i+1,nxt))
        return best
    size=1
    for row in domains:size*=len(row)
    assert size<=2000000
    return visit(0,[(i,None) for i in range(len(edges))])


def domains_for(edges,table):
    neighbors=defaultdict(set)
    for a,b,_ in edges:
        neighbors[a].update((a,b));neighbors[b].update((a,b))
    return tuple(tuple(sorted(set(table.get(v,[v])) & neighbors[v])) or ("",) for v in sorted(neighbors))


def measure(views,records,groups,tables,mobile,target,expected,audit,checkpoint):
    matched,seal=transport.match(views,records,audit)
    output={}
    for v in views:
        book={g:[0]*200 for g in groups}
        totals=Counter();ceiling=Counter();diff=Counter();forced=set()
        target_records=0
        for r in matched[v]:
            g=r["group"]
            rows=family.counts([r],audit)[g]
            tally=[0]*200
            for ids in family.components([(a,b) for a,b,n in rows]):
                edges=tuple(tuple(rows[i]) for i in ids)
                local_loss,options=ambiguity.optimal_templates(edges,audit)
                weight=sum(e[2] for e in edges)
                ceiling[g]+=weight-local_loss;totals[g]+=weight
                if any(target in e[:2] for e in edges):
                    target_records+=1
                    if all(target in dict(opt) for opt in options):
                        labels={dict(opt)[target] for opt in options}
                        if len(labels)==1:forced.update(labels)
                for j,table in enumerate(tables):
                    tally[j]+=max_covered(edges,domains_for(edges,table),audit)
            if len(set(tally))>1:diff[g]+=1
            book[g]=[a+b for a,b in zip(book[g],tally)]
        scenarios={}
        for omit in [None,*groups]:
            included=[g for g in groups if g!=omit]
            scores=[sum(book[g][j] for g in included) for j in range(200)]
            n=sum(totals[g] for g in included);mid=median(scores[1:])
            scenarios[omit or "FULL"]=dict(total=n,ceiling=sum(ceiling[g] for g in included),
                trained=scores[0],reference_median=mid,reference_min=min(scores[1:]),reference_max=max(scores[1:]),
                gain=scores[0]-mid,rank_high=1+sum(x>=scores[0] for x in scores[1:]),
                rank_low=1+sum(x<=scores[0] for x in scores[1:]))
        full=scenarios["FULL"]
        support=full["total"]>=40 and len([g for g in totals if totals[g]])>=10 and sum(diff.values())>=10 and len(diff)>=5
        tag="SPARSE"
        if support:
            tag="OPEN"
            if full["gain"]*20>full["total"] and full["rank_high"]<=5 and all(t["gain"]>0 for t in scenarios.values()):tag="GAIN"
            if -full["gain"]*20>full["total"] and full["rank_low"]<=5 and all(t["gain"]<0 for t in scenarios.values()):tag="LOSS"
        output[v]=dict(status=tag,scenarios=scenarios,differential_records=sum(diff.values()),differential_groups=len(diff),
            target_records=target_records,trained_singletons_repeated=len(forced&set(expected)),other_singletons=len(forced-set(expected)),
            common_records=len(matched[v]),unmatched=len(records[v])-len(matched[v]),coverage_by_group=book)
        checkpoint(v,"scored")
    verdicts=[z["status"] for z in output.values()]
    return dict(views=output,shared_location_sha256=seal,mobile_train_types=mobile,
                outcome=verdicts[0] if len(set(verdicts))==1 else "MIXED")

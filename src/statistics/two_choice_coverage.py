"""Construct and audit one robust two-choice canonical spelling inventory."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations,product

from src.statistics import canonical_families as family
from src.statistics import occurrence_ambiguity as ambiguity
from src.statistics import spelling_list_transfer as transfer


def parts(graph):
    edges=sorted(graph)
    return [tuple((*edges[i],graph[edges[i]]) for i in ids) for ids in family.components(edges)]


def local_cost(graph,table,audit):
    return sum(sum(w for _,_,w in e)-transfer.max_covered(e,transfer.domains_for(e,table),audit) for e in graph)


def paths(rows):
    # An intact two-edge path forces each incident spelling to the middle label.
    candidates=defaultdict(list)
    core=[]
    for i,(_,a,b) in enumerate(rows):
        c=a&b;core.append(c)
        adj=defaultdict(list)
        for e in sorted(c):
            for w in e:adj[w].append(e)
        for center,incident in adj.items():
            for e,f in combinations(incident,2):
                for w in sorted(set(e)|set(f)):
                    candidates[w].append((center,i,e,f))
    return core,candidates


def cut_floor(packs,drop=None):
    by=defaultdict(Counter)
    for g,_,v,c,_,_,n in packs:
        if g!=drop:by[v][c]+=n
    return sum(sum(counts.values())-sum(sorted(counts.values(),reverse=True)[:2]) for counts in by.values())


def pack(rows):
    core,candidates=paths(rows)
    remaining=[c.copy() for c in core]
    selected=[]
    for v in sorted(candidates,key=lambda w:(-len({c for c,*_ in candidates[w]}),w)):
        tentative=[];used=Counter()
        for center,i,e,f in sorted(candidates[v]):
            n=min(remaining[i][e]-used[i,e],remaining[i][f]-used[i,f])
            if n:
                tentative.append((rows[i][0],i,v,center,e,f,n));used[i,e]+=n;used[i,f]+=n
        if cut_floor(tentative)>0:
            for (i,e),n in used.items():remaining[i][e]-=n
            selected.extend(tentative)
    check=Counter()
    for g,i,v,c,e,f,n in selected:
        assert n>0 and g==rows[i][0] and v in set(e)|set(f) and set(e)&set(f)=={c}
        check[i,e]+=n;check[i,f]+=n
    assert all(k<=core[i][e] for (i,e),k in check.items())
    return selected,candidates


def cases(rows,costs,packs):
    result={}
    for omit in [None,*sorted({r[0] for r in rows})]:
        alternatives=[c for r,c in zip(rows,costs) if r[0]!=omit]
        maximum=sum(max(a[1],b[1]) for a,b in alternatives)
        total_min=sum(min(a[1],b[1]) for a,b in alternatives)
        assert total_min>0
        result[omit or "FULL"]=dict(minimum_total=total_min,maximum_total=maximum,
            mandatory_loss=cut_floor(packs,omit),best_loss=ambiguity.fractions(alternatives,min),
            worst_loss=ambiguity.fractions(alternatives,max))
    return result


def witness(components,table):
    assignments=[]
    for record in components:
        options=[]
        for graph in record:
            mapping={};loss=0
            for edges in graph:
                vertices=sorted({w for a,b,_ in edges for w in (a,b)})
                domains=transfer.domains_for(edges,table)
                best=None
                for values in product(*domains):
                    d=dict(zip(vertices,values))
                    cost=sum(n for a,b,n in edges if d[a]!=d[b] or d[a] not in (a,b))
                    if best is None or cost<best[0]:best=(cost,d)
                loss+=best[0]
                for w,l in best[1].items():mapping[w]=l or table[w][0]
            assert all(x in table[w] for w,x in mapping.items())
            assert sum(n for edges in graph for a,b,n in edges if mapping[a]!=mapping[b])==loss
            options.append(dict(loss=loss,assignment=mapping))
        assignments.append(options)
    return assignments


def fit(rows,audit=False,checkpoint=lambda *args:None):
    components=[[parts(a),parts(b)] for _,a,b in rows]
    groups=sorted({g for g,_,_ in rows})
    totals=[[sum(a.values()),sum(b.values())] for _,a,b in rows]
    counts=Counter();byword=defaultdict(set)
    for i,(_,a,b) in enumerate(rows):
        for e in a.keys()|b.keys():
            counts[e]+=a[e]+b[e]
            for v in e:byword[v].add(i)
    frequencies=defaultdict(Counter)
    for (a,b),n in counts.items():frequencies[a][b]+=n;frequencies[b][a]+=n
    packs,candidates=pack(rows)
    obligations=defaultdict(Counter)
    for v,items in candidates.items():
        for c,i,e,f in items:obligations[v][c]+=min(rows[i][1][e],rows[i][1][f],rows[i][2][e],rows[i][2][f])
    def metric(i,loss):
        return max(10*a-b for a,b in zip(loss,totals[i])),sum(loss)
    def objective(bucket,single):
        full=sum(bucket.values())
        return (max(full,*(full-t for t in bucket.values())),full,single)
    order=sorted(byword,key=lambda v:(-len(byword[v]),v))
    rounds=[];winner=None
    for seed in ("path","frequency"):
        table={}
        for v in order:
            eligible=sorted({v,*frequencies[v]})
            def key(w):
                if seed=="path":return (-obligations[v][w],-int(v==w),-frequencies[v][w],w)
                return (-int(v==w),-frequencies[v][w],w)
            table[v]=sorted(sorted(eligible,key=key)[:2])
        def compute(i):
            return tuple(local_cost(part,table,audit) for part in components[i])
        losses=[compute(i) for i in range(len(rows))]
        bucket=Counter({g:0 for g in groups});single=0
        for i,loss in enumerate(losses):
            charge,n=metric(i,loss);bucket[rows[i][0]]+=charge;single+=n
        score=objective(bucket,single)
        for sweep in range(3):
            moves=0
            for v in (order if sweep%2==0 else reversed(order)):
                if score[0]<=0:break
                original=list(table[v]);best=score;replacement=None
                affected=sorted(byword[v])
                for choices in combinations(sorted({v,*frequencies[v]}),2):
                    if list(choices)==original:continue
                    table[v]=list(choices)
                    local=[compute(i) for i in affected]
                    new=bucket.copy();n=single
                    for i,loss in zip(affected,local):
                        old,t=metric(i,losses[i]);change,u=metric(i,loss)
                        new[rows[i][0]]+=change-old;n+=u-t
                    proposal=objective(new,n)
                    if proposal<best:
                        best=proposal;replacement=(list(choices),local,new,n)
                if replacement is None:table[v]=original
                else:
                    table[v],local,bucket,single=replacement
                    for i,x in zip(affected,local):losses[i]=x
                    score=best;moves+=1
                checkpoint("coordinate",v)
            rounds.append([seed,sweep,moves,list(score)])
            if not moves or score[0]<=0:break
        if winner is None or score<winner[0]:winner=(score,table,losses)
        if score[0]<=0:break
    score,table,losses=winner
    cert=witness(components,table)
    assert [[z["loss"] for z in item] for item in cert]==[list(v) for v in losses]
    costs=[tuple(zip(l,n)) for l,n in zip(losses,totals)]
    result=cases(rows,costs,packs)
    sufficient=all(Fraction(*s["worst_loss"])<=Fraction(1,10) for s in result.values())
    assert sufficient==(score[0]<=0)
    excluded=all(10*s["mandatory_loss"]>s["maximum_total"] for s in result.values())
    assert not (excluded and sufficient)
    return dict(status="UNIVERSAL_TWO_CHOICE_NINETY" if sufficient else "TWO_CHOICE_NINETY_EXCLUDED" if excluded else "OPEN_BOUNDS",
        table=table,record_certificates=cert,rounds=rounds,cases=result,packing=packs,
        losses=[sum(l[j] for l in losses) for j in range(2)],totals=list(map(sum,zip(*totals))))

"""Certified spelling-list breadth when a token must keep one interpretation."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from fractions import Fraction

from src.statistics import canonical_families as family
from src.statistics import local_dictionaries as local
from src.statistics import pinned_sat_adapter_no_proof as sat


def optimal_templates(rows, audit=False):
    edges=[(a,b) for a,b,_ in rows]
    weights=[n for _,_,n in rows]
    cost,_=local.component_solution(edges,weights,audit)
    paths=family.path_triples(edges)
    answers=set();visited=set()

    def explore(omitted,loss):
        if loss>cost or omitted in visited:return
        visited.add(omitted)
        if len(visited)>100000:raise RuntimeError("local cover enumeration cap")
        conflict=next((p for p in paths if not any((omitted>>i)&1 for i in p)),None)
        if conflict is not None:
            for i in conflict:explore(omitted|(1<<i),loss+weights[i])
            return
        assert loss==cost
        keep=[e for i,e in enumerate(edges) if not ((omitted>>i)&1)]
        choices=[]
        for comp in family.components(keep):
            degrees=Counter(v for i in comp for v in keep[i])
            centers=[v for v,n in degrees.items() if n==len(comp)]
            assert len(centers)==(2 if len(comp)==1 else 1)
            choices.append([tuple((v,c) for v in sorted(degrees)) for c in sorted(centers)])
        for chunks in product(*choices):
            item=tuple(sorted(pair for chunk in chunks for pair in chunk))
            answers.add(item)
            if len(answers)>32768:raise RuntimeError("local template cap")
    explore(0,0)
    assert answers
    return cost,tuple(sorted(answers))


def hit(clauses):
    unique=sorted({frozenset(x) for x in clauses},key=lambda x:(len(x),tuple(sorted(x))))
    reduced=[s for i,s in enumerate(unique) if not any(t<=s for t in unique[:i])]
    @lru_cache(maxsize=None)
    def solve(ids):
        if not ids:return ()
        choices=[(v,)+solve(tuple(i for i in ids if v not in reduced[i])) for v in sorted(reduced[ids[0]])]
        return min(choices,key=lambda t:(len(t),t))
    return sorted(solve(tuple(range(len(reduced))))),[sorted(s) for s in reduced]


def lookup_solution(conditions,k):
    # Every template activates its required type-to-label entries. Unused entries are harmless.
    all_pairs=sorted({p for options in conditions for opt in options for p in opt})
    ids={p:i+1 for i,p in enumerate(all_pairs)}
    n=len(ids);clauses=[]
    by_type=defaultdict(list)
    for (v,_),i in ids.items():by_type[v].append(i)
    for variables in by_type.values():
        # Sequential "at most k" indicators; a false auxiliary can never hide an overflow.
        if len(variables)<=k:continue
        prev=[]
        for variable in variables:
            curr=list(range(n+1,n+1+min(k,len(prev)+1)));n+=len(curr)
            clauses.append([-variable,curr[0]])
            for j,old in enumerate(prev):
                clauses.append([-old,curr[j]])
                clauses.append([-variable,-old]+([curr[j+1]] if j+1<len(curr) else []))
            prev=curr
    selectors=[]
    for options in conditions:
        group=[]
        for opt in options:
            n+=1; group.append(n)
            clauses.extend([[-n,ids[p]] for p in opt])
        clauses.append(group);selectors.append(group)
    if not conditions:return "SAT",[]
    result=sat.solve_cnf(clauses,n,seconds=8,conflicts=50000)
    if result["status"]!="SAT":return result["status"],None
    model=result["model"]
    choices=[next(j for j,i in enumerate(group) if model[i-1]) for group in selectors]
    return "SAT",choices


def fractions(rows, option):
    # With fixed record-wise losses, a maximum of lost/total is a minimum of kept/total.
    k=Fraction(0)
    while True:
        pairs=[option(l,r,key=lambda e:Fraction(e[0])-k*e[1]) for l,r in rows]
        new=Fraction(sum(p[0] for p in pairs),sum(p[1] for p in pairs))
        if new==k:return [new.numerator,new.denominator]
        k=new


def panel(books,audit,checkpoint):
    compute=lru_cache(maxsize=4096)(lambda rows:optimal_templates(rows,audit))
    costs=[];conditions=set();constraints=defaultdict(list);details=[]
    total_edges=Counter()
    for key,graph in books:
        total_edges.update(graph)
        edges=sorted(graph);loss=0;record=[]
        for comp in family.components(edges):
            local_rows=tuple((*edges[i],graph[edges[i]]) for i in comp)
            local_cost,options=compute(local_rows)
            loss+=local_cost;conditions.add(options)
            record.append((local_rows,options))
        costs.append((loss,sum(graph.values())))
        details.append(record)
    conditions=sorted(conditions)
    for options in conditions:
        for v in set.intersection(*(set(dict(o)) for o in options)):
            constraints[v].append({dict(o)[v] for o in options})
    minima={v:hit(c) for v,c in sorted(constraints.items())}
    one_bound=family.case(total_edges,audit)["lower"]
    floor=max([1,1+int(one_bound>sum(c for c,_ in costs)),*(len(h) for h,_ in minima.values())])
    def certificate(indices):
        table=defaultdict(set)
        choices={opt:i for opt,i in zip(conditions,indices,strict=True)}
        for opt,i in choices.items():
            for word,entry in opt[i]:table[word].add(entry)
        # Words not used by any covered pair can use their own spelling.
        for a,b in total_edges:
            for word in (a,b):
                if not table[word]:table[word].add(word)
        closures=[]
        for (key,graph),components,(expected,_) in zip(books,details,costs,strict=True):
            assignment={}
            for _,options in components:assignment.update(options[choices[options]])
            for v in (w for e in graph for w in e):
                assignment.setdefault(v,min(table[v]))
            assert all(label in table[v] for v,label in assignment.items())
            assert sum(n for (a,b),n in graph.items() if assignment[a]!=assignment[b])==expected
            closures.append([key,assignment])
        width=max((len(t) for t in table.values()),default=1)
        return width,dict(lists={v:sorted(t) for v,t in sorted(table.items())},records=closures)
    upper,best=certificate([0]*len(conditions))
    assert floor<=upper
    trials=[]
    for k in range(floor,min(upper,8)+1):
        if k==upper:break
        status,indices=lookup_solution(conditions,k)
        trials.append([k,status])
        if indices is not None:
            width,witness=certificate(indices)
            assert floor<=width<=k
            upper,best=width,witness
            break
        checkpoint("width",k)
    return dict(lower=floor,upper=upper,one_label_loss_lower=one_bound,per_type_requirements=minima,
                lookup_trials=trials,assignment=best,occurrence_loss=sum(c for c,_ in costs),
                total=sum(n for _,n in costs),local_costs=costs,
                incompatible_records=sum(c>0 for c,_ in costs),types=len(best["lists"]))


def evaluate(records, paired, audit, checkpoint):
    names=local.VIEWS
    books=[[(r["key"],row[j+1]) for r,row in zip(records,paired,strict=True)] for j in range(2)]
    views={}
    for j,name in enumerate(names):
        views[name]=panel(books[j],audit,checkpoint)
        checkpoint(name,"complete")
    joined=[([name,*key],c) for name,view in zip(names,books) for key,c in view]
    combined=panel(joined,audit,checkpoint)
    groups=sorted({r["group"] for r in records})
    costs=list(zip(*(views[v]["local_costs"] for v in names),strict=True))
    ranges={}
    for drop in [None,*groups]:
        rows=[row for row,r in zip(costs,records) if r["group"]!=drop]
        ranges[drop or "FULL"]={"min_loss_fraction":fractions(rows,min),"max_loss_fraction":fractions(rows,max)}
    return dict(views=views,shared=combined,worlds=ranges)

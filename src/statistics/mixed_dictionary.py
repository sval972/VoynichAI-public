"""Universal bounds and explicit favorable readings for coupled dictionary choices."""
from collections import Counter, defaultdict
from fractions import Fraction

from src.statistics import local_dictionaries as local
from src.statistics.dictionary_transport import signature


def unpack(records,split,provenance):
    keys=set()
    books={v:defaultdict(Counter) for v in local.VIEWS}
    for r in records:
        page,locus=r["key"]
        assert (page,locus) not in keys
        keys.add((page,locus))
        assert split[r["group"]]["split"]=="train" and page in split[r["group"]]["pages"]
    groups=sorted({r["group"] for r in records})
    assert len(groups)==43 and len(keys)==len(records)==679
    rows=[]
    for r in records:
        options=[]
        for v in local.VIEWS:
            listed=r["edges"][v]
            c=Counter({(x,y):n for x,y,n in listed})
            assert len(c)==len(listed) and all(type(n) is int and n>0 and len(a)+1==len(b)
                   and any(b[:i]+b[i+1:]==a for i in range(len(b))) for (a,b),n in c.items())
            books[v][r["group"]].update(c)
            options.append(c)
        rows.append((r["group"],*options))
    rebuilt={v:{g:[[a,b,n] for (a,b),n in sorted(c.items())] for g,c in b.items()} for v,b in books.items()}
    assert signature(rebuilt)==provenance["edge_tables_sha256"]
    return groups,rows


def numerators(row,mapping):
    return [(sum(w for (a,b),w in book.items() if mapping.get(a,a)!=mapping.get(b,b)),
             sum(book.values())) for book in row]


def favorable(options):
    n=sum(row[0][0] for row in options)
    d=sum(row[0][1] for row in options)
    assert sum(min(a[1],b[1]) for a,b in options)>0
    while True:
        mask=[]
        for a,b in options:
            mask.append(int(b[0]*d-b[1]*n < a[0]*d-a[1]*n))
        selected=[row[k] for row,k in zip(options,mask)]
        new_n=sum(a for a,_ in selected)
        new_d=sum(b for _,b in selected)
        assert new_n*d<=n*new_d and new_d>0
        if new_n*d==n*new_d:
            break
        n,d=new_n,new_d
    residuals=[min(x*new_d-y*new_n for x,y in row) for row in options]
    assert sum(residuals)==0
    assert all(x*new_d-y*new_n==z for (x,y),z in zip(selected,residuals))
    return dict(loss=new_n,total=new_d,mask="".join(map(str,mask)),minimum_signed_sum=sum(residuals))


def quantities(rows):
    common=Counter()
    minimum=maximum=0
    occupied=set()
    for g,a,b in rows:
        core=a&b
        common.update(core)
        if core:occupied.add(g)
        w,z=sum(a.values()),sum(b.values())
        minimum+=min(w,z)
        maximum+=max(w,z)
    return common,dict(minimum_total=minimum,maximum_total=maximum,common_weight=sum(common.values()),
                       common_edges=len(common),common_groups=len(occupied),records=len(rows),
                       different_options=sum(a!=b for _,a,b in rows))


def measure(rows,core,support,solve):
    a=Counter()
    b=Counter()
    for _,left,right in rows:
        a.update(left)
        b.update(right)
    tables={}
    for name,graph in (("COMMON",core),("ZL_EVA",a),("IT_EVA",b),("SUM",a+b)):
        loss,cert=solve(graph,True)
        mapping={x:y for c in cert for x,y in c["mapping"].items()}
        assert sum(w for (x,y),w in graph.items() if mapping.get(x,x)!=mapping.get(y,y))==loss
        optimal=favorable([numerators((left,right),mapping) for _,left,right in rows])
        tables[name]=dict(training_loss=loss,training_weight=sum(graph.values()),components=cert,
                          selected_world=optimal)
    lower=tables["COMMON"]["training_loss"]
    m=support["maximum_total"]
    best=min(tables,key=lambda k:Fraction(tables[k]["selected_world"]["loss"],tables[k]["selected_world"]["total"]))
    selected=tables[best]["selected_world"]
    assert lower*selected["total"]<=m*selected["loss"]
    return dict(support=support,lower_loss=lower,upper_denominator=m,best_candidate=best,
                attainable_loss=selected["loss"],attainable_denominator=selected["total"],tables=tables)


def classify(cases):
    if all(10*c["lower_loss"]>c["upper_denominator"] for c in cases):
        return "MIXED_READING_NINETY_EXCLUDED"
    if all(10*c["attainable_loss"]<=c["attainable_denominator"] for c in cases):
        return "MIXED_READING_NINETY_CONSTRUCTIBLE"
    return "OPEN_MIXED_READING_DICTIONARY"


def evaluate(groups,rows,audit,checkpoint):
    keys=["FULL",*groups]
    cases={}
    summaries={}
    for g in keys:
        selected=[r for r in rows if r[0]!=g]
        core,s=quantities(selected)
        cases[g]=(selected,core,s)
        summaries[g]=s
    full=summaries["FULL"]
    if full["common_edges"]<50 or full["common_groups"]<20 or any(s["minimum_total"]<100 for s in summaries.values()):
        return dict(outcome="INSUFFICIENT_GUARANTEED_SUPPORT",support=summaries,cases={})
    solve=local.make_solver(audit)
    results={}
    for g in keys:
        results[g]=measure(*cases[g],solve)
        checkpoint(g)
    return dict(outcome=classify(list(results.values())),support=summaries,cases=results)

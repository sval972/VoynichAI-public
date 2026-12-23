"""Exact identifiability of article titles under a supplied one-to-one rule."""
from collections import defaultdict
from src.statistics.marked_line_cutoffs import matching
from src.statistics.expansion_endpoint_codes import assignment


def graphs(queries,headings,audit):
    owners=defaultdict(set)
    for title,words in headings.items():
        for word in words:owners[word].add(title)
    index={w:next(iter(t)) for w,t in owners.items() if len(t)==1}
    out={}
    for panel in ("OPEN","LATE"):
        book={}
        for g,q in queries.items():
            if audit:
                present=set(q[panel])
                book[g]={t for t,words in headings.items() if any(w in present and len(owners[w])==1 for w in words)}
            else:
                book[g]={index[w] for w in q[panel] if w in index}
        out[panel]=book
    gs=sorted(queries)
    out["BOTH"]={g:out["OPEN"][g]&out["LATE"][g] for g in gs}
    out["SHIFTED_BOTH"]={g:out["OPEN"][g]&out["LATE"][gs[(i+1)%len(gs)]] for i,g in enumerate(gs)}
    return out


def forced_edges(edges,audit):
    base=matching(edges,audit)
    forced=[]
    for g,t in base:
        reduced=edges|{g:edges[g]-{t}}
        if len(matching(reduced,audit)) < len(base):
            forced.append((g,t))
    return len(base),sorted(forced)


def measures(edges,audit):
    n=len(edges)
    cardinality,forced=forced_edges(edges,audit)
    extremes={}
    certificates={}
    for name,sign in (("min_correct",-1),("max_correct",1)):
        weights={g:{t:n+1+sign*int(t==g) for t in candidates} for g,candidates in edges.items() if candidates}
        witness,dual=assignment(weights)
        assert len(witness)==cardinality and all(t in edges[g] for g,t in witness.items()) and len(set(witness.values()))==cardinality
        count=sum(t==g for g,t in witness.items())
        if weights:
            assert (n+1)*cardinality+sign*count==len(dual["rows"])*dual["ceiling"]-dual["dual"]
        extremes[name]=count
        certificates[name]=dict(witness=witness,dual=dual)
    ncorrect=sum(g==t for g,t in forced)
    result=dict(articles=n,edges=sum(map(len,edges.values())),eligible_correct=sum(g in cs for g,cs in edges.items()),
                max_assigned=cardinality,forced_total=len(forced),forced_correct=ncorrect,**extremes)
    result["qualified"]=n>=80 and ncorrect>=.25*n and ncorrect>=.9*len(forced)
    result["ambiguous_assignment"]=cardinality>=.50*n and extremes["max_correct"]-extremes["min_correct"]>=.20*n
    return result,dict(forced=forced,extremes=certificates)

"""Can anonymous passage words retrieve the documented entry title?"""
from collections import Counter,defaultdict
from math import log2

WIDTH=64


def windows(bodies):
    return {g:dict(OPEN=words[:WIDTH],LATE=words[-WIDTH:]) for g,words in bodies.items() if len(words)>=2*WIDTH}


def rankings(queries,audit=False):
    ranked={}
    for panel in ("OPEN","LATE"):
        df=Counter(w for q in queries.values() for w in set(q[panel]))
        if audit:
            owners=defaultdict(set)
            for g,q in queries.items():
                for w in q[panel]:owners[w].add(g)
            assert df=={w:len(gs) for w,gs in owners.items()}
        for g,q in queries.items():
            counts=Counter(q[panel])
            # Leave the query article out of document frequency. Given that the
            # type occurs here, smoothing gives denominator df and numerator N.
            scores={w:round(n*log2(len(queries)/df[w]),10) for w,n in counts.items()}
            if audit:
                independent={w:round(q[panel].count(w)*log2(len(queries)/(1+len(owners[w]-{g}))),10) for w in set(q[panel])}
                assert independent==scores
            ranked[g,panel]=scores
    return ranked


def best(scores):
    if not scores:return []
    top=max(scores.values())
    if top<=0:return []
    return sorted(w for w,v in scores.items() if v==top)


def evaluate(queries,ranks,headings):
    # A word must itself identify one title anywhere in the original fitting
    # catalogue, even when a short article was excluded from the paired windows.
    owners=defaultdict(set)
    for g,ws in headings.items():
        for w in set(ws):owners[w].add(g)
    lex={w:next(iter(gs)) for w,gs in owners.items() if len(gs)==1}
    gs=sorted(queries)
    assert len(gs)>=2
    summaries={}
    rows={}
    for panel in ("OPEN","LATE"):
        table={}
        for g in gs:
            scores=ranks[g,panel]
            candidates={w for w in headings[g] if lex.get(w)==g}
            table[g]=dict(ceiling=bool(candidates & set(scores)))
            for mode,permitted in (("BLIND",scores),("CATALOGUE",{w:v for w,v in scores.items() if w in lex})):
                picks=best(permitted)
                owner=lex.get(picks[0]) if len(picks)==1 else None
                disposition=("NO_SIGNAL" if not picks else "TIED" if len(picks)>1 else
                             "CORRECT" if owner==g else "WRONG_TITLE" if owner is not None else "UNIDENTIFIED")
                table[g][mode]=dict(top=picks,owner=owner,status=disposition)
        rows[panel]=table
        for mode in ("BLIND","CATALOGUE"):
            counts=Counter(row[mode]["status"] for row in table.values())
            correct=counts["CORRECT"]
            named=correct+counts["WRONG_TITLE"]
            shifted=[sum(table[g][mode]["owner"]==gs[(i+s)%len(gs)] for i,g in enumerate(gs)) for s in (1,len(gs)//2)]
            summaries[panel+"_"+mode]=dict(n=len(gs),ceiling=sum(r["ceiling"] for r in table.values()),
                statuses=dict(counts),correct=correct,named=named,shifted=shifted,precision=correct/named if named else None,
                qualifies=len(gs)>=80 and correct>=.25*len(gs) and named>0 and correct>=.90*named and max(shifted)<=.05*len(gs))
    return dict(eligible=len(gs),title_count=len(headings),unique_forms=len(lex),panels=summaries),rows

"""Locate recorded word boundaries across all cheapest unspaced character alignments."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from src.statistics import unanchored_reading_code as reading
from src.statistics.page_edit_support import edit_distance


def distances(a,b):
    matrix=[list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        prev=matrix[-1]
        row=[i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+int(x!=y)))
        matrix.append(row)
    return matrix


def possible(a,b,audit):
    n,m=len(a),len(b)
    left=distances(a,b)
    cost=left[n][m]
    if audit:
        reached={(n,m)}
        stack=[(n,m)]
        while stack:
            i,j=stack.pop()
            parents=[]
            if i and left[i-1][j]+1==left[i][j]: parents.append((i-1,j))
            if j and left[i][j-1]+1==left[i][j]: parents.append((i,j-1))
            if i and j and left[i-1][j-1]+int(a[i-1]!=b[j-1])==left[i][j]:
                parents.append((i-1,j-1))
            for node in parents:
                if node not in reached:
                    reached.add(node)
                    stack.append(node)
        rows=[set() for _ in range(n+1)]
        for i,j in reached:
            rows[i].add(j)
    else:
        right=distances(a[::-1],b[::-1])
        rows=[{j for j in range(m+1) if left[i][j]+right[n-i][m-j]==cost} for i in range(n+1)]
    assert all(rows)
    return cost,rows


def width_positions(i,n,m):
    return set(range(max(0,i-max(n-m,0)),min(m,i+max(m-n,0))+1))


def classify(positions,targets):
    if positions<=targets: return "forced"
    if positions.isdisjoint(targets): return "apart"
    return "ambiguous"


def cuts(widths):
    return list(accumulate(widths))[:-1]


def line(words,truth,audit):
    a,b="".join(words),"".join(truth)
    n,m=len(a),len(b)
    cost,rows=possible(a,b,audit)
    source=cuts(list(map(len,words)))
    widths=list(map(len,truth))
    target=cuts(widths)
    target_set=set(target)
    rotations=[set(cuts(widths[j:]+widths[:j])) for j in range(1,len(widths))]
    classes=[classify(rows[p],target_set) for p in source]
    width=sum(classify(width_positions(p,n,m),target_set)=="forced" for p in source)
    rotated=Fraction(sum(rows[p]<=r for p in source for r in rotations),len(rotations))
    extra=None
    if len(words)==len(truth):
        extra=sum(edit_distance(w,t) for w,t in zip(words,truth))-cost
        assert extra>=0
    ranks=[[i+1,p,sorted(rows[p]),classes[i]] for i,p in enumerate(source)]
    counts=Counter(classes)
    return dict(source_cuts=len(source),target_cuts=target,cost=cost,width=width,rotated=[rotated.numerator,rotated.denominator],
                forced=counts["forced"],apart=counts["apart"],ambiguous=counts["ambiguous"],extra=extra,ranks=ranks)


def fold(books,folds,view,index,audit):
    x,y=books['FG_FSG'],books[view]
    keys=sorted(x.keys() & y.keys())
    aligned=defaultdict(Counter)
    for k in keys:
        if folds[k[0]]!=index and len(x[k])==len(y[k]):
            for w,t in zip(x[k],y[k]):
                aligned[w][t]+=1
    mono,_=reading.candidates(aligned,audit)
    code={c:reading.best(tbl) for c,tbl in mono.items()}
    rows=[]
    for k in keys:
        if folds[k[0]]!=index:continue
        raw,truth=x[k],y[k]
        mode="EQUAL" if len(raw)==len(truth) else "UNEQUAL"
        reason=None
        if min(len(raw),len(truth))<2:
            reason="short"
        elif any(c not in code for w in raw for c in w):
            reason="unmapped"
        else:
            words=["".join(code[c] for c in w) for w in raw]
            if not all(words):reason="empty_code_word"
        if reason:
            rows.append(dict(key=k,mode=mode,excluded=reason))
        else:
            rows.append(dict(key=k,mode=mode,**line(words,truth,audit)))
    return rows,code


def summarize(rows,mode):
    usable=[r for r in rows if r["mode"]==mode and "excluded" not in r]
    excluded=Counter(r["excluded"] for r in rows if r["mode"]==mode and "excluded" in r)
    by_group=defaultdict(lambda:[0,0,0,Fraction(0)])
    for r in usable:
        v=by_group[r["key"][0]]
        for i,value in enumerate((r["source_cuts"],r["forced"],r["width"],Fraction(*r["rotated"]))):
            v[i]+=value
    count=sum(r["source_cuts"] for r in usable)
    result=dict(usable=len(usable),excluded=dict(excluded),groups=len(by_group),cuts=count,
                forced=sum(r["forced"] for r in usable),apart=sum(r["apart"] for r in usable),
                ambiguous=sum(r["ambiguous"] for r in usable),width=sum(r["width"] for r in usable),
                zero_edit=sum(r["cost"]==0 for r in usable),rank_conflict=sum((r["extra"] or 0)>0 for r in usable))
    margins={}
    for j,name in ((2,"width"),(3,"rotation")):
        differences=[Fraction(base[1]-base[j],base[0]) for base in by_group.values()]
        avg=sum(differences)/len(differences) if differences else 0
        leave=min([avg]+[(sum(differences)-v)/(len(differences)-1) for v in differences if len(differences)>1])
        margins[name]=(avg,leave)
        result[name+"_gain"]=float(avg)
        result[name+"_least_omission"]=float(leave)
    result["spacing_supported"]=(len(usable)>=100 and count>=300 and len(by_group)>=12 and
                                 margins["rotation"][0]>Fraction(1,5) and margins["rotation"][1]>Fraction(1,10))
    result["character_gain"]=(result["spacing_supported"] and margins["width"][0]>Fraction(1,10) and margins["width"][1]>Fraction(1,20))
    return result

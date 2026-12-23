"""Mask a new word and locate its donor counterpart between previously learned anchors."""
from collections import Counter, defaultdict

from tools.concordance_dictionary import predict
from tools.john_concordance import panel


def near(numerator,denominator):
    return (2*numerator+denominator)//(2*denominator)


def bracket(words,i,donor,dictionary):
    aligned = {j:donor.index(dictionary[w]) for j,w in enumerate(words) if w in dictionary
               and words.count(w)==1 and donor.count(dictionary[w])==1}
    left = max((j for j in aligned if j<i),default=None)
    right = min((j for j in aligned if j>i),default=None)
    if left is None or right is None:
        return None
    lo,hi = aligned[left],aligned[right]
    if hi-lo<2:
        return None
    pos = min(hi-1,max(lo+1,lo+near((i-left)*(hi-lo),right-left)))
    return left,right,lo,hi,pos


def roster(book):
    d,t,pairs,_ = panel(book)
    source,target = defaultdict(set),defaultdict(set)
    fitting_leaves = defaultdict(set)
    for g,a,b in pairs:
        for v in (a,b):
            for w in d[v][1]:
                source[w].add(v)
            for w in t[v][1]:
                target[w].add(v)
                fitting_leaves[w].add(g)
    dictionary = {w:predict(vs,source) for w,vs in target.items()
                  if len(vs)>=3 and len(fitting_leaves[w])>=2}
    first = {}
    counts = Counter()
    for v,(g,words) in sorted(t.items()):
        if g%4==0 or v not in d:
            continue
        donor = d[v][1]
        choices = [key for key,(leaf,_) in t.items() if key!=v and key[0]==v[0] and key in d and leaf%4!=0]
        foil = min(choices,key=lambda k:(abs(len(d[k][1])-len(donor)),abs(k[1]-v[1]),k),default=None)
        for i,w in enumerate(words):
            if w in target:
                continue
            counts["new_occurrences"]+=1
            hit = bracket(words,i,donor,dictionary)
            if hit is None:
                continue
            left,right,lo,hi,pos = hit
            rank = near(i*(len(donor)-1),len(words)-1)
            counts["bracketed"]+=1
            if donor[pos]==donor[rank]:
                continue
            counts["disagreements"]+=1
            bad = bracket(words,i,d[foil][1],dictionary) if foil else None
            first.setdefault(w,dict(id=w,leaf=g,verse=v,slot=i,interpolated=donor[pos],rank=donor[rank],
                                    foil=foil,wrong=d[foil][1][bad[-1]] if bad else None,
                                    inside=lo<rank<hi,target_length=len(words),donor_length=len(donor),
                                    left=left,right=right,lo=lo,hi=hi,pos=pos,absolute=rank))
    rs=list(first.values())
    return rs,dict(counts,types=len(rs),leaves=len({r["leaf"] for r in rs}),
                   inside=sum(r["inside"] for r in rs))


if __name__=="__main__":
    for b in ("01","05"):
        print(b,roster(b)[1])

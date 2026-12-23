"""Exact local tests of a nonerasing type-to-string transcription correspondence."""
from collections import Counter
from math import gcd


class Limit(Exception):
    pass


def equations(pairs,spaces):
    out=[]
    for left,right in pairs:
        if spaces:
            if len(left)!=len(right):return None
            out.extend(zip(left,right))
        else:out.append(("".join(left),"".join(right)))
    return list(dict.fromkeys(out))


def valid(eqs,mapping,maxlen):
    return all(v and (maxlen is None or len(v)<=maxlen) for v in mapping.values()) and all(
        "".join(mapping[c] for c in p)==q for p,q in eqs)


def solve(pairs,spaces,maxlen,audit=False,cap=200000):
    eqs=equations(pairs,spaces)
    if eqs is None:return dict(status="NO",reason="word_counts",nodes=0)
    if not eqs:return dict(status="NO_CONTROL",nodes=0)
    if any(len(p)>len(q) or (maxlen and len(p)*maxlen<len(q)) for p,q in eqs):
        return dict(status="NO",reason="lengths",nodes=0)
    if len(set(p for p,q in eqs))!=len(eqs):
        return dict(status="NO",reason="inconsistent_repeated_input",nodes=0)
    if sum(len(p)+1 for p,q in eqs)>800:return dict(status="CENSORED_LENGTH",nodes=0)
    nodes=0
    def visit():
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise Limit()
    try:
        solution=by_lengths(eqs,maxlen,visit) if audit else by_prefix(eqs,maxlen,visit)
    except Limit:return dict(status="CENSORED",nodes=nodes)
    if solution is None:return dict(status="NO",reason="exhaustive",nodes=nodes)
    assert valid(eqs,solution,maxlen)
    return dict(status="YES",mapping=dict(sorted(solution.items())),nodes=nodes)


def by_prefix(eqs,maxlen,visit):
    eqs=sorted(eqs,key=lambda a:(len(a[1])-len(a[0]),len(a[0]),a))
    mapping={}
    def extend(level,i,j):
        visit()
        if level==len(eqs):return dict(mapping)
        p,q=eqs[level]
        if i==len(p):
            return extend(level+1,0,0) if j==len(q) else None
        c=p[i];rest=p[i:]
        needed=sum(len(mapping[w]) if w in mapping else 1 for w in rest)
        spare=len(q)-j-needed
        if spare<0:return None
        if c in mapping:
            t=mapping[c]
            return extend(level,i+1,j+len(t)) if q.startswith(t,j) else None
        high=1+spare//rest.count(c)
        if maxlen:high=min(high,maxlen)
        for n in range(1,high+1):
            mapping[c]=q[j:j+n]
            found=extend(level,i+1,j+n)
            del mapping[c]
            if found is not None:return found
        return None
    return extend(0,0,0)


def by_lengths(eqs,maxlen,visit):
    # For any vector of symbol lengths, the target strings determine every image.
    counts=[Counter(p) for p,q in eqs]
    symbols=sorted(set().union(*counts),key=lambda c:(-sum(t[c]>0 for t in counts),-sum(t[c] for t in counts),c))
    bounds={c:min(1+(len(q)-len(p))//t[c] for (p,q),t in zip(eqs,counts) if t[c]) for c in symbols}
    if maxlen:bounds={c:min(maxlen,b) for c,b in bounds.items()}
    lengths={}
    def assign(i):
        visit()
        known={}
        for (p,q),t in zip(eqs,counts):
            unknown={c:n for c,n in t.items() if c not in lengths}
            rem=len(q)-sum(n*lengths[c] for c,n in t.items() if c in lengths)
            if not sum(unknown.values())<=rem<=sum(n*bounds[c] for c,n in unknown.items()):return None
            divisor=gcd(*(n for c,n in unknown.items() if bounds[c]>1))
            if divisor and (rem-sum(unknown.values()))%divisor:return None
            j=0
            for c in p:
                if c not in lengths:break
                w=q[j:j+lengths[c]]
                if known.setdefault(c,w)!=w:return None
                j+=lengths[c]
        if i==len(symbols):return known
        c=symbols[i]
        for n in range(1,bounds[c]+1):
            lengths[c]=n;answer=assign(i+1);del lengths[c]
            if answer is not None:return answer
        return None
    return assign(0)


def compare_world(pairs,controls,audit):
    result={}
    sets=[("TARGET",[pairs]),("CONTEXT",controls),("JOINT",[*controls,pairs])]
    for scope,items in sets:
        for direction in ("FG_TO_EVA","EVA_TO_FG"):
            seq=items if direction=="FG_TO_EVA" else [(b,a) for a,b in items]
            for space in (True,False):
                for bound in (1,None):
                    key="/".join((scope,direction,"WORDS" if space else "JOINED","ONE" if bound else "VARIABLE"))
                    result[key]=solve(seq,space,bound,audit)
    return result

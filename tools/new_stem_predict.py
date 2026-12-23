"""Historical pilot only. Never accesses a word identity, expansion label or site key."""
from collections import defaultdict

def routes(a,b):
    n=len(b)-len(a)+1
    if n in (2,3,4):
        for i in range(len(a)):
            if a[:i]==b[:i] and a[i+1:]==b[i+n:]:
                yield i,(a[i],b[i:i+n])

def fit(records):
    forms=set(tuple(r['w']) for r in records)
    short=defaultdict(list)
    att=defaultdict(set)
    for w in forms:
        for i in range(len(w)):
            short[w[:i],w[i+1:]].append((w,i))
    for long in forms:
        for span in (2,3,4):
            for i in range(len(long)-span+1):
                for s,j in short[long[:i],long[i+span:]]:
                    if len(s)>=3:
                        att[s[j],long[i:i+span]].add((s,j))
    return att

def lev(x,y):
    prev=list(range(len(y)+1))
    for i,c in enumerate(x,1):
        curr=[i]
        for j,d in enumerate(y,1):
            curr.append(min(prev[j]+1,curr[-1]+1,prev[j-1]+(c!=d)))
        prev=curr
    return prev[-1]

def decide(scores, minimum):
    if len(scores)!=3:
        raise ValueError("Expected three candidates")
    order=sorted(range(len(scores)), key=lambda i: -scores[i])
    best,next_=scores[order[0]],scores[order[1]]
    return order[0] if best>=minimum and best>=2*next_+1 else None

def predict(att, query, offer):
    a=tuple(query)
    vals={name:[] for name in ('rewrite','copy','frequency','affix')}
    for cand in offer:
        b=tuple(cand['w'])
        if type(cand['n']) is not int or cand['n']<1:
            raise ValueError("Invalid attestation count")
        rewrite=copy=affix=0
        for i,rule in routes(a,b):
            examples=att.get(rule,set())
            rewrite=max(rewrite,len({s for s,_ in examples}))
            if examples:
                d=min(lev(a[:i],s[:j])+lev(a[i+1:],s[j+1:]) for s,j in examples)
                copy=max(copy,max(0,6-d))
            site=(i==0,i==len(a)-1)
            if any(site):
                affix=max(affix,len({s for s,j in examples if (j==0,j==len(s)-1)==site}))
        for name,value in [('rewrite',rewrite),('copy',copy),('frequency',cand['n']),('affix',affix)]:
            vals[name].append(value)
    return {name:decide(values,3) for name,values in vals.items()}

if __name__=='__main__':
    records=[{'w':w,'n':1} for x in [1,2,3,4] for w in ([x,7,9],[x,6,8,9])]
    a=fit(records)
    offer=[{'w':[5,6,8,9],'n':1},{'w':[5,8,6,9],'n':1},{'w':[5,6,6,9],'n':1}]
    p=predict(a,[5,7,9],offer)
    assert p==dict(rewrite=0,copy=0,frequency=None,affix=None)
    assert not any(x is not None for x in predict(a,[5,111,9],offer).values())
    assert decide([3,3,1],3) is None and decide([3,1,1],3)==0
    print('synthetic expansion, absent rule and ambiguity checks passed')

"""Administrative address sets and coupled convention bounds, no file authority."""
from collections import Counter
from itertools import product
RULES=('id','all','prose')
VIEWS=('IT','ZL')
LEVELS=('global','panel','free')
MEASURES=('IT','ZL','both','common','ordinary_common')

def answers(rows,n,rule):
    if not rows:return None
    if rule=='id':return {a for a in rows if a[0]==n}
    v=[(j,kind) for j,kind in rows if rule=='all' or kind in ('P0','P1')]
    seen=0
    for number,qty in sorted(Counter(j for j,k in v).items()):
        if seen<n<=seen+qty:return {r for r in v if r[0]==number}
        seen+=qty
    return set()

def other(rows,n,rule):
    if not rows:return None
    hits=set()
    for j,t in rows:
        def allows(kind):return rule!='prose' or kind in {'P0','P1'}
        if rule=='id':
            if n==j:hits.add((j,t))
        elif allows(t):
            lo=sum(a<j and allows(b) for a,b in rows)
            hi=sum(a<=j and allows(b) for a,b in rows)
            if lo<n<=hi:hits.add((j,t))
    return hits

def how(ans):
    if ans is None:return 'missing'
    return ('unmatched','unique','ambiguous')[min(2,len(ans))]

def classify(x,y):
    a,b=how(x),how(y)
    i=a=='unique'
    j=b=='unique'
    same=i and j and x==y
    return (a,b),dict(IT=i,ZL=j,both=i and j,common=same,
                       ordinary_common=same and next(iter(x))[1] in ('P0','P1'))

def envelope(panels,sheets,success,level):
    # Independent choice per component. In panel and reference models each component
    # lies wholly on a sheet. Sheet minima/maxima therefore combine by OR within it.
    def bounds(indices):
        return [sum(f(sum(success[i][r] for i in indices if labels[i]==k)
                      for r in RULES) for k in {labels[i] for i in indices}) for f in (min,max)]
    labels=dict(global_=[0]*len(panels),panel=panels,free=list(range(len(panels))))[
        'global_' if level=='global' else level]
    counts=bounds(range(len(panels)))
    if level=='global':
        v=[len({sheets[i] for i,x in enumerate(success) if x[r]}) for r in RULES]
        return counts,[min(v),max(v)]
    by=[bounds([i for i,h in enumerate(sheets) if h==k]) for k in set(sheets)]
    return counts,[sum(u>0 for u in v) for v in zip(*by)]

def joint(queries,bank):
    summary={}
    hits=[]
    p=[a for a,b,h in queries]
    h=[k for a,b,k in queries]
    assert all(len({y for x,y in zip(p,h) if x==v})==1 for v in p)
    for panel,num,sheet in queries:
        z={}
        for rule in RULES:
            pair=[]
            for view in VIEWS:
                v=bank[view,panel]
                x=answers(v,num,rule)
                assert x==other(v,num,rule)
                pair.append(x)
            z[rule]=classify(*pair)
        hits.append(z)
    for r in RULES:
        counts=Counter('/'.join(x[r][0]) for x in hits)
        rates={key:[sum(x[r][1][key] for x in hits),len({s for x,s in zip(hits,h) if x[r][1][key]})] for key in MEASURES}
        assert sum(counts.values())==len(hits)
        summary[r]=dict(states=counts,success=rates)
    limits={}
    for level in LEVELS:
        cap={k:envelope(p,h,[{r:x[r][1][k] for r in RULES} for x in hits],level) for k in MEASURES}
        verify(p,h,hits,level,cap)
        limits[level]=cap
    return dict(rules=summary,bounds=limits)

def verify(p,h,hits,level,cap):
    choices=[['book']*len(p),p,list(range(len(p)))][LEVELS.index(level)]
    low={k:[len(p)+1,len(p)+1] for k in MEASURES}
    high={k:[0,0] for k in MEASURES}
    codes=sorted(set(choices))
    for vector in product(RULES,repeat=len(codes)):
        pick=dict(zip(codes,vector))
        z=[a[pick[c]][1] for a,c in zip(hits,choices)]
        for k in MEASURES:
            idx=[j for j,item in enumerate(z) if item[k]]
            m=[len(idx),len(set(map(h.__getitem__,idx)))]
            low[k]=list(map(min,m,low[k]))
            high[k]=list(map(max,m,high[k]))
    for k in MEASURES:assert tuple(map(list,zip(low[k],high[k])))==cap[k]

def test():
    # First two queries have conflicting optima within a panel. Third prefers PROSE.
    p=['a','a','b']
    h=['x','x','y']
    n=0
    for bits in product((0,1),repeat=9):
        z=[dict(zip(RULES,bits[j:j+3])) for j in range(0,9,3)]
        for level,ids in zip(LEVELS,[[0,0,0],[0,0,1],[0,1,2]]):
            vals=[]
            for v in product(RULES,repeat=1+max(ids)):
                indices=[i for i in range(3) if z[i][v[ids[i]]]]
                vals.append((len(indices),len({h[i] for i in indices})))
            assert envelope(p,h,z,level)==tuple([min(x),max(x)] for x in zip(*vals))
            n+=1
    evidence=[dict(zip(RULES,z)) for z in ((1,0,0),(0,1,0),(0,0,1))]
    assert [envelope(p,h,evidence,l)[0][1] for l in LEVELS]==[1,2,3]
    assert how(answers([],1,'id'))=='missing'
    assert how(answers([(2,'P0')],1,'id'))=='unmatched'
    assert how(answers([(2,'P0'),(2,'L0')],1,'all'))=='ambiguous'
    print(n,'coupled bounds')
if __name__=='__main__':test()

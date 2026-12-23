"""All optimal literal paths. Endpoints are zero-based character indices."""
from itertools import accumulate,product

def spans(words):
    ends=list(accumulate(map(len,words)))
    return [(a,b-1) for a,b in zip([0]+ends,ends)]

def grid(a,b,s):
    d=[list(range(len(b)+1))]
    for i,x in enumerate(a):
        row=[i+1]
        old=d[-1]
        for j,y in enumerate(b):
            row.append(min(old[j]+(x!=y)*s,old[j+1]+1,row[j]+1))
        d.append(row)
    return d

def forced(a,b,s):
    # Every path must consume source character i by exactly one edge.
    f=grid(a,b,s)
    r=grid(a[::-1],b[::-1],s)
    total=f[-1][-1]
    shared={}
    for i,x in enumerate(a):
        pre=f[i]
        after=r[len(a)-i-1][::-1]
        if any(u+v+1==total for u,v in zip(pre,after)):continue
        js=[j for j,y in enumerate(b) if pre[j]+s*(x!=y)+after[j+1]==total]
        if not js:raise ValueError
        if len(js)==1:shared[i]=js[0]
    return shared,f,r

def possible(a,b,s,steps,f,r):
    # Require all distinct endpoint diagonals simultaneously in order.
    i=j=t=0
    for u,v in sorted(steps):
        if u<i or v<j:return False
        if i==j==0:t=f[u][v]
        elif u>i or v>j:t+=grid(a[i:u],b[j:v],s)[-1][-1]
        t+=s*(a[u]!=b[v])
        i,j=u+1,v+1
    return t+r[len(a)-i][len(b)-j]==f[-1][-1]

def match(A,B,s,old):
    a,b=''.join(A),''.join(B)
    d,f,r=forced(a,b,s)
    x,y=spans(A),spans(B)
    pairs={uv:j for j,uv in enumerate(y)}
    m={i:pairs[d[l],d[h]] for i,(l,h) in enumerate(x)
       if l in d and h in d and (d[l],d[h]) in pairs}
    windows={(i,j) for i,j in m.items() if m.get(i+1)==j+1}
    some=set()
    for k in old:
        if (k,k) in windows:continue
        steps={v for i in (k,k+1) for v in zip(x[i],y[i])}
        if possible(a,b,s,steps,f,r):some.add(k)
    return windows,some

def both(A,B,s,old):
    windows,some=match(A,B,s,old)
    w,z=match(B,A,s,old)
    if {(j,i) for i,j in w}!=windows or some!=z:raise ValueError
    return windows,some

def enumerate_min(a,b,s):
    # No recurrence, visit every path, record combined edge sets.
    paths=[]
    def visit(i,j,edges,c):
        if i==len(a) and j==len(b):paths.append((c,edges))
        if i<len(a):visit(i+1,j,edges,c+1)
        if j<len(b):visit(i,j+1,edges,c+1)
        if i<len(a) and j<len(b):visit(i+1,j+1,edges|{(i,j)},c+s*(a[i]!=b[j]))
    visit(0,0,set(),0)
    best=min(c for c,p in paths)
    return [p for c,p in paths if c==best]

def partitions(a):
    for mask in product([0,1],repeat=len(a)-1):
        w=[a[0]]
        for t,x in zip(mask,a[1:]):
            if t:w.append(x)
            else:w[-1]+=x
        yield w

def check():
    n=0
    strings=[''.join(x) for k in range(1,5) for x in product('ab',repeat=k)]
    for a,b,s in product(strings,strings,[1,2]):
        paths=enumerate_min(a,b,s)
        assert set(forced(a,b,s)[0].items())==set.intersection(*paths)
        for A,B in product(partitions(a),partitions(b)):
            old=set(range(len(A)-1)) if len(A)==len(B) else set()
            W,H=match(A,B,s,old)
            hits=set()
            any_old=set()
            for i,j in product(range(len(A)-1),range(len(B)-1)):
                first=(sum(map(len,A[:i])),sum(map(len,B[:j])))
                last=(first[0]+len(A[i])-1,first[1]+len(B[j])-1)
                step=(last[0]+1,last[1]+1)
                end=(last[0]+len(A[i+1]),last[1]+len(B[j+1]))
                ok=[{first,last,step,end}<=p for p in paths]
                if all(ok):hits.add((i,j))
                elif any(ok) and i==j and i in old:any_old.add(i)
            assert W==hits and H==any_old
            n+=1
    for s in (1,2):
        assert both(['ab','c','d'],['a','bc','d'],s,{0,1})==(set(),set())
        assert both(['ab','c','d'],['a','b','c','d'],s,set())[0]=={(1,2)}
        assert both(['a','a'],['a','aa'],s,{0})==(set(),set())
        assert both(['ab','c'],['a'+'z'*30+'b','c'],s,{0})==({(0,0)},set())
        assert both(['aa','b'],['aaa','b'],s,{0})==(set(),{0})
        assert both(['ab','c','d','e','f'],['a','b','c','d','ef'],s,set())[0]=={(1,2)}
    assert both(['a','b'],['c','b'],1,{0})==({(0,0)},set())
    assert both(['a','b'],['c','b'],2,{0})==(set(),{0})
    # Actual first unit renders a/ab, second bc/c. The unique character path
    # matches the middle b across true unit ownership and maps the cut wrongly.
    assert enumerate_min('abc','abc',1)==[{(0,0),(1,1),(2,2)}]
    assert both(['a','bc'],['ab','c'],1,{0})==(set(),set())
    print(n,'exhaustive partitioned comparisons')

if __name__=='__main__':
    assert __debug__
    check()

"""H. Artificial joint histories, integer selection and support bounds."""
from itertools import product
from fractions import Fraction as Q

def history():
    atoms=list(product(range(2),repeat=2))
    d={k:sum((p if k[0] else 1-p)*(p if k[1] else 1-p)/2 for p in (Q(1,4),Q(3,4))) for k in atoms}
    direct={(a,b):Q(5 if a==b else 3,16) for a,b in atoms}
    assert d==direct
    # A separate agreement requirement on the rest of the line.
    selected={k:v*(Q(1,5) if k[0]==k[1] else 1) for k,v in d.items()}
    def rd(v):
        return v[1,1]/(v[1,0]+v[1,1])-v[0,1]/(v[0,0]+v[0,1])
    assert rd(d)==Q(1,4) and rd(selected)==Q(-1,2)
    return d,selected

def bounds():
    # M rows with same letters, N different letters on same-width lines.
    def table(M,N,k,j):return ((M-k,k),(N-j,j))
    for m,n in product(range(1,5),repeat=2):
        worlds=[(sum(b[:m]),sum(b[m:])) for b in product(range(2),repeat=m+n)]
        for lo in range(m+1):
            for hi in range(lo,m+1):
                vals=[Q(j,n)-Q(k,m) for k,j in worlds if lo<=k<=hi]
                assert min(vals)==-Q(hi,m) and max(vals)==1-Q(lo,m)
    for m,n,lo,hi in [(749,217,74,74),(539,197,80,539),(1288,414,154,613)]:
        print(table(m,n,hi,0),table(m,n,lo,n),-Q(hi,m),1-Q(lo,m))
    assert 217==119+41+27+30 and 197==103+41+24+29 and 217+197+109==523
    # Find extrema over a nine-letter strict fixture, both with >=2 separators.
    v=[set(i for i,b in enumerate(x,1) if b) for x in product(range(2),repeat=8) if sum(x)>=2]
    w={len((a^b)&{4,5})-len((a^b)&{1,8}) for a,b in product(v,repeat=2)}
    assert w==set(range(-2,3))
if __name__=='__main__':
    print(history())
    bounds()

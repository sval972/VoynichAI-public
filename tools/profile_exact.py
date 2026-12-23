"""Pure rational estimability on explicitly supplied designs. No input adapter."""
from fractions import Fraction as F
from math import gcd
from itertools import combinations,permutations,product
from functools import reduce

def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))

def subtract(x,y,t):
    return [a-t*b for a,b in zip(x,y,strict=True)]

class Span:
    """Independent row representations and a right-null certificate if representation fails."""
    def __init__(self,rows,n):
        self.x=tuple(tuple(r) for r in rows)
        self.n=n
        self.piv=[]
        for i,r in enumerate(self.x):
            v,w=self.reduce(r)
            if not any(v):continue
            j=next(k for k,z in enumerate(v) if z)
            v0=v[j]
            w[i]-=1
            self.piv.append((j,[x/v0 for x in v],[-x/v0 for x in w]))
        assert len(self.piv)==integer_rank(self.x)

    def reduce(self,r):
        assert len(r)==self.n and all(type(t) in (int,F) for t in r)
        u=list(map(F,r))
        w=[F(0)]*len(self.x)
        for j,v,coef in self.piv:
            if u[j]:
                w=subtract(w,coef,-u[j])
                u=subtract(u,v,u[j])
        return u,w

    def certificate(self,r):
        u,w=self.reduce(r)
        if not any(u):
            assert all(sum(self.x[i][j]*z for i,z in enumerate(w))==y for j,y in enumerate(r))
            return True,tuple(w)
        # Evaluate residual on a nonzero free coordinate. Backsolve all pivot equations.
        d=[F(0)]*self.n
        k=next(j for j,v in enumerate(u) if v)
        d[k]=1/u[k]
        for j,v,_ in reversed(self.piv):d[j]=-dot(d,v)
        assert all(dot(x,d)==0 for x in self.x) and dot(r,d)==1
        return False,tuple(d)

def integer_rank(xs):
    """Rightmost pivot with primitive integer rows. No floating-point tolerance."""
    stack=[]
    for x in xs:
        l=1
        for j in x:
            l=(l*j.denominator)//gcd(l,j.denominator)
        stack.append([int(y*l) for y in x])
    rank=0
    while stack:
        j=max((k for r in stack for k,y in enumerate(r) if y),default=-1)
        if j<0:break
        row=stack.pop(next(i for i,x in enumerate(stack) if x[j]))
        rank+=1
        for i,r in enumerate(stack):
            if not r[j]:continue
            v=[b*row[j]-a*r[j] for a,b in zip(row,r,strict=True)]
            g=reduce(gcd,v,0) or 1
            stack[i]=[a//g for a in v]
    return rank

def minor_rank(rows,n):
    """Small independent Leibniz expansion."""
    def det(M):
        total=0
        for pi in permutations(range(len(M))):
            a=(-1)**sum(i>j for i,j in combinations(pi,2))
            for i,j in enumerate(pi):a*=M[i][j]
            total+=a
        return total
    for k in range(min(len(rows),n),0,-1):
        for ix in combinations(rows,k):
            for cols in combinations(range(n),k):
                if det([[r[j] for j in cols] for r in ix]):return k
    return 0

def synthetic():
    checks=0
    for m in range(4):
        for bits in product(range(2),repeat=3*m):
            rows=[bits[k:k+3] for k in range(0,3*m,3)]
            span=Span(rows,3)
            initial=minor_rank(rows,3)
            assert len(span.piv)==initial
            for c in ((1,-1,0),(0,1,-1),(-1,0,1),(1,1,1),(0,0,0)):
                assert span.certificate(c)[0]==(minor_rank(rows+[c],3)==initial)
                checks+=1
    # Half-integer row weights.
    x=[(1,1,0),(1,0,1),(0,1,1)]
    assert Span(x,3).certificate((1,0,0))==(True,(F(1,2),F(1,2),F(-1,2)))
    print('tiny contrasts verified',checks)

def fixtures():
    # U and V are fixed attributes, two labels each. A profile may have several owners.
    cells=('00','01','10','11')
    def additive(p):return tuple(int(p[i]==k) for i in (0,1) for k in '01')
    def full(p):return tuple(int(p==c) for c in cells)
    def contrast(code):return subtract(code('00'),code('10'),1)
    def ask(bank,drop=(),code=additive):
        present=sorted({p for h in bank if h not in drop for p in bank[h]})
        x=[code(p) for p in present]
        a=contrast(code)
        ok,w=Span(x,len(a)).certificate(a)
        assert ok==(integer_rank(x)==integer_rank(x+[a]))
        return ok

    # Same marginal sheet counts, three memberships in one sheet versus two double sheets.
    triple={'a':['00','01','11'],'b':['10']}
    two={'a':['00','10'],'b':['01','11']}
    assert ask(triple) and ask(two)
    assert not ask(triple,['a']) and ask(triple,['b'])
    assert all(ask(two,[h]) for h in two)
    # Under interactions, the same fixed-level contrast needs its own two cells.
    assert not ask(two,['a'],full) and ask(two,['b'],full)
    # The direct contrast can be recovered by extrapolation with one cell absent.
    miss={'a':['01'],'b':['11'],'c':['10']}
    assert ask(miss) and not ask(miss,code=full)
    assert not ask(miss,['a']) and ask(miss,['c'])
    # Replicates and shared sheets. Each profile has two sheets, all in one gathering.
    doubled={'g1':['00','10','00'],'g2':['00','10'],'h1':['01']}
    assert all(ask(doubled,[h]) for h in doubled)
    assert not ask(doubled,['g1','g2'])
    assert [t for t in combinations(doubled,2) if not ask(doubled,t)]==[('g1','g2')]
    # An intercept per sheet can erase a contrast visible between sheets.
    for bank,target in [({'a':['00'],'b':['10']},False),({'a':['00','10']},True)]:
        m=[additive(p)+tuple(int(t==h) for t in bank) for h in bank for p in bank[h]]
        c=tuple(contrast(additive))+(0,)*len(bank)
        assert Span(m,len(c)).certificate(c)[0]==target
    # Fixed disjoint representatives need not exist for contrasts on a shared sheet.
    assert ask({'a':['00','10']},code=full)
    print('missing-cell, shared-sheet, double deletion and block fixtures passed')

if __name__=='__main__':
    assert __debug__
    synthetic()
    fixtures()

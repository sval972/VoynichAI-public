"""Exact field arithmetic for aggregate mixture constructions. No external inputs."""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from functools import total_ordering

# Selected table, nonempty size, q and joint intervals, then two proposed Q,J,X.
EXAMPLES = {
    'ZL': ((492,294,58,184),4995,(951,1030),(723,728),((1030,723,2675),(1030,723,2000))),
    'IT': ((1785,1118,165,475),12645,(2079,2798),(1569,1600),((2402,1569,6000),(2232,1569,5000)))
}


def quadratic(t):
    assert t>0 and any(isqrt(k)**2!=k for k in (t.numerator,t.denominator))

    @total_ordering
    class Field:
        # p + q sqrt(t)
        def __init__(self,p=0,q=0):
            if isinstance(p,Field):
                self.p,self.q = p.p,p.q
            else:
                self.p,self.q = F(p),F(q)

        def __add__(self,y):
            y = Field(y)
            return Field(self.p+y.p,self.q+y.q)

        __radd__ = __add__

        def __neg__(self):
            return Field(-self.p,-self.q)

        def __sub__(self,y):
            return self+(-y)

        def __rsub__(self,y):
            return -self+y

        def __mul__(self,y):
            y = Field(y)
            return Field(self.p*y.p+self.q*y.q*t,self.p*y.q+self.q*y.p)

        __rmul__ = __mul__

        def __truediv__(self,y):
            y = Field(y)
            v = y.p*y.p-t*y.q*y.q
            return self*Field(y.p/v,-y.q/v)

        def __rtruediv__(self,y):
            return Field(y)/self

        def __eq__(self,y):
            z = self-y
            return z.p==z.q==0

        def __lt__(self,y):
            z = self-y
            if z.q==0:
                return z.p<0
            if z.q>0:
                return z.p<0 and z.p*z.p>z.q*z.q*t
            return z.p<=0 or z.p*z.p<z.q*z.q*t

        def show(self,k=6):
            # Floor exactly by bisection, for presentation only.
            a,b = 0,10**k
            assert self>=0
            while self*10**k>=b:
                b *= 2
            while b-a>1:
                m = (a+b)//2
                if self*10**k<m:
                    b = m
                else:
                    a = m
            assert a<=self*10**k<a+1
            return str(a//10**k)+'.'+str(a%10**k).zfill(k)
    return Field


def gaussian(rows,totals):
    # Independent solve for actual prior probabilities using normalized rows.
    m = [list(r)+[x] for r,x in zip(zip(*rows),totals)]
    for k in range(4):
        i = next(i for i in range(k,4) if m[i][k]!=0)
        m[k],m[i] = m[i],m[k]
        m[k] = [v/m[k][k] for v in m[k]]
        for j in range(4):
            if j!=k:
                m[j] = [v-m[j][k]*u for v,u in zip(m[j],m[k])]
    return [r[-1] for r in m]


def witness(name,data,c):
    target,n,qs,js,examples = data
    d,x,b,a = target
    Q,J,X = examples[c-1]
    D,B = n-X-Q,Q-J
    source = (D,X,B,J)
    assert qs[0]<=Q<=qs[1] and js[0]<=J<=js[1] and all(i>=j for i,j in zip(source,target))
    t = F(16*d*a,25*x*b*c)
    R = quadratic(t)
    H = R(0,1)
    assert H>1 and H*H==t
    u,v = H*x*5/(8*d),H*b*5/(8*d)
    # 00 masses via the tensor inverse of the two two-point designs.
    P,L,T = X/u,B/v,J/(c*u*v)
    W = [(16*D-4*P-4*L+T)/9,(-4*D+4*P+L-T)/9,
         (-4*D+P+4*L-T)/9,(D-P-L+T)/9]
    rows = [(R(1),U,V,c*U*V) for U,V in [(u,v),(4*u,v),(u,4*v),(4*u,4*v)]]
    prob = [[z/sum(r) for z in r] for r in rows]
    prior = [w*sum(r)/n for w,r in zip(W,rows)]
    assert min(prior)>0 and sum(prior)==1
    assert all(sum(p)==1 and p[0]*p[3]==c*p[1]*p[2] for p in prob)
    assert gaussian(prob,[R(k)/n for k in source])==prior
    contributions = [[n*m*z for z in row] for m,row in zip(prior,prob)]
    assert tuple(map(sum,zip(*contributions)))==source
    needed = [F(4*d,5),0,0,F(d,5)]
    assert all(w>q for w,q in zip(W,needed))
    sel = [[q/w/f for f in (1,H,H,1)] for q,w in zip(needed,W)]
    def verify(s,bound):
        assert all(0<=min(v)<=max(v)<=1 and max(v)<=bound*min(v) for v in s)
        assert [sum(z[i]*p[i] for z,p in zip(contributions,s)) for i in range(4)]==list(target)
    verify(sel,H)
    # Give the two formerly dropped contexts equal positive retention.
    # Compensate in low-low only. Check strict positivity even very near H.
    for e in (F(1,100),F(1,10**7)):
        delta = e/10**5
        new = [p.copy() for p in sel]
        for i in range(4):
            new[1][i] = new[2][i] = R(delta)
            new[0][i] -= delta*(contributions[1][i]+contributions[2][i])/contributions[0][i]
        assert min(map(min,new))>0
        verify(new,H+e)
    assert 5*v*X-4*u*v*D!=F(J,c)
    print(name,c,'H floor',H.show(9),'W',*(z.show(4) for z in W))
    print('prior',*(z.show() for z in prior),'max retention',sel[0][0].show(),sel[3][0].show())


def small():
    def odds(row):
        return F(row[0]*row[3],row[1]*row[2])
    tested = 0
    # Enumerate actual prior weights, cell preferences and complete drops.
    choices = [(0,)*4,*product((1,2),repeat=4)]
    for c,odds1,odds2,weights in product((1,2),product((1,4),repeat=2),
                                          product((1,4),repeat=2),((1,1),(2,5))):
        rows = []
        for (u,v),w in zip((odds1,odds2),weights):
            row = (1,u,v,c*u*v)
            rows.append([F(w*k,sum(row)) for k in row])
        for r,s in product(choices,repeat=2):
            if not any(r+s):
                continue
            selected = [(a*i+b*j)/2 for a,b,i,j in zip(*rows,r,s)]
            h = max(F(max(z),min(z)) for z in (r,s) if any(z))
            assert 16*odds(selected)<=h*h*25*c
            tested += 1
    # Drop one of two independent contexts. Within H=1, pooled h=17/2.
    pooled = tuple(1+z for z in (1,4,4,16))
    assert odds(pooled)==F(34,25) and F(max(pooled),min(pooled))==F(17,2)
    # Equal independent contexts with opposite preferences H=2, pooled h=1.
    assert tuple(a+b for a,b in zip((2,1,1,2),(1,2,2,1)))==(3,)*4
    print('small mixtures',tested)


if __name__=='__main__':
    assert __debug__
    small()
    for label,example in EXAMPLES.items():
        for cap in (1,2):
            witness(label,example,cap)

"""C. Exact common-mean examples and two deterministic non-rejection checks."""
from fractions import Fraction as Q
from math import sqrt, erf, exp, pi, fsum

def require(x):
    if not x:
        raise AssertionError

def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))

def mul(S,w):
    return [dot(r,w) for r in S]

def invprod(S,b):
    A=[[Q(x) for x in r]+[Q(t)] for r,t in zip(S,b,strict=True)]
    for j in range(len(A)):
        d=A[j][j]
        require(d>0)
        A[j]=[x/d for x in A[j]]
        for i,r in enumerate(A):
            if i!=j:
                A[i]=[x-r[j]*z for x,z in zip(r,A[j])]
    ans=[r[-1] for r in A]
    require(mul(S,ans)==list(b))
    return ans

def normalize(w):
    return [x/sum(w) for x in w]

def weights(S):
    return normalize(invprod(S,[1]*len(S)))

def block(a,b,z):
    return [[a,z],[z,b]]

def pairs(P,R):
    return [s+[0,0] for s in P]+[[0,0]+s for s in R]

def diag(v):
    return [[int(i==j)*d for j in range(len(v))] for i,d in enumerate(v)]

def n3(r,a):
    # Integral of the displaced standard trivariate normal over a radius-r ball.
    Phi=lambda z:(1+erf(z/sqrt(2)))/2
    phi=lambda z:exp(-.5*z*z)/sqrt(2*pi)
    if a==0:
        return erf(r/sqrt(2))-2*r*phi(r)
    return Phi(r-a)+Phi(r+a)-1+(phi(r+a)-phi(r-a))/a

def mixture(r,lam):
    # Conditional central chi-square CDFs by incomplete-gamma recurrence.
    z=r*r/2
    mass=exp(-lam/2)
    tail=2*sqrt(z/pi)*exp(-z)
    G=erf(sqrt(z))-tail
    terms=[]
    for j in range(200):
        terms.append(mass*G)
        mass*=lam/(2*j+2)
        ratio=lam/(2*j+4)
        if ratio<1 and mass/(1-ratio)<1e-13:
            return fsum(terms)
        tail*=z/(j+1.5)
        G-=tail
    raise AssertionError

def cutoff(cdf):
    l,r=0.,10.
    for _ in range(65):
        m=(l+r)/2
        if cdf(m,0)<.95:
            l=m
        else:
            r=m
    return (l+r)/2

def main():
    I=diag([1]*4)
    unequal=diag([1,4,1,4])
    common=[[v+1 for v in row] for row in I]
    P=block(1,1,Q(1,2))
    S=pairs(P,P)
    T=pairs(block(2,5,1),block(5,8,4))
    direction=[-3,-1,1,3]
    for name,A in [('ind',I),('unequal',unequal),('shared',common),('paired',S),('repeats',T)]:
        gls=weights(A)
        naive=normalize([Q(1,r[i]) for i,r in enumerate(A)])
        parts=[]
        variances=[]
        for k in (0,2):
            B=[r[k:k+2] for r in A[k:k+2]]
            w=weights(B)
            parts.append(w)
            variances.append(dot(w,mul(B,w)))
        cross=dot(parts[0],mul([r[2:] for r in A[:2]],parts[1]))
        between=weights(block(*variances,cross))
        require([x*g for g,p in zip(between,parts) for x in p]==gls)
        for method,w in [('GLS',gls),('marginal',naive)]:
            require(sum(w)==1)
            v=dot(w,mul(A,w))
            print(name,method,','.join(map(str,w)),'trend',dot(w,direction),'variance',v)
            if method=='GLS':
                require(mul(A,w)==[v]*4)
    # Two entries are copies of the same independent error.
    D=pairs(block(1,1,1),block(1,1,0))
    w=[Q(1,6)]*2+[Q(1,3)]*2
    require(dot(w,mul(D,w))==Q(1,3))
    require(dot(weights(I),mul(D,weights(I)))==Q(3,8))
    r=cutoff(n3)
    require(abs(r-cutoff(mixture))<1e-10)
    print('threshold',r*r)
    for b in [Q(0),Q(1,4),Q(1,2),Q(1)]:
        for name,A,coef in [('unit',I,20),('shared',common,20),('pair',S,Q(56,3))]:
            for shift in [0,3]:
                mu=[shift+b*k for k in direction]
                center=dot(weights(A),mu)
                v=[x-center for x in mu]
                lam=dot(v,invprod(A,v))
                require(center==shift and lam==coef*b*b)
            t=n3(r,sqrt(lam))
            require(abs(t-mixture(r,float(lam)))<1e-10)
            print(name,b,lam,'%.9f'%t)
    print('shared treated independent null pass',n3(sqrt(2)*r,0))

if __name__=='__main__':
    main()
